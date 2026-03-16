"""
TPTP Interviewer Agent

Systematically collects user's life history through conversational interviews.
Uses rich library for beautiful CLI prompts and progress display.
"""

import json
import re
from datetime import datetime, date
from typing import Optional, List, Dict, Any, Tuple
from dataclasses import dataclass, field, asdict

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm, IntPrompt
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from rich.layout import Layout
from rich.text import Text

# Import storage modules
import sys
sys.path.insert(0, '/a0/usr/projects/tptp')
from storage.encrypted_db import EncryptedDatabase
from storage.timeline_data import TimelineData


@dataclass
class LifePeriod:
    """Represents a period in the user's life."""
    start_date: str
    end_date: Optional[str]
    location: str
    activities: List[str] = field(default_factory=list)
    schools: List[Dict[str, Any]] = field(default_factory=list)
    friends: List[str] = field(default_factory=list)
    travel: List[Dict[str, Any]] = field(default_factory=list)
    hobbies: List[str] = field(default_factory=list)
    jobs: List[Dict[str, Any]] = field(default_factory=list)
    events: List[Dict[str, Any]] = field(default_factory=list)
    confidence_score: float = 1.0
    notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'LifePeriod':
        return cls(**data)


@dataclass
class BirthInfo:
    """User's birth information."""
    birth_date: str
    birth_location: str
    birth_country: str = ""
    confidence_score: float = 1.0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class LifeInterviewer:
    """
    AI interviewer that systematically collects life history data.

    Uses conversational prompts to gather:
    - Birth information
    - Places lived over the years
    - Schools attended
    - Activities and hobbies
    - Travel history
    - Major life events

    Builds pattern profiles and confidence scores for each timeline segment.
    """

    def __init__(self, db: EncryptedDatabase):
        """
        Initialize the interviewer with a database connection.

        Args:
            db: EncryptedDatabase instance for storing collected data
        """
        self.db = db
        self.timeline = TimelineData(db)
        self.console = Console()

        # Collected data
        self.birth_info: Optional[BirthInfo] = None
        self.life_periods: List[LifePeriod] = []
        self.current_period: Optional[LifePeriod] = None

        # Pattern tracking
        self.patterns = {
            'locations': [],
            'activities': set(),
            'schools': [],
            'travel_destinations': set(),
            'routine_patterns': {}
        }

    def _print_header(self, title: str):
        """Print a formatted header."""
        self.console.print()
        self.console.print(Panel(
            Text(title, style="bold cyan"),
            border_style="cyan"
        ))

    def _print_section(self, title: str):
        """Print a section divider."""
        self.console.print()
        self.console.print(f"[bold green]━━━ {title} ━━━[/bold green]")

    def _parse_date(self, date_str: str) -> Optional[str]:
        """
        Parse various date formats to YYYY-MM-DD.

        Args:
            date_str: Date string in various formats

        Returns:
            Standardized date string or None if invalid
        """
        date_formats = [
            '%Y-%m-%d',
            '%d-%m-%Y',
            '%d/%m/%Y',
            '%m/%d/%Y',
            '%Y/%m/%d',
            '%d-%m-%y',
            '%m-%d-%y',
            '%B %d, %Y',
            '%b %d, %Y',
            '%Y',
        ]

        date_str = date_str.strip()

        for fmt in date_formats:
            try:
                parsed = datetime.strptime(date_str, fmt)
                return parsed.strftime('%Y-%m-%d')
            except ValueError:
                continue

        # Try to extract year only
        year_match = re.search(r'\b(19|20)\d{2}\b', date_str)
        if year_match:
            return f"{year_match.group()}-01-01"

        return None

    def _calculate_age(self, date_str: str) -> int:
        """Calculate age at a given date."""
        if not self.birth_info:
            return 0

        birth_date = datetime.strptime(self.birth_info.birth_date, '%Y-%m-%d')
        target_date = datetime.strptime(date_str, '%Y-%m-%d')

        age = target_date.year - birth_date.year
        if (target_date.month, target_date.day) < (birth_date.month, birth_date.day):
            age -= 1
        return age

    def conduct_base_interview(self) -> Dict[str, Any]:
        """
        Conduct the base interview to collect birth info and locations lived.

        Returns:
            Dictionary with birth info and life periods summary
        """
        self._print_header("🎂 Welcome to TPTP - Timeline Past to Present")

        self.console.print("""
[dim]I'll help you build a comprehensive timeline of your life.[/dim]
[dim]This interview will take about 30-60 minutes. Let's start with the basics.[/dim]
""")

        # Collect birth information
        self._collect_birth_info()

        # Collect locations lived
        self._collect_locations_lived()

        return {
            'birth_info': self.birth_info.to_dict() if self.birth_info else None,
            'periods_count': len(self.life_periods),
            'patterns': self.patterns
        }

    def _collect_birth_info(self):
        """Collect user's birth information."""
        self._print_section("Birth Information")

        self.console.print("[dim]Let's start with when and where you were born.[/dim]\n")

        # Birth date
        while True:
            birth_date_str = Prompt.ask(
                "When were you born? (e.g., 1985-03-15 or March 15, 1985)"
            )
            birth_date = self._parse_date(birth_date_str)
            if birth_date:
                break
            self.console.print("[red]Could not parse date. Please try again.[/red]")

        # Birth location
        birth_location = Prompt.ask("In which city/town were you born?")
        birth_country = Prompt.ask("In which country?", default="")

        # Confidence
        confidence = Confirm.ask(
            "Are you certain about these details?",
            default=True
        )

        self.birth_info = BirthInfo(
            birth_date=birth_date,
            birth_location=birth_location,
            birth_country=birth_country,
            confidence_score=1.0 if confidence else 0.7
        )

        self.console.print(f"\n[green]✓[/green] Born on [bold]{birth_date}[/bold] in [bold]{birth_location}[/bold]")

    def _collect_locations_lived(self):
        """Collect all locations the user has lived."""
        self._print_section("Places You've Lived")

        self.console.print("""
[dim]Now let's map out where you've lived throughout your life.[/dim]
[dim]For each place, I'll ask when you lived there and what you remember about that time.[/dim]
""")

        current_location = self.birth_info.birth_location if self.birth_info else ""
        current_start = self.birth_info.birth_date if self.birth_info else ""

        period_num = 1
        while True:
            self.console.print(f"\n[bold cyan]Life Period #{period_num}[/bold cyan]")

            # Location
            if period_num == 1 and current_location:
                location = Prompt.ask(
                    f"Where did you live?",
                    default=current_location
                )
            else:
                location = Prompt.ask("Where did you live? (city/town)")

            # Start date
            if period_num == 1 and current_start:
                start_date_str = Prompt.ask(
                    "From when?",
                    default=current_start[:4]  # Just the year
                )
            else:
                self.console.print(f"[dim]Previous period ended: {self.life_periods[-1].end_date if self.life_periods else 'N/A'}[/dim]")
                start_date_str = Prompt.ask("From when? (year or full date)")

            start_date = self._parse_date(start_date_str)
            if not start_date:
                start_date = f"{start_date_str}-01-01" if start_date_str.isdigit() else datetime.now().strftime('%Y-%m-%d')

            # End date
            end_date_str = Prompt.ask(
                "Until when? (or 'present' if still there)",
                default="present"
            )

            if end_date_str.lower() in ['present', 'now', 'today', 'current']:
                end_date = None
            else:
                end_date = self._parse_date(end_date_str)

            # Create life period
            period = LifePeriod(
                start_date=start_date,
                end_date=end_date,
                location=location,
                confidence_score=0.9 if end_date else 0.8  # Lower confidence for ongoing
            )

            self.life_periods.append(period)
            self.patterns['locations'].append({
                'location': location,
                'start': start_date,
                'end': end_date
            })

            age_at_start = self._calculate_age(start_date)
            age_at_end = self._calculate_age(end_date) if end_date else self._calculate_age(datetime.now().strftime('%Y-%m-%d'))

            self.console.print(f"[green]✓[/green] Added: [bold]{location}[/bold] ({start_date[:4]}-{end_date[:4] if end_date else 'present'}), ages {age_at_start}-{age_at_end}")

            # Ask if there are more locations
            if not Confirm.ask("\nDid you live anywhere else?", default=False):
                break

            period_num += 1

        self.console.print(f"\n[bold green]✓[/bold green] Recorded {len(self.life_periods)} life periods")

    def conduct_period_interview(self, start_year: int, end_year: int, location: str) -> LifePeriod:
        """
        Conduct detailed interview about a specific life period.

        Args:
            start_year: Start year of the period
            end_year: End year of the period
            location: Location during this period

        Returns:
            LifePeriod with collected data
        """
        self._print_header(f"📅 Life Period: {location} ({start_year}-{end_year})")

        self.console.print(f"""
[dim]Let's explore your life from {start_year} to {end_year} in {location}.[/dim]
[dim]I'll ask about schools, activities, friends, travel, and memorable events.[/dim]
""")

        # Find or create the period
        period = None
        for p in self.life_periods:
            if p.location == location and int(p.start_date[:4]) == start_year:
                period = p
                break

        if not period:
            period = LifePeriod(
                start_date=f"{start_year}-01-01",
                end_date=f"{end_year}-12-31" if end_year else None,
                location=location
            )
            self.life_periods.append(period)

        self.current_period = period

        # Conduct sub-interviews
        self.ask_schools()
        self.ask_activities()
        self.ask_travel()
        self.ask_events()

        # Calculate confidence for this period
        period.confidence_score = self.calculate_confidence(period)

        return period

    def ask_schools(self) -> List[Dict[str, Any]]:
        """
        Collect school information for the current period.

        Returns:
            List of school dictionaries
        """
        if not self.current_period:
            return []

        self._print_section("Schools & Education")

        self.console.print("[dim]Tell me about schools you attended during this time.[/dim]\n")

        schools = []
        if Confirm.ask("Did you attend school during this period?", default=True):
            while True:
                school_name = Prompt.ask("School name (or 'done' to finish)")
                if school_name.lower() in ['done', 'skip', 'no']:
                    break

                school_type = Prompt.ask(
                    "Type of school",
                    choices=["primary", "secondary", "high_school", "university", "other"],
                    default="other"
                )

                school_location = Prompt.ask(
                    "School location",
                    default=self.current_period.location
                )

                years_attended = Prompt.ask("Years attended (e.g., 1990-1995)")

                notes = Prompt.ask("Any notable memories? (optional)", default="")

                school = {
                    'name': school_name,
                    'type': school_type,
                    'location': school_location,
                    'years': years_attended,
                    'notes': notes,
                    'confidence': 0.9
                }
                schools.append(school)
                self.current_period.schools.append(school)
                self.patterns['schools'].append(school)

                self.console.print(f"[green]✓[/green] Added: {school_name}")

                if not Confirm.ask("Add another school?", default=False):
                    break

        return schools

    def ask_activities(self) -> Dict[str, List[str]]:
        """
        Collect hobbies and activities for the current period.

        Returns:
            Dictionary with activities categorized
        """
        if not self.current_period:
            return {}

        self._print_section("Hobbies & Activities")

        self.console.print("[dim]What did you do in your free time? Sports, clubs, instruments, etc.[/dim]\n")

        activities = {
            'sports': [],
            'arts': [],
            'clubs': [],
            'other': []
        }

        # Sports
        if Confirm.ask("Did you play any sports?", default=False):
            sports_str = Prompt.ask("Which sports? (comma-separated)")
            activities['sports'] = [s.strip() for s in sports_str.split(',') if s.strip()]
            self.current_period.hobbies.extend(activities['sports'])
            self.patterns['activities'].update(activities['sports'])

        # Arts & Music
        if Confirm.ask("Did you play any instruments or do arts?", default=False):
            arts_str = Prompt.ask("What instruments/arts? (comma-separated)")
            activities['arts'] = [a.strip() for a in arts_str.split(',') if a.strip()]
            self.current_period.hobbies.extend(activities['arts'])
            self.patterns['activities'].update(activities['arts'])

        # Clubs & Organizations
        if Confirm.ask("Were you part of any clubs or organizations?", default=False):
            clubs_str = Prompt.ask("Which clubs? (comma-separated)")
            activities['clubs'] = [c.strip() for c in clubs_str.split(',') if c.strip()]
            self.current_period.hobbies.extend(activities['clubs'])
            self.patterns['activities'].update(activities['clubs'])

        # Other activities
        other = Prompt.ask("Any other hobbies or activities? (comma-separated, or 'none')", default="none")
        if other.lower() != 'none':
            activities['other'] = [o.strip() for o in other.split(',') if o.strip()]
            self.current_period.hobbies.extend(activities['other'])
            self.patterns['activities'].update(activities['other'])

        self.current_period.activities = list(self.patterns['activities'])

        return activities

    def ask_travel(self) -> List[Dict[str, Any]]:
        """
        Collect travel information for the current period.

        Returns:
            List of travel dictionaries
        """
        if not self.current_period:
            return []

        self._print_section("Travel & Holidays")

        self.console.print("[dim]Tell me about trips and holidays during this time.[/dim]\n")

        travel_list = []
        if Confirm.ask("Did you travel during this period?", default=True):
            while True:
                destination = Prompt.ask("Destination (or 'done' to finish)")
                if destination.lower() in ['done', 'skip', 'no']:
                    break

                travel_date = Prompt.ask("When? (year or approximate date)")
                duration = Prompt.ask("How long? (e.g., '1 week', '2 months')", default="")

                purpose = Prompt.ask(
                    "Type of trip",
                    choices=["holiday", "family_visit", "business", "school_trip", "other"],
                    default="holiday"
                )

                travel = {
                    'destination': destination,
                    'date': travel_date,
                    'duration': duration,
                    'purpose': purpose,
                    'confidence': 0.7 if '?' in travel_date else 0.9
                }
                travel_list.append(travel)
                self.current_period.travel.append(travel)
                self.patterns['travel_destinations'].add(destination)

                self.console.print(f"[green]✓[/green] Added trip to {destination}")

                if not Confirm.ask("Add another trip?", default=False):
                    break

        return travel_list

    def ask_events(self) -> List[Dict[str, Any]]:
        """
        Collect major life events for the current period.

        Returns:
            List of event dictionaries
        """
        if not self.current_period:
            return []

        self._print_section("Major Life Events")

        self.console.print("[dim]Any significant events during this time? Moves, relationships, achievements?[/dim]\n")

        events = []
        if Confirm.ask("Were there any major life events?", default=True):
            while True:
                event_title = Prompt.ask("Event description (or 'done' to finish)")
                if event_title.lower() in ['done', 'skip', 'no']:
                    break

                event_date = Prompt.ask("When did this happen?")
                event_type = Prompt.ask(
                    "Type of event",
                    choices=["move", "relationship", "achievement", "family", "health", "other"],
                    default="other"
                )

                description = Prompt.ask("Tell me more about it (optional)", default="")

                event = {
                    'title': event_title,
                    'date': event_date,
                    'type': event_type,
                    'description': description,
                    'confidence': 0.8
                }
                events.append(event)
                self.current_period.events.append(event)

                self.console.print(f"[green]✓[/green] Added: {event_title}")

                if not Confirm.ask("Add another event?", default=False):
                    break

        return events

    def build_timeline(self) -> Dict[str, Any]:
        """
        Compile all collected data into a structured timeline.

        Returns:
            Complete timeline dictionary
        """
        self._print_header("📊 Building Your Timeline")

        timeline = {
            'birth_info': self.birth_info.to_dict() if self.birth_info else None,
            'periods': [],
            'patterns': self.patterns,
            'statistics': {}
        }

        # Process each period
        for period in self.life_periods:
            period_data = period.to_dict()
            period_data['confidence_score'] = self.calculate_confidence(period)
            timeline['periods'].append(period_data)

        # Calculate statistics
        timeline['statistics'] = {
            'total_periods': len(self.life_periods),
            'total_schools': len(self.patterns['schools']),
            'total_activities': len(self.patterns['activities']),
            'total_travel_destinations': len(self.patterns['travel_destinations']),
            'locations': [p['location'] for p in self.patterns['locations']],
            'date_range': {
                'start': self.birth_info.birth_date if self.birth_info else None,
                'end': datetime.now().strftime('%Y-%m-%d')
            }
        }

        # Display summary
        self._display_timeline_summary(timeline)

        return timeline

    def _display_timeline_summary(self, timeline: Dict[str, Any]):
        """Display a visual summary of the timeline."""
        self.console.print()

        table = Table(title="Timeline Summary", show_header=True, header_style="bold magenta")
        table.add_column("Period", style="cyan")
        table.add_column("Location", style="green")
        table.add_column("Duration", style="yellow")
        table.add_column("Activities", style="blue")
        table.add_column("Confidence", style="red")

        for i, period in enumerate(timeline['periods'], 1):
            start = period['start_date'][:4] if period['start_date'] else '?'
            end = period['end_date'][:4] if period['end_date'] else 'present'

            activities_count = len(period.get('activities', [])) + \
                             len(period.get('hobbies', [])) + \
                             len(period.get('schools', []))

            conf_emoji = "🟢" if period['confidence_score'] > 0.8 else "🟡" if period['confidence_score'] > 0.5 else "🔴"

            table.add_row(
                f"Period {i}",
                period['location'],
                f"{start}-{end}",
                str(activities_count),
                f"{conf_emoji} {period['confidence_score']:.0%}"
            )

        self.console.print(table)

        # Statistics
        stats = timeline['statistics']
        self.console.print(f"\n[bold]Statistics:[/bold]")
        self.console.print(f"  • Life periods: {stats['total_periods']}")
        self.console.print(f"  • Schools attended: {stats['total_schools']}")
        self.console.print(f"  • Activities recorded: {stats['total_activities']}")
        self.console.print(f"  • Travel destinations: {stats['total_travel_destinations']}")

    def calculate_confidence(self, period: LifePeriod) -> float:
        """
        Calculate confidence score for a timeline segment.

        Args:
            period: LifePeriod to evaluate

        Returns:
            Confidence score between 0.0 and 1.0
        """
        scores = []

        # Base confidence from date certainty
        if period.end_date:
            scores.append(0.9)
        else:
            scores.append(0.7)  # Ongoing period

        # Confidence from data richness
        data_points = 0
        if period.schools:
            data_points += len(period.schools) * 0.1
        if period.hobbies:
            data_points += len(period.hobbies) * 0.05
        if period.travel:
            data_points += len(period.travel) * 0.08
        if period.events:
            data_points += len(period.events) * 0.1

        scores.append(min(0.3, data_points))  # Cap at 0.3

        # Cross-reference validation
        validation_score = self._validate_period_data(period)
        scores.append(validation_score)

        # Calculate weighted average
        weights = [0.3, 0.4, 0.3]  # Date, Data, Validation
        weighted_sum = sum(s * w for s, w in zip(scores, weights))

        return round(min(1.0, max(0.0, weighted_sum)), 2)

    def _validate_period_data(self, period: LifePeriod) -> float:
        """
        Validate period data for consistency.

        Args:
            period: LifePeriod to validate

        Returns:
            Validation score between 0.0 and 1.0
        """
        score = 1.0

        # Check for date consistency
        if period.start_date and period.end_date:
            start = datetime.strptime(period.start_date, '%Y-%m-%d')
            end = datetime.strptime(period.end_date, '%Y-%m-%d')
            if end < start:
                score -= 0.3  # Inconsistent dates

        # Check for location consistency with activities
        for school in period.schools:
            if school.get('location') and school['location'] != period.location:
                # School in different location - check if it's reasonable (commute, boarding)
                if 'boarding' not in school.get('notes', '').lower():
                    score -= 0.05  # Slight penalty, but could be valid

        # Check travel dates fall within period
        for travel in period.travel:
            travel_date = self._parse_date(travel.get('date', ''))
            if travel_date:
                if period.start_date and travel_date < period.start_date:
                    score -= 0.1
                if period.end_date and travel_date > period.end_date:
                    score -= 0.1

        return max(0.0, score)

    def save_to_database(self) -> bool:
        """
        Persist all collected data to the encrypted database.

        Returns:
            True if successful
        """
        self._print_header("💾 Saving to Database")

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=self.console
        ) as progress:

            # Save life periods
            task = progress.add_task("Saving life periods...", total=None)
            for period in self.life_periods:
                data = {
                    'start_date': period.start_date,
                    'end_date': period.end_date,
                    'location': period.location,
                    'activities': period.activities + period.hobbies,
                    'confidence_score': period.confidence_score
                }
                self.timeline.add_life_period(**data)
            progress.update(task, completed=True)

            # Save events
            task = progress.add_task("Saving events...", total=None)
            for period in self.life_periods:
                for event in period.events:
                    event_date = self._parse_date(event.get('date', ''))
                    if event_date:
                        self.timeline.add_event(
                            event_date=event_date,
                            title=event['title'],
                            description=event.get('description'),
                            event_type=event.get('type', 'other'),
                            confidence_score=event.get('confidence', 0.8)
                        )
            progress.update(task, completed=True)

            # Save travel as events
            task = progress.add_task("Saving travel...", total=None)
            for period in self.life_periods:
                for travel in period.travel:
                    travel_date = self._parse_date(travel.get('date', ''))
                    if travel_date:
                        self.timeline.add_event(
                            event_date=travel_date,
                            title=f"Travel to {travel['destination']}",
                            description=f"{travel.get('purpose', 'Trip')} - {travel.get('duration', '')}",
                            event_type='travel',
                            confidence_score=travel.get('confidence', 0.7)
                        )
            progress.update(task, completed=True)

        self.console.print(f"\n[bold green]✓[/bold green] Saved {len(self.life_periods)} life periods to database")
        return True

    def get_interview_summary(self) -> Dict[str, Any]:
        """
        Get a summary of the interview progress.

        Returns:
            Dictionary with interview status
        """
        return {
            'birth_info_collected': self.birth_info is not None,
            'periods_count': len(self.life_periods),
            'current_period': self.current_period.location if self.current_period else None,
            'patterns_collected': {
                'locations': len(self.patterns['locations']),
                'activities': len(self.patterns['activities']),
                'schools': len(self.patterns['schools']),
                'travel': len(self.patterns['travel_destinations'])
            }
        }


# CLI Entry Point
def main():
    """Main entry point for running the interviewer."""
    console = Console()

    console.print(Panel.fit(
        "[bold cyan]TPTP - Timeline Past to Present[/bold cyan]\n"
        "[dim]Personal Life Archaeology Tool[/dim]",
        border_style="cyan"
    ))

    # Initialize database
    db_path = "/a0/usr/projects/tptp/data/tptp.db"
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    password = Prompt.ask("Enter your master password", password=True)

    try:
        db = EncryptedDatabase(db_path, password)
        db.create_tables()

        interviewer = LifeInterviewer(db)

        # Conduct base interview
        result = interviewer.conduct_base_interview()

        # Conduct detailed period interviews
        for period in interviewer.life_periods:
            start_year = int(period.start_date[:4])
            end_year = int(period.end_date[:4]) if period.end_date else datetime.now().year
            interviewer.conduct_period_interview(start_year, end_year, period.location)

        # Build and save timeline
        timeline = interviewer.build_timeline()
        interviewer.save_to_database()

        console.print("\n[bold green]✓ Interview complete! Your timeline has been saved.[/bold green]")

    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise


if __name__ == "__main__":
    main()
