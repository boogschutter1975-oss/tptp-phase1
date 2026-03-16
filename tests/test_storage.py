"""
TPTP Storage Module Tests

Tests for encrypted database and timeline data operations.
"""

import os
import sys
import json
import tempfile
import pytest
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from storage import EncryptedDatabase, TimelineData


class TestEncryptedDatabase:
    """Test suite for EncryptedDatabase class."""

    @pytest.fixture
    def temp_db(self):
        """Create a temporary encrypted database for testing."""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_path = f.name

        db = EncryptedDatabase(db_path, password="test_password_123")
        db.create_tables()

        yield db

        # Cleanup
        db.delete_database()

    def test_database_initialization(self, temp_db):
        """Test database can be initialized with encryption."""
        assert os.path.exists(temp_db.db_path)

    def test_tables_created(self, temp_db):
        """Test all required tables are created."""
        with temp_db._get_connection() as conn:
            cursor = conn.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name IN 
                ('life_periods', 'events', 'media', 'review_queue')
            """)
            tables = [row[0] for row in cursor.fetchall()]
            assert len(tables) == 4
            assert 'life_periods' in tables
            assert 'events' in tables
            assert 'media' in tables
            assert 'review_queue' in tables

    def test_life_period_crud(self, temp_db):
        """Test life period CRUD operations."""
        # Insert
        data = {
            'start_date': '1985-01-01',
            'end_date': '1990-06-30',
            'location': 'Amsterdam, Netherlands',
            'activities': ['school', 'soccer', 'piano'],
            'confidence_score': 0.95
        }
        period_id = temp_db.insert_life_period(data)
        assert period_id > 0

        # Get all
        periods = temp_db.get_life_periods()
        assert len(periods) == 1
        assert periods[0]['location'] == 'Amsterdam, Netherlands'
        assert periods[0]['activities'] == ['school', 'soccer', 'piano']

        # Get by ID
        period = temp_db.get_life_period(period_id)
        assert period is not None
        assert period['start_date'] == '1985-01-01'

    def test_event_crud(self, temp_db):
        """Test event CRUD operations."""
        # Insert
        data = {
            'date': '1988-05-15',
            'title': 'Started primary school',
            'description': 'First day at De Pijp Elementary',
            'location_lat': 52.3534,
            'location_lon': 4.8908,
            'event_type': 'school',
            'confidence_score': 0.9
        }
        event_id = temp_db.insert_event(data)
        assert event_id > 0

        # Get all
        events = temp_db.get_events()
        assert len(events) == 1
        assert events[0]['title'] == 'Started primary school'

        # Get with filters
        events = temp_db.get_events(start_date='1988-01-01', end_date='1988-12-31')
        assert len(events) == 1

        events = temp_db.get_events(event_type='school')
        assert len(events) == 1

        events = temp_db.get_events(event_type='sport')
        assert len(events) == 0

        # Get by ID
        event = temp_db.get_event(event_id)
        assert event is not None
        assert event['event_type'] == 'school'

    def test_media_crud(self, temp_db):
        """Test media CRUD operations."""
        # Insert
        face_encoding = b'\x00\x01\x02\x03' * 32  # 128 bytes mock encoding
        data = {
            'file_path': '/photos/1988_school_photo.jpg',
            'date': '1988-09-01',
            'location_lat': 52.3534,
            'location_lon': 4.8908,
            'source': 'user_upload',
            'confidence_score': 0.85,
            'approved': True,
            'face_encoding': face_encoding
        }
        media_id = temp_db.insert_media(data)
        assert media_id > 0

        # Get all
        media = temp_db.get_media()
        assert len(media) == 1
        assert media[0]['file_path'] == '/photos/1988_school_photo.jpg'

        # Get approved only
        media = temp_db.get_media(approved_only=True)
        assert len(media) == 1

        # Get with date filter
        media = temp_db.get_media(start_date='1988-01-01', end_date='1988-12-31')
        assert len(media) == 1

        # Get by ID
        item = temp_db.get_media_by_id(media_id)
        assert item is not None
        assert item['source'] == 'user_upload'

        # Update approval
        temp_db.update_media_approval(media_id, False)
        item = temp_db.get_media_by_id(media_id)
        assert item['approved'] == False

    def test_review_queue_crud(self, temp_db):
        """Test review queue CRUD operations."""
        # Insert
        data = {
            'image_url': 'https://example.com/photo1.jpg',
            'source_url': 'https://efteling.nl/archive',
            'date': '1989-07-15',
            'location': 'Efteling Theme Park',
            'confidence_score': 0.75,
            'facial_match_score': 0.82,
            'context_clues': {
                'clothing_style': '80s fashion',
                'hairstyle': 'mullet',
                'background': 'theme park entrance'
            }
        }
        item_id = temp_db.insert_review_item(data)
        assert item_id > 0

        # Get pending
        pending = temp_db.get_review_queue(reviewed=False)
        assert len(pending) == 1
        assert pending[0]['image_url'] == 'https://example.com/photo1.jpg'
        assert pending[0]['context_clues']['clothing_style'] == '80s fashion'

        # Get with confidence filter
        pending = temp_db.get_review_queue(min_confidence=0.8)
        assert len(pending) == 0

        pending = temp_db.get_review_queue(min_confidence=0.7)
        assert len(pending) == 1

        # Get by ID
        item = temp_db.get_review_item(item_id)
        assert item is not None
        assert item['facial_match_score'] == 0.82

        # Approve
        temp_db.approve_review_item(item_id, approved=True)
        item = temp_db.get_review_item(item_id)
        assert item['reviewed'] == True
        assert item['approved'] == True

        # Get reviewed
        reviewed = temp_db.get_review_queue(reviewed=True)
        assert len(reviewed) == 1

    def test_multiple_inserts(self, temp_db):
        """Test inserting multiple records."""
        # Insert multiple life periods
        periods = [
            {'start_date': '1980-01-01', 'end_date': '1985-06-30', 'location': 'Rotterdam', 'activities': ['baby'], 'confidence_score': 1.0},
            {'start_date': '1985-07-01', 'end_date': '1990-06-30', 'location': 'Amsterdam', 'activities': ['school'], 'confidence_score': 0.95},
            {'start_date': '1990-07-01', 'end_date': '1995-06-30', 'location': 'Utrecht', 'activities': ['high_school', 'soccer'], 'confidence_score': 0.9},
        ]

        for p in periods:
            temp_db.insert_life_period(p)

        all_periods = temp_db.get_life_periods()
        assert len(all_periods) == 3

        # Verify order (should be sorted by start_date)
        assert all_periods[0]['location'] == 'Rotterdam'
        assert all_periods[1]['location'] == 'Amsterdam'
        assert all_periods[2]['location'] == 'Utrecht'

    def test_stats(self, temp_db):
        """Test database statistics."""
        # Insert some data
        temp_db.insert_life_period({
            'start_date': '1980-01-01', 'end_date': '1985-06-30',
            'location': 'Rotterdam', 'activities': [], 'confidence_score': 1.0
        })
        temp_db.insert_event({
            'date': '1985-01-01', 'title': 'Test Event',
            'confidence_score': 1.0
        })
        temp_db.insert_media({
            'file_path': '/test.jpg', 'confidence_score': 1.0
        })
        temp_db.insert_review_item({
            'image_url': 'http://test.jpg', 'confidence_score': 0.5
        })

        stats = temp_db.get_stats()
        assert stats['life_periods'] == 1
        assert stats['events'] == 1
        assert stats['media'] == 1
        assert stats['review_queue'] == 1


class TestTimelineData:
    """Test suite for TimelineData high-level operations."""

    @pytest.fixture
    def timeline(self):
        """Create a TimelineData instance for testing."""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_path = f.name

        db = EncryptedDatabase(db_path, password="test_password_456")
        timeline = TimelineData(db)

        yield timeline

        # Cleanup
        db.delete_database()

    def test_add_life_period(self, timeline):
        """Test adding life periods."""
        period_id = timeline.add_life_period(
            start_date='1985-01-01',
            end_date='1990-06-30',
            location='Amsterdam, Netherlands',
            activities=['school', 'soccer'],
            confidence_score=0.95
        )
        assert period_id > 0

        periods = timeline.get_timeline_periods()
        assert len(periods) == 1
        assert periods[0]['location'] == 'Amsterdam, Netherlands'

    def test_get_period_for_date(self, timeline):
        """Test finding period for a specific date."""
        timeline.add_life_period('1980-01-01', '1985-06-30', 'Rotterdam')
        timeline.add_life_period('1985-07-01', '1990-06-30', 'Amsterdam')

        period = timeline.get_period_for_date('1983-05-15')
        assert period['location'] == 'Rotterdam'

        period = timeline.get_period_for_date('1987-01-01')
        assert period['location'] == 'Amsterdam'

        period = timeline.get_period_for_date('1995-01-01')
        assert period is None

    def test_add_event(self, timeline):
        """Test adding events."""
        event_id = timeline.add_event(
            event_date='1988-05-15',
            title='Started school',
            description='First day',
            event_type='school',
            confidence_score=0.9
        )
        assert event_id > 0

        events = timeline.get_events_in_period('1988-01-01', '1988-12-31')
        assert len(events) == 1

    def test_add_media(self, timeline):
        """Test adding media."""
        # User media (pre-approved)
        media_id = timeline.add_user_media(
            file_path='/photos/test.jpg',
            media_date='1988-09-01',
            confidence_score=0.9
        )
        assert media_id > 0

        # Discovered media (needs approval)
        media_id2 = timeline.add_discovered_media(
            file_path='/discovered/test2.jpg',
            media_date='1989-07-15',
            confidence_score=0.6
        )
        assert media_id2 > 0

        # Get only approved
        approved = timeline.get_timeline_media(include_pending=False)
        assert len(approved) == 1

        # Get all
        all_media = timeline.get_timeline_media(include_pending=True)
        assert len(all_media) == 2

    def test_review_queue_workflow(self, timeline):
        """Test complete review queue workflow."""
        # Add to review queue
        item_id = timeline.add_to_review_queue(
            image_url='https://example.com/photo.jpg',
            source_url='https://efteling.nl',
            image_date='1989-07-15',
            location='Efteling',
            confidence_score=0.75,
            facial_match_score=0.82,
            context_clues={'clothing': '80s style'}
        )
        assert item_id > 0

        # Get pending
        pending = timeline.get_pending_reviews()
        assert len(pending) == 1
        assert pending[0]['context_clues']['clothing'] == '80s style'

        # Approve
        timeline.approve_review_item(item_id)

        # Should be no more pending
        pending = timeline.get_pending_reviews()
        assert len(pending) == 0

    def test_timeline_summary(self, timeline):
        """Test timeline summary generation."""
        # Add data
        timeline.add_life_period('1980-01-01', '1990-06-30', 'Rotterdam')
        timeline.add_event('1985-05-15', 'Birthday', event_type='personal')
        timeline.add_user_media('/photos/1985.jpg', '1985-05-15')
        timeline.add_discovered_media('/found/1986.jpg', '1986-06-01')
        timeline.add_to_review_queue('http://test.jpg', confidence_score=0.7)

        summary = timeline.get_timeline_summary()
        assert summary['total_periods'] == 1
        assert summary['total_events'] == 1
        assert summary['total_media'] == 2
        assert summary['approved_media'] == 1
        assert summary['pending_media'] == 1
        assert summary['pending_reviews'] == 1
        assert summary['date_range'] is not None

    def test_confidence_report(self, timeline):
        """Test confidence report generation."""
        timeline.add_life_period('1980-01-01', None, 'Rotterdam', confidence_score=0.4)
        timeline.add_event('1985-01-01', 'Event 1', confidence_score=0.9)
        timeline.add_event('1986-01-01', 'Event 2', confidence_score=0.3)

        report = timeline.get_confidence_report()
        assert report['periods']['count'] == 1
        assert len(report['periods']['low_confidence']) == 1
        assert report['events']['count'] == 2
        assert len(report['events']['low_confidence']) == 1

    def test_export_timeline_data(self, timeline):
        """Test data export."""
        timeline.add_life_period('1980-01-01', None, 'Rotterdam')
        timeline.add_event('1985-01-01', 'Event')

        export = timeline.export_timeline_data()
        assert 'exported_at' in export
        assert len(export['periods']) == 1
        assert len(export['events']) == 1


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
