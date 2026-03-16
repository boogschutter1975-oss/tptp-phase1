"""
TPTP Timeline Data Module

High-level operations for managing timeline data.
Provides convenient methods for common timeline operations.
"""

import json
from datetime import datetime, date
from typing import Optional, List, Dict, Any, Tuple
from .encrypted_db import EncryptedDatabase


class TimelineData:
    """
    High-level interface for TPTP timeline data operations.

    Wraps EncryptedDatabase with convenient methods for:
    - Life period management
    - Event organization
    - Media handling
    - Review queue processing
    """

    def __init__(self, db: EncryptedDatabase):
        """
        Initialize with an EncryptedDatabase instance.

        Args:
            db: EncryptedDatabase instance
        """
        self.db = db

        # Ensure tables exist
        self.db.create_tables()

    # Life Period Management
    def add_life_period(self,
                        start_date: str,
                        end_date: Optional[str],
                        location: str,
                        activities: Optional[List[str]] = None,
                        confidence_score: float = 1.0) -> int:
        """
        Add a life period to the timeline.

        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD) or None if ongoing
            location: Location description
            activities: List of activities during this period
            confidence_score: Confidence in this data (0.0-1.0)

        Returns:
            ID of created life period
        """
        data = {
            'start_date': start_date,
            'end_date': end_date,
            'location': location,
            'activities': activities or [],
            'confidence_score': confidence_score
        }
        return self.db.insert_life_period(data)

    def get_timeline_periods(self) -> List[Dict[str, Any]]:
        """
        Get all life periods in chronological order.

        Returns:
            List of life period dictionaries
        """
        return self.db.get_life_periods()

    def get_period_for_date(self, target_date: str) -> Optional[Dict[str, Any]]:
        """
        Find which life period a date falls into.

        Args:
            target_date: Date to check (YYYY-MM-DD)

        Returns:
            Life period dict or None if not found
        """
        periods = self.get_timeline_periods()
        for period in periods:
            start = period.get('start_date')
            end = period.get('end_date')

            if start and target_date >= start:
                if end is None or target_date <= end:
                    return period
        return None

    # Event Management
    def add_event(self,
                  event_date: str,
                  title: str,
                  description: Optional[str] = None,
                  location_lat: Optional[float] = None,
                  location_lon: Optional[float] = None,
                  event_type: Optional[str] = None,
                  confidence_score: float = 1.0) -> int:
        """
        Add an event to the timeline.

        Args:
            event_date: Event date (YYYY-MM-DD)
            title: Event title
            description: Optional description
            location_lat: Optional latitude
            location_lon: Optional longitude
            event_type: Type of event (school, sport, travel, etc.)
            confidence_score: Confidence in this data (0.0-1.0)

        Returns:
            ID of created event
        """
        data = {
            'date': event_date,
            'title': title,
            'description': description,
            'location_lat': location_lat,
            'location_lon': location_lon,
            'event_type': event_type,
            'confidence_score': confidence_score
        }
        return self.db.insert_event(data)

    def get_events_in_period(self, 
                             start_date: str, 
                             end_date: str,
                             event_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get all events within a date range.

        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            event_type: Optional filter by event type

        Returns:
            List of event dictionaries
        """
        return self.db.get_events(start_date, end_date, event_type)

    def get_events_for_period(self, period_id: int) -> List[Dict[str, Any]]:
        """
        Get all events that fall within a life period.

        Args:
            period_id: ID of life period

        Returns:
            List of event dictionaries
        """
        period = self.db.get_life_period(period_id)
        if not period:
            return []

        return self.db.get_events(
            period.get('start_date'),
            period.get('end_date')
        )

    # Media Management
    def add_user_media(self,
                       file_path: str,
                       media_date: Optional[str] = None,
                       location_lat: Optional[float] = None,
                       location_lon: Optional[float] = None,
                       confidence_score: float = 1.0,
                       face_encoding: Optional[bytes] = None) -> int:
        """
        Add user-uploaded media to the timeline.

        Args:
            file_path: Path to media file
            media_date: Date of media (YYYY-MM-DD) or None
            location_lat: Optional latitude
            location_lon: Optional longitude
            confidence_score: Confidence in date/location (0.0-1.0)
            face_encoding: Optional face encoding bytes

        Returns:
            ID of created media record
        """
        data = {
            'file_path': file_path,
            'date': media_date,
            'location_lat': location_lat,
            'location_lon': location_lon,
            'source': 'user_upload',
            'confidence_score': confidence_score,
            'approved': True,  # User-uploaded is pre-approved
            'face_encoding': face_encoding
        }
        return self.db.insert_media(data)

    def add_discovered_media(self,
                             file_path: str,
                             media_date: Optional[str] = None,
                             location_lat: Optional[float] = None,
                             location_lon: Optional[float] = None,
                             confidence_score: float = 0.5,
                             face_encoding: Optional[bytes] = None) -> int:
        """
        Add discovered media (from web search) to the timeline.

        Args:
            file_path: Path to downloaded media
            media_date: Date of media (YYYY-MM-DD) or None
            location_lat: Optional latitude
            location_lon: Optional longitude
            confidence_score: Confidence in match (0.0-1.0)
            face_encoding: Optional face encoding bytes

        Returns:
            ID of created media record (not approved)
        """
        data = {
            'file_path': file_path,
            'date': media_date,
            'location_lat': location_lat,
            'location_lon': location_lon,
            'source': 'web_discovery',
            'confidence_score': confidence_score,
            'approved': False,  # Requires review
            'face_encoding': face_encoding
        }
        return self.db.insert_media(data)

    def get_timeline_media(self, 
                           start_date: Optional[str] = None,
                           end_date: Optional[str] = None,
                           include_pending: bool = False) -> List[Dict[str, Any]]:
        """
        Get media items for the timeline.

        Args:
            start_date: Optional start date filter
            end_date: Optional end date filter
            include_pending: Include unapproved media

        Returns:
            List of media dictionaries
        """
        return self.db.get_media(
            approved_only=not include_pending,
            start_date=start_date,
            end_date=end_date
        )

    def approve_media(self, media_id: int):
        """Approve a media item for the timeline."""
        self.db.update_media_approval(media_id, True)

    def reject_media(self, media_id: int):
        """Reject a media item from the timeline."""
        self.db.update_media_approval(media_id, False)

    # Review Queue Management
    def add_to_review_queue(self,
                            image_url: str,
                            source_url: Optional[str] = None,
                            image_date: Optional[str] = None,
                            location: Optional[str] = None,
                            confidence_score: float = 0.0,
                            facial_match_score: float = 0.0,
                            context_clues: Optional[Dict[str, Any]] = None) -> int:
        """
        Add an item to the review queue for user approval.

        Args:
            image_url: URL of image to review
            source_url: Source website URL
            image_date: Date of image (YYYY-MM-DD)
            location: Location description
            confidence_score: Overall confidence (0.0-1.0)
            facial_match_score: Facial recognition score
            context_clues: Dict with context info (clothing, hairstyle, etc.)

        Returns:
            ID of review queue item
        """
        data = {
            'image_url': image_url,
            'source_url': source_url,
            'date': image_date,
            'location': location,
            'confidence_score': confidence_score,
            'facial_match_score': facial_match_score,
            'context_clues': context_clues or {}
        }
        return self.db.insert_review_item(data)

    def get_pending_reviews(self, 
                            min_confidence: Optional[float] = None,
                            limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Get items pending review.

        Args:
            min_confidence: Minimum confidence score
            limit: Maximum number of results

        Returns:
            List of review items
        """
        return self.db.get_review_queue(
            reviewed=False,
            min_confidence=min_confidence,
            limit=limit
        )

    def approve_review_item(self, item_id: int):
        """
        Approve a review item and add to timeline.

        Args:
            item_id: ID of review queue item
        """
        self.db.approve_review_item(item_id, approved=True)

    def reject_review_item(self, item_id: int):
        """
        Reject a review item.

        Args:
            item_id: ID of review queue item
        """
        self.db.approve_review_item(item_id, approved=False)

    # Timeline Analysis
    def get_timeline_summary(self) -> Dict[str, Any]:
        """
        Get summary statistics for the timeline.

        Returns:
            Dict with timeline statistics
        """
        stats = self.db.get_stats()

        periods = self.get_timeline_periods()
        events = self.db.get_events()
        media = self.db.get_media(approved_only=False)
        pending_reviews = self.db.get_review_queue(reviewed=False)

        # Calculate date range
        all_dates = []
        for period in periods:
            if period.get('start_date'):
                all_dates.append(period['start_date'])
            if period.get('end_date'):
                all_dates.append(period['end_date'])
        for event in events:
            if event.get('date'):
                all_dates.append(event['date'])

        date_range = None
        if all_dates:
            sorted_dates = sorted(all_dates)
            date_range = {
                'earliest': sorted_dates[0],
                'latest': sorted_dates[-1]
            }

        return {
            'total_periods': len(periods),
            'total_events': len(events),
            'total_media': len(media),
            'approved_media': len([m for m in media if m.get('approved')]),
            'pending_media': len([m for m in media if not m.get('approved')]),
            'pending_reviews': len(pending_reviews),
            'date_range': date_range,
            'database_stats': stats
        }

    def get_confidence_report(self) -> Dict[str, Any]:
        """
        Get confidence scores for all data.

        Returns:
            Dict with confidence analysis
        """
        periods = self.get_timeline_periods()
        events = self.db.get_events()
        media = self.db.get_media(approved_only=False)

        def avg_confidence(items):
            scores = [i.get('confidence_score', 0) for i in items if i.get('confidence_score')]
            return sum(scores) / len(scores) if scores else 0

        return {
            'periods': {
                'count': len(periods),
                'avg_confidence': avg_confidence(periods),
                'low_confidence': [p for p in periods if p.get('confidence_score', 1) < 0.5]
            },
            'events': {
                'count': len(events),
                'avg_confidence': avg_confidence(events),
                'low_confidence': [e for e in events if e.get('confidence_score', 1) < 0.5]
            },
            'media': {
                'count': len(media),
                'avg_confidence': avg_confidence(media),
                'low_confidence': [m for m in media if m.get('confidence_score', 1) < 0.5]
            }
        }

    def export_timeline_data(self) -> Dict[str, Any]:
        """
        Export all timeline data for backup or transfer.

        Returns:
            Dict with all timeline data
        """
        return {
            'exported_at': datetime.now().isoformat(),
            'periods': self.get_timeline_periods(),
            'events': self.db.get_events(),
            'media': self.db.get_media(approved_only=False),
            'review_queue': self.db.get_review_queue(reviewed=None)
        }
