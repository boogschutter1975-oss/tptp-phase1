"""
TPTP Pattern Analyzer Agent

Analyzes timeline data for correlations, validates consistency,
identifies gaps, and suggests follow-up questions.
"""

import json
import re
from datetime import datetime, date, timedelta
from typing import Optional, List, Dict, Any, Tuple, Set
from collections import defaultdict
from dataclasses import dataclass

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

import sys
sys.path.insert(0, '/a0/usr/projects/tptp')
from storage.encrypted_db import EncryptedDatabase
from storage.timeline_data import TimelineData


@dataclass
class Pattern:
    """Represents a detected pattern in the timeline."""
    pattern_type: str
    description: str
    confidence: float
    related_periods: List[int]
    evidence: List[Dict[str, Any]]

    def to_dict(self) -> Dict[str, Any]:
        return {
            'pattern_type': self.pattern_type,
            'description': self.description,
            'confidence': self.confidence,
            'related_periods': self.related_periods,
            'evidence': self.evidence
        }


@dataclass
class Gap:
    """Represents a gap in the timeline."""
    gap_type: str
    start_date: Optional[str]
    end_date: Optional[str]
    description: str
    severity: str
    suggested_questions: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            'gap_type': self.gap_type,
            'start_date': self.start_date,
            'end_date': self.end_date,
            'description': self.description,
            'severity': self.severity,
            'suggested_questions': self.suggested_questions
        }


@dataclass
class ValidationIssue:
    """Represents a data validation issue."""
    issue_type: str
    severity: str
    description: str
    affected_periods: List[int]
    suggestion: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            'issue_type': self.issue_type,
            'severity': self.severity,
            'description': self.description,
            'affected_periods': self.affected_periods,
            'suggestion': self.suggestion
        }


class PatternAnalyzer:
    """
    Analyzes timeline data for patterns, correlations, gaps, and inconsistencies.
    """

    def __init__(self, db: EncryptedDatabase):
        self.db = db
        self.timeline = TimelineData(db)
        self.console = Console()
        self.patterns: List[Pattern] = []
        self.gaps: List[Gap] = []
        self.validation_issues: List[ValidationIssue] = []
        self.correlations: List[Dict[str, Any]] = []

    def analyze_timeline(self) -> Dict[str, Any]:
        """Perform complete analysis of the timeline."""
        self.console.print(Panel.fit(
            "[bold cyan]TPTP Pattern Analyzer[/bold cyan]\n"
            "[dim]Analyzing timeline for patterns, gaps, and correlations[/dim]",
            border_style="cyan"
        ))

        periods = self.timeline.get_timeline_periods()
        events = self.db.get_events()
        media = self.db.get_media(approved_only=False)

        if not periods:
            self.console.print("[yellow]No life periods found. Run the interviewer first.[/yellow]")
            return {
                'patterns': [],
                'gaps': [],
                'validation_issues': [],
                'correlations': [],
                'status': 'no_data',
 'summary': {'status': 'no_data'}
            }

        self._detect_travel_patterns(periods, events)
        self._detect_routine_patterns(periods, events)
        self._validate_data_consistency(periods, events)
        self._identify_gaps(periods, events)
        self._calculate_correlations(periods, events)
        self._detect_location_patterns(periods)
        self._detect_activity_patterns(periods, events)

        summary = self._generate_summary(periods, events, media)

        return {
            'patterns': [p.to_dict() for p in self.patterns],
            'gaps': [g.to_dict() for g in self.gaps],
            'validation_issues': [v.to_dict() for v in self.validation_issues],
            'correlations': self.correlations,
            'status': summary.get('status', 'analyzed'),
 'summary': summary
        }

    def _detect_travel_patterns(self, periods: List[Dict], events: List[Dict]):
        """Detect patterns in travel behavior."""
        travel_events = [e for e in events if e.get('event_type') == 'travel']

        if len(travel_events) < 2:
            return

        destinations = defaultdict(list)
        for event in travel_events:
            match = re.search(r'to (.+)$', event.get('title', ''), re.IGNORECASE)
            if match:
                dest = match.group(1).strip()
                destinations[dest].append(event)

        for dest, dest_events in destinations.items():
            if len(dest_events) >= 2:
                years = sorted([e['date'][:4] for e in dest_events if e.get('date')])
                pattern = Pattern(
                    pattern_type='repeat_destination',
                    description=f"Visited {dest} {len(dest_events)} times",
                    confidence=min(1.0, 0.5 + len(dest_events) * 0.1),
                    related_periods=[],
                    evidence=[{'destination': dest, 'visits': len(dest_events), 'years': years}]
                )
                self.patterns.append(pattern)

        seasonal = defaultdict(int)
        for event in travel_events:
            if event.get('date'):
                month = int(event['date'][5:7])
                if month in [6, 7, 8]:
                    seasonal['summer'] += 1
                elif month in [12, 1, 2]:
                    seasonal['winter'] += 1

        for season, count in seasonal.items():
            if count >= 3:
                pattern = Pattern(
                    pattern_type='seasonal_travel',
                    description=f"Frequently traveled during {season} ({count} trips)",
                    confidence=min(1.0, 0.4 + count * 0.1),
                    related_periods=[],
                    evidence=[{'season': season, 'count': count}]
                )
                self.patterns.append(pattern)

    def _detect_routine_patterns(self, periods: List[Dict], events: List[Dict]):
        """Detect routine patterns like weekly activities."""
        event_types = defaultdict(list)
        for event in events:
            event_type = event.get('event_type', 'other')
            if event.get('date'):
                event_types[event_type].append(event)

        for event_type, type_events in event_types.items():
            if event_type in ['sport', 'activity'] and len(type_events) >= 3:
                dates = sorted([datetime.strptime(e['date'], '%Y-%m-%d') 
                              for e in type_events if e.get('date')])

                if len(dates) >= 3:
                    intervals = [(dates[i+1] - dates[i]).days 
                               for i in range(len(dates)-1)]
                    avg_interval = sum(intervals) / len(intervals)

                    if intervals and max(intervals) - min(intervals) < avg_interval * 0.3:
                        pattern = Pattern(
                            pattern_type='regular_activity',
                            description=f"Regular {event_type} activity (every {int(avg_interval)} days)",
                            confidence=0.7,
                            related_periods=[],
                            evidence=[{'event_type': event_type, 'frequency': f'every {int(avg_interval)} days'}]
                        )
                        self.patterns.append(pattern)

    def _validate_data_consistency(self, periods: List[Dict], events: List[Dict]):
        """Validate data consistency across the timeline."""
        for i, p1 in enumerate(periods):
            for j, p2 in enumerate(periods):
                if i >= j:
                    continue

                p1_start = p1.get('start_date')
                p1_end = p1.get('end_date') or datetime.now().strftime('%Y-%m-%d')
                p2_start = p2.get('start_date')
                p2_end = p2.get('end_date') or datetime.now().strftime('%Y-%m-%d')

                if p1_start and p2_start:
                    if p1_start <= p2_end and p2_start <= p1_end:
                        if p1.get('location') == p2.get('location'):
                            issue = ValidationIssue(
                                issue_type='overlapping_periods',
                                severity='warning',
                                description=f"Overlapping periods in same location: {p1.get('location')}",
                                affected_periods=[p1.get('id'), p2.get('id')],
                                suggestion="Verify if this represents multiple residences or data error"
                            )
                            self.validation_issues.append(issue)

        sorted_periods = sorted(periods, key=lambda p: p.get('start_date', ''))
        for i in range(len(sorted_periods) - 1):
            current_end = sorted_periods[i].get('end_date')
            next_start = sorted_periods[i + 1].get('start_date')

            if current_end and next_start:
                current_end_dt = datetime.strptime(current_end, '%Y-%m-%d')
                next_start_dt = datetime.strptime(next_start, '%Y-%m-%d')

                gap_days = (next_start_dt - current_end_dt).days
                if gap_days > 30:
                    issue = ValidationIssue(
                        issue_type='timeline_gap',
                        severity='warning',
                        description=f"Gap of {gap_days} days between periods",
                        affected_periods=[sorted_periods[i].get('id'), sorted_periods[i+1].get('id')],
                        suggestion=f"Were you traveling or living somewhere else during this time?"
                    )
                    self.validation_issues.append(issue)

        for event in events:
            event_date = event.get('date')
            if not event_date:
                continue

            in_period = False
            for period in periods:
                p_start = period.get('start_date')
                p_end = period.get('end_date') or datetime.now().strftime('%Y-%m-%d')

                if p_start and p_start <= event_date <= p_end:
                    in_period = True
                    break

            if not in_period:
                issue = ValidationIssue(
                    issue_type='orphaned_event',
                    severity='warning',
                    description=f"Event '{event.get('title')}' on {event_date} doesn't fall in any life period",
                    affected_periods=[],
                    suggestion="Add a life period covering this date or verify the event date"
                )
                self.validation_issues.append(issue)

    def _identify_gaps(self, periods: List[Dict], events: List[Dict]):
        """Identify gaps in the timeline that need more information."""
        if not periods:
            return

        sorted_periods = sorted(periods, key=lambda p: p.get('start_date', ''))

        first_period = sorted_periods[0]
        if first_period.get('start_date'):
            birth_year = None
            for event in events:
                if 'birth' in event.get('event_type', '').lower():
                    birth_year = int(event['date'][:4])
                    break

            if birth_year:
                first_year = int(first_period['start_date'][:4])
                if first_year - birth_year > 5:
                    gap = Gap(
                        gap_type='early_life',
                        start_date=f"{birth_year}-01-01",
                        end_date=first_period['start_date'],
                        description=f"Missing details for ages 0-{first_year - birth_year}",
                        severity='medium',
                        suggested_questions=[
                            "Where did you live as a young child?",
                            "Do you remember any early childhood events?",
                            "What preschool or early activities did you do?"
                        ]
                    )
                    self.gaps.append(gap)

        for i in range(len(sorted_periods) - 1):
            current = sorted_periods[i]
            next_p = sorted_periods[i + 1]

            current_end = current.get('end_date')
            next_start = next_p.get('start_date')

            if current_end and next_start:
                current_end_dt = datetime.strptime(current_end, '%Y-%m-%d')
                next_start_dt = datetime.strptime(next_start, '%Y-%m-%d')

                gap_days = (next_start_dt - current_end_dt).days

                if gap_days > 30:
                    severity = 'high' if gap_days > 365 else 'medium'
                    gap = Gap(
                        gap_type='period_gap',
                        start_date=current_end,
                        end_date=next_start,
                        description=f"Gap of {gap_days} days between {current.get('location')} and {next_p.get('location')}",
                        severity=severity,
                        suggested_questions=[
                            f"Where were you living between {current_end[:7]} and {next_start[:7]}?",
                            "Were you traveling during this time?",
                            "Did you have temporary accommodation?"
                        ]
                    )
                    self.gaps.append(gap)

        for period in periods:
            activities = period.get('activities', [])
            if isinstance(activities, str):
                try:
                    activities = json.loads(activities)
                except:
                    activities = []

            if len(activities) < 1:
                gap = Gap(
                    gap_type='sparse_data',
                    start_date=period.get('start_date'),
                    end_date=period.get('end_date'),
                    description=f"Limited activity data for {period.get('location')}",
                    severity='low',
                    suggested_questions=[
                        f"What did you typically do on weekends in {period.get('location')}?",
                        "Were there any regular activities or routines?",
                        "Did you have any hobbies during this time?"
                    ]
                )
                self.gaps.append(gap)

    def _calculate_correlations(self, periods: List[Dict], events: List[Dict]):
        """Calculate correlations between activities and locations."""
        activity_locations = defaultdict(lambda: defaultdict(int))

        for period in periods:
            location = period.get('location', '')
            activities = period.get('activities', [])
            if isinstance(activities, str):
                try:
                    activities = json.loads(activities)
                except:
                    activities = []

            for activity in activities:
                activity_locations[activity][location] += 1

        for activity, locations in activity_locations.items():
            total = sum(locations.values())
            for location, count in locations.items():
                if count >= 2:
                    correlation = {
                        'type': 'activity_location',
                        'activity': activity,
                        'location': location,
                        'strength': count / total if total > 0 else 0,
                        'evidence': f"{activity} mentioned {count} times in {location}"
                    }
                    self.correlations.append(correlation)

            # Detect activities across multiple locations (spanning)
            if len(locations) >= 2:
                correlation = {
                    "type": "activity_spanning",
                    "activity": activity,
                    "locations": list(locations.keys()),
                    "strength": len(locations) / total if total > 0 else 0,
                    "evidence": f"{activity} mentioned across {len(locations)} locations: {", ".join(locations.keys())}"
                }
                self.correlations.append(correlation)

        event_months = defaultdict(lambda: defaultdict(int))
        for event in events:
            if event.get('date'):
                month = int(event['date'][5:7])
                event_type = event.get('event_type', 'other')
                event_months[event_type][month] += 1

        for event_type, months in event_months.items():
            for month, count in months.items():
                if count >= 3:
                    correlation = {
                        'type': 'temporal_pattern',
                        'event_type': event_type,
                        'month': month,
                        'count': count,
                        'evidence': f"{count} {event_type} events in month {month}"
                    }
                    self.correlations.append(correlation)

            # Detect activities across multiple locations (spanning)
            if len(locations) >= 2:
                correlation = {
                    "type": "activity_spanning",
                    "activity": activity,
                    "locations": list(locations.keys()),
                    "strength": len(locations) / total if total > 0 else 0,
                    "evidence": f"{activity} mentioned across {len(locations)} locations: {", ".join(locations.keys())}"
                }
                self.correlations.append(correlation)

    def _detect_location_patterns(self, periods: List[Dict]):
        """Detect patterns in location changes."""
        if len(periods) < 2:
            return

        sorted_periods = sorted(periods, key=lambda p: p.get('start_date', ''))

        moves = []
        for i in range(len(sorted_periods) - 1):
            current = sorted_periods[i]
            next_p = sorted_periods[i + 1]

            if current.get('location') != next_p.get('location'):
                moves.append({
                    'from': current.get('location'),
                    'to': next_p.get('location'),
                    'date': next_p.get('start_date')
                })

        if moves:
            pattern = Pattern(
                pattern_type='relocation_pattern',
                description=f"Moved {len(moves)} time(s) between locations",
                confidence=0.9,
                related_periods=[p.get('id') for p in sorted_periods],
                evidence=moves
            )
            self.patterns.append(pattern)

    def _detect_activity_patterns(self, periods: List[Dict], events: List[Dict]):
        """Detect patterns in activities across periods."""
        all_activities = []

        for period in periods:
            activities = period.get('activities', [])
            if isinstance(activities, str):
                try:
                    activities = json.loads(activities)
                except:
                    activities = []
            all_activities.extend(activities)

        activity_counts = defaultdict(int)
        for activity in all_activities:
            activity_counts[activity] += 1

        for activity, count in activity_counts.items():
            if count >= 2:
                pattern = Pattern(
                    pattern_type='long_term_activity',
                    description=f"'{activity}' mentioned across {count} periods",
                    confidence=min(1.0, 0.5 + count * 0.1),
                    related_periods=[],
                    evidence=[{'activity': activity, 'periods': count}]
                )
                self.patterns.append(pattern)

    def _generate_summary(self, periods: List[Dict], events: List[Dict], media: List[Dict]) -> Dict[str, Any]:
        """Generate analysis summary."""
        date_range = self._calculate_date_range(periods)
        coverage_score = self._calculate_coverage_score(periods, events)

        summary = {
            'status': 'analyzed',
            'total_periods': len(periods),
            'total_events': len(events),
            'total_media': len(media),
            'patterns_detected': len(self.patterns),
            'gaps_identified': len(self.gaps),
            'validation_issues': len(self.validation_issues),
            'correlations_found': len(self.correlations),
            'date_range': date_range,
            'coverage_score': coverage_score,
            'data_quality': self._assess_data_quality(periods, events)
        }

        self._display_analysis_summary(summary)

        return summary

    def _calculate_date_range(self, periods: List[Dict]) -> Dict[str, Optional[str]]:
        """Calculate the date range covered by the timeline."""
        if not periods:
            return {'earliest': None, 'latest': None}

        dates = []
        for period in periods:
            if period.get('start_date'):
                dates.append(period['start_date'])
            if period.get('end_date'):
                dates.append(period['end_date'])

        if dates:
            return {
                'earliest': min(dates),
                'latest': max(dates)
            }
        return {'earliest': None, 'latest': None}

    def _calculate_coverage_score(self, periods: List[Dict], events: List[Dict]) -> float:
        """Calculate how well the timeline covers the user's life."""
        if not periods:
            return 0.0

        score = 0.0
        score += min(0.3, len(periods) * 0.1)

        if events:
            events_per_period = len(events) / len(periods)
            score += min(0.3, events_per_period * 0.05)

        rich_periods = sum(1 for p in periods if p.get('activities'))
        score += min(0.4, rich_periods / len(periods) * 0.4)

        return round(min(1.0, score), 2)

    def _assess_data_quality(self, periods: List[Dict], events: List[Dict]) -> str:
        """Assess overall data quality."""
        if not periods:
            return 'poor'

        confidences = []
        for period in periods:
            conf = period.get('confidence_score', 0)
            if conf:
                confidences.append(conf)

        avg_confidence = sum(confidences) / len(confidences) if confidences else 0

        if avg_confidence > 0.8 and len(self.validation_issues) < 3:
            return 'excellent'
        elif avg_confidence > 0.6 and len(self.validation_issues) < 5:
            return 'good'
        elif avg_confidence > 0.4:
            return 'fair'
        else:
            return 'poor'

    def _display_analysis_summary(self, summary: Dict[str, Any]):
        """Display analysis summary in console."""
        self.console.print()

        table = Table(title="Analysis Summary", show_header=True)
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")

        table.add_row("Timeline Status", summary['status'].upper())
        table.add_row("Life Periods", str(summary['total_periods']))
        table.add_row("Events Recorded", str(summary['total_events']))
        table.add_row("Media Items", str(summary['total_media']))
        table.add_row("Patterns Detected", str(summary['patterns_detected']))
        table.add_row("Gaps Identified", str(summary['gaps_identified']))
        table.add_row("Validation Issues", str(summary['validation_issues']))
        table.add_row("Correlations Found", str(summary['correlations_found']))
        table.add_row("Coverage Score", f"{summary['coverage_score']:.0%}")
        table.add_row("Data Quality", summary['data_quality'].upper())

        self.console.print(table)

        if self.patterns:
            self.console.print("\n[bold cyan]Detected Patterns:[/bold cyan]")
            for pattern in self.patterns[:5]:
                self.console.print(f"  [green]{pattern.pattern_type}:[/green] {pattern.description}")

        if self.gaps:
            self.console.print("\n[bold yellow]Identified Gaps:[/bold yellow]")
            for gap in self.gaps[:5]:
                self.console.print(f"  [{gap.severity}]{gap.gap_type}:[/{gap.severity}] {gap.description}")

        if self.validation_issues:
            self.console.print("\n[bold red]Validation Issues:[/bold red]")
            for issue in self.validation_issues[:5]:
                self.console.print(f"  [{issue.severity}]{issue.issue_type}:[/{issue.severity}] {issue.description}")

    def get_suggested_questions(self, limit: int = 10) -> List[str]:
        """Get suggested follow-up questions based on analysis."""
        questions = []

        for gap in self.gaps:
            questions.extend(gap.suggested_questions)

        for issue in self.validation_issues:
            questions.append(issue.suggestion)

        for pattern in self.patterns:
            if pattern.pattern_type == 'repeat_destination':
                questions.append(f"What did you typically do when visiting {pattern.evidence[0].get('destination', 'there')}?")
            elif pattern.pattern_type == 'regular_activity':
                questions.append(f"Tell me more about your {pattern.evidence[0].get('event_type', 'activity')} routine.")

        seen = set()
        unique_questions = []
        for q in questions:
            if q not in seen:
                seen.add(q)
                unique_questions.append(q)

        return unique_questions[:limit]

    def validate_period(self, period_id: int) -> Dict[str, Any]:
        """Validate a specific life period."""
        period = self.db.get_life_period(period_id)
        if not period:
            return {'valid': False, 'error': 'Period not found'}

        issues = []

        if period.get('start_date') and period.get('end_date'):
            start = datetime.strptime(period['start_date'], '%Y-%m-%d')
            end = datetime.strptime(period['end_date'], '%Y-%m-%d')
            if end < start:
                issues.append({
                    'type': 'invalid_dates',
                    'message': 'End date is before start date'
                })

        activities = period.get('activities', [])
        if isinstance(activities, str):
            try:
                activities = json.loads(activities)
            except:
                activities = []

        if len(activities) < 1:
            issues.append({
                'type': 'sparse_activities',
                'message': 'Limited activity information'
            })

        if period.get('confidence_score', 1.0) < 0.5:
            issues.append({
                'type': 'low_confidence',
                'message': 'Low confidence score'
            })

        return {
            'valid': len(issues) == 0,
            'period_id': period_id,
            'issues': issues,
            'confidence': period.get('confidence_score', 0)
        }

    def export_analysis(self, filepath: str) -> bool:
        """Export analysis results to a JSON file."""
        analysis = {
            'exported_at': datetime.now().isoformat(),
            'patterns': [p.to_dict() for p in self.patterns],
            'gaps': [g.to_dict() for g in self.gaps],
            'validation_issues': [v.to_dict() for v in self.validation_issues],
            'correlations': self.correlations
        }

        with open(filepath, 'w') as f:
            json.dump(analysis, f, indent=2)

        return True


def main():
    """Main entry point for running the pattern analyzer."""
    console = Console()

    console.print(Panel.fit(
        "[bold cyan]TPTP Pattern Analyzer[/bold cyan]",
        border_style="cyan"
    ))

    db_path = "/a0/usr/projects/tptp/data/tptp.db"

    try:
        db = EncryptedDatabase(db_path, "demo_password")
        analyzer = PatternAnalyzer(db)

        results = analyzer.analyze_timeline()

        questions = analyzer.get_suggested_questions()
        if questions:
            console.print("\n[bold cyan]Suggested Follow-up Questions:[/bold cyan]")
            for i, q in enumerate(questions, 1):
                console.print(f"{i}. {q}")

    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise


if __name__ == "__main__":
    main()
