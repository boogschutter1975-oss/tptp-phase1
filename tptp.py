#!/usr/bin/env python3
"""
TPTP - Timeline Past to Present
Main CLI Entry Point

Commands:
  init       Initialize TPTP with master password
  interview  Conduct life history interview
  view       Launch timeline viewer
  add-media  Upload photos with EXIF extraction
  review     Review discovered items
"""

import click
import os
import sys
import webbrowser
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.progress import Progress, SpinnerColumn, TextColumn

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from storage import EncryptedDatabase, TimelineData
from agents.interviewer import LifeInterviewer
from agents.pattern_analyzer import PatternAnalyzer

console = Console()

TPTP_DIR = Path.home() / ".tptp"
DB_PATH = TPTP_DIR / "timeline.db"

@click.group()
@click.version_option(version="1.0.0", prog_name="tptp")
def cli():
    """TPTP - Timeline Past to Present: Personal life archaeology tool"""
    pass

@cli.command()
def init():
    """Initialize TPTP with encrypted database"""
    console.print(Panel.fit(
        "[bold cyan]⛺⛺ TPTP - Timeline Past to Present[/bold cyan]\n"
        "[dim]Personal life archaeology tool[/dim]",
        title="Welcome",
        border_style="cyan"
    ))

    # Check if already initialized
    if DB_PATH.exists():
        console.print("[yellow]TPTP is already initialized.[/yellow]")
        if not click.confirm("Reinitialize? This will delete existing data."):
            return

    # Create directory
    TPTP_DIR.mkdir(exist_ok=True)

    # Get master password
    password = click.prompt("Create master password", hide_input=True, confirmation_prompt=True)

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Creating encrypted database...", total=None)

        # Create encrypted database
        db = EncryptedDatabase(str(DB_PATH), password)
        db.create_tables()

        progress.update(task, completed=True)

    console.print(f"[green]✓[/green] Database created at {DB_PATH}")
    console.print("[green]✓[/green] TPTP initialized successfully!")
    console.print("\n[dim]Next steps:[/dim]")
    console.print("  [cyan]tptp interview[/cyan]  - Start your life history interview")
    console.print("  [cyan]tptp view[/cyan]       - View your timeline")

@cli.command()
def interview():
    """Conduct life history interview"""
    if not DB_PATH.exists():
        console.print("[red]Error:[/red] TPTP not initialized. Run [cyan]tptp init[/cyan] first.")
        return

    password = click.prompt("Master password", hide_input=True)

    try:
        db = EncryptedDatabase(str(DB_PATH), password)
        timeline = TimelineData(db)
        interviewer = LifeInterviewer(timeline)

        console.print(Panel.fit(
            "[bold]Life History Interview[/bold]\n"
            "I'll ask you about your life to build your timeline.",
            border_style="green"
        ))

        # Conduct base interview
        interviewer.conduct_base_interview()

        # Ask about specific periods
        periods = timeline.get_life_periods()
        if periods and click.confirm("\nWould you like to add details for specific periods?"):
            for period in periods:
                if click.confirm(f"\nAdd details for {period['location']} ({period['start_date']} to {period['end_date']})?"):
                    interviewer.conduct_period_interview(
                        period['start_date'][:4],
                        period['end_date'][:4],
                        period['location']
                    )

        # Show summary
        summary = timeline.get_timeline_summary()
        console.print("\n[bold green]Interview Complete![/bold green]")
        console.print(f"  Life periods: {summary['total_periods']}")
        console.print(f"  Events: {summary['total_events']}")
        console.print(f"  Media items: {summary['total_media']}")

    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")

@cli.command()
@click.option('--port', default=5000, help='Port for web server')
@click.option('--no-browser', is_flag=True, help='Do not open browser automatically')
def view(port, no_browser):
    """Launch timeline viewer"""
    if not DB_PATH.exists():
        console.print("[red]Error:[/red] TPTP not initialized. Run [cyan]tptp init[/cyan] first.")
        return

    console.print(f"[cyan]Starting TPTP Timeline Viewer on port {port}...[/cyan]")

    # Start Flask app
    from app import create_app
    app = create_app()

    if not no_browser:
        webbrowser.open(f"http://localhost:{port}")

    app.run(host='0.0.0.0', port=port, debug=False)

@cli.command()
@click.argument('path', type=click.Path(exists=True))
def add_media(path):
    """Upload photos with EXIF extraction"""
    if not DB_PATH.exists():
        console.print("[red]Error:[/red] TPTP not initialized. Run [cyan]tptp init[/cyan] first.")
        return

    password = click.prompt("Master password", hide_input=True)

    try:
        from PIL import Image
        from PIL.ExifTags import TAGS
        import json

        db = EncryptedDatabase(str(DB_PATH), password)
        timeline = TimelineData(db)

        path = Path(path)

        if path.is_file():
            files = [path]
        else:
            files = list(path.glob("**/*.jpg")) + list(path.glob("**/*.jpeg")) + list(path.glob("**/*.png"))

        console.print(f"[cyan]Processing {len(files)} images...[/cyan]")

        with Progress(console=console) as progress:
            task = progress.add_task("Extracting EXIF data...", total=len(files))

            for file in files:
                try:
                    # Extract EXIF
                    img = Image.open(file)
                    exif = img._getexif()

                    date = None
                    location = None
                    confidence = 0.5

                    if exif:
                        for tag_id, value in exif.items():
                            tag = TAGS.get(tag_id, tag_id)
                            if tag == "DateTimeOriginal":
                                date = value
                                confidence = 0.9

                    # Add to database
                    media_data = {
                        "file_path": str(file),
                        "date": date,
                        "location_lat": None,
                        "location_lon": None,
                        "source": "user_upload",
                        "confidence_score": confidence,
                        "approved": True,
                        "face_encoding": None
                    }

                    timeline.add_media(media_data)
                    progress.advance(task)

                except Exception as e:
                    console.print(f"[yellow]Warning:[/yellow] Could not process {file}: {e}")

        console.print(f"[green]✓[/green] Added {len(files)} media items to timeline")

    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")

@cli.command()
def review():
    """Review discovered items"""
    if not DB_PATH.exists():
        console.print("[red]Error:[/red] TPTP not initialized. Run [cyan]tptp init[/cyan] first.")
        return

    password = click.prompt("Master password", hide_input=True)

    try:
        db = EncryptedDatabase(str(DB_PATH), password)
        timeline = TimelineData(db)

        items = timeline.get_review_queue()

        if not items:
            console.print("[dim]No items in review queue.[/dim]")
            return

        console.print(f"[cyan]{len(items)} items to review[/cyan]\n")

        for item in items:
            console.print(f"\n[bold]{item['image_url']}[/bold]")
            console.print(f"  Date: {item['date']}")
            console.print(f"  Location: {item['location']}")
            console.print(f"  Confidence: {item['confidence_score']:.0%}")

            choice = click.prompt(
                "  Approve? [y/n/s]",
                type=click.Choice(['y', 'n', 's', 'yes', 'no', 'skip'], case_sensitive=False),
                default='s'
            )

            if choice.lower() in ['y', 'yes']:
                timeline.approve_review_item(item['id'])
                console.print("  [green]✓ Approved[/green]")
            elif choice.lower() in ['n', 'no']:
                # Mark as rejected (not approved)
                console.print("  [red]✗ Rejected[/red]")
            else:
                console.print("  [dim]Skipped[/dim]")

        console.print("\n[green]Review complete![/green]")

    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")

if __name__ == "__main__":
    cli()
