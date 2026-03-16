"""
Tests for TPTP Interviewer Agent

Tests the LifeInterviewer and PatternAnalyzer classes.
"""

import os
import sys
import json
import tempfile
import shutil
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock

import pytest

# Add project to path
sys.path.insert(0, '/a0/usr/projects/tptp')

from storage.encrypted_db import EncryptedDatabase
from storage.timeline_data import TimelineData
from agents.interviewer import LifeInterviewer, LifePeriod, BirthInfo
from agents.pattern_analyzer import PatternAnalyzer, Pattern, Gap, ValidationIssue


class TestBirthInfo:
    """Tests for BirthInfo dataclass."""

    def test_birth_info_creation(self):
        """Test creating BirthInfo."""
        birth = BirthInfo(
            birth_date="1985-03-15",
            birth_location="Amsterdam",
            birth_country="Netherlands",
            confidence_score=1.0
        )

        assert birth.birth_date == "1985-03-15"
        assert birth.birth_location == "Amsterdam"
        assert birth.birth_country == "Netherlands"
        assert birth.confidence_score == 1.0

    def test_birth_info_to_dict(self):
        """Test BirthInfo serialization."""
        birth = BirthInfo(
            birth_date="1985-03-15",
            birth_location="Amsterdam",
            birth_country="Netherlands"
        )

        data = birth.to_dict()
        assert data['birth_date'] == "1985-03-15"
        assert data['birth_location'] == "Amsterdam"
        assert data['birth_country'] == "Netherlands"


class TestLifePeriod:
    """Tests for LifePeriod dataclass."""

    def test_life_period_creation(self):
        """Test creating LifePeriod."""
        period = LifePeriod(
            start_date="1990-01-01",
            end_date="1995-12-31",
            location="Rotterdam",
            activities=["school", "sports"],
            schools=[{"name": "Primary School", "type": "primary"}],
            hobbies=["football", "reading"]
        )

        assert period.start_date == "1990-01-01"
        assert period.end_date == "1995-12-31"
        assert period.location == "Rotterdam"
        assert len(period.activities) == 2
        assert len(period.schools) == 1

    def test_life_period_to_dict(self):
        """Test LifePeriod serialization."""
        period = LifePeriod(
            start_date="1990-01-01",
            end_date="1995-12-31",
            location="Rotterdam"
        )

        data = period.to_dict()
        assert data['start_date'] == "1990-01-01"
        assert data['location'] == "Rotterdam"


class TestLifeInterviewer:
    """Tests for LifeInterviewer class."""

    @pytest.fixture
    def temp_db(self):
        """Create a temporary database for testing."""
        temp_dir = tempfile.mkdtemp()
        db_path = os.path.join(temp_dir, "test.db")
        db = EncryptedDatabase(db_path, "test_password")
        db.create_tables()

        yield db

        # Cleanup
        shutil.rmtree(temp_dir)

    def test_interviewer_initialization(self, temp_db):
        """Test interviewer initialization."""
        interviewer = LifeInterviewer(temp_db)

        assert interviewer.db == temp_db
        assert interviewer.timeline is not None
        assert interviewer.birth_info is None
        assert interviewer.life_periods == []
        assert interviewer.current_period is None

    def test_parse_date_valid_formats(self, temp_db):
        """Test date parsing with various formats."""
        interviewer = LifeInterviewer(temp_db)

        # Test various formats
        assert interviewer._parse_date("1985-03-15") == "1985-03-15"
        assert interviewer._parse_date("15-03-1985") == "1985-03-15"
        assert interviewer._parse_date("03/15/1985") == "1985-03-15"
        assert interviewer._parse_date("1985") == "1985-01-01"
        assert interviewer._parse_date("March 15, 1985") == "1985-03-15"

    def test_parse_date_invalid(self, temp_db):
        """Test date parsing with invalid input."""
        interviewer = LifeInterviewer(temp_db)

        assert interviewer._parse_date("invalid") is None
        assert interviewer._parse_date("") is None

    def test_calculate_age(self, temp_db):
        """Test age calculation."""
        interviewer = LifeInterviewer(temp_db)
        interviewer.birth_info = BirthInfo(
            birth_date="1985-03-15",
            birth_location="Amsterdam"
        )

        assert interviewer._calculate_age("1990-03-15") == 5
        assert interviewer._calculate_age("1990-03-14") == 4
        assert interviewer._calculate_age("2000-06-01") == 15

    def test_calculate_confidence(self, temp_db):
        """Test confidence score calculation."""
        interviewer = LifeInterviewer(temp_db)

        # Create a period with rich data
        period = LifePeriod(
            start_date="1990-01-01",
            end_date="1995-12-31",
            location="Rotterdam",
            schools=[{"name": "School 1"}, {"name": "School 2"}],
            hobbies=["football", "reading", "music"],
            travel=[{"destination": "Paris"}],
            events=[{"title": "Graduation"}]
        )

        confidence = interviewer.calculate_confidence(period)

        # Should have decent confidence with this data
        assert 0.5 <= confidence <= 1.0

    def test_validate_period_data(self, temp_db):
        """Test period data validation."""
        interviewer = LifeInterviewer(temp_db)

        # Valid period
        valid_period = LifePeriod(
            start_date="1990-01-01",
            end_date="1995-12-31",
            location="Rotterdam"
        )
        score = interviewer._validate_period_data(valid_period)
        assert score == 1.0

        # Invalid period (end before start)
        invalid_period = LifePeriod(
            start_date="1995-01-01",
            end_date="1990-12-31",
            location="Rotterdam"
        )
        score = interviewer._validate_period_data(invalid_period)
        assert score < 1.0

    def test_build_timeline(self, temp_db):
        """Test timeline building."""
        interviewer = LifeInterviewer(temp_db)

        # Set up some data
        interviewer.birth_info = BirthInfo(
            birth_date="1985-03-15",
            birth_location="Amsterdam"
        )

        period = LifePeriod(
            start_date="1990-01-01",
            end_date="1995-12-31",
            location="Rotterdam",
            activities=["school"],
            hobbies=["football"]
        )
        interviewer.life_periods.append(period)
        interviewer.patterns['locations'].append({
            'location': 'Rotterdam',
            'start': '1990-01-01',
            'end': '1995-12-31'
        })

        timeline = interviewer.build_timeline()

        assert timeline['birth_info'] is not None
        assert len(timeline['periods']) == 1
        assert timeline['statistics']['total_periods'] == 1

    def test_save_to_database(self, temp_db):
        """Test saving data to database."""
        interviewer = LifeInterviewer(temp_db)

        # Set up data
        interviewer.birth_info = BirthInfo(
            birth_date="1985-03-15",
            birth_location="Amsterdam"
        )

        period = LifePeriod(
            start_date="1990-01-01",
            end_date="1995-12-31",
            location="Rotterdam",
            activities=["school"],
            confidence_score=0.9
        )
        interviewer.life_periods.append(period)

        # Save to database
        result = interviewer.save_to_database()
        assert result is True

        # Verify data was saved
        periods = temp_db.get_life_periods()
        assert len(periods) == 1
        assert periods[0]['location'] == "Rotterdam"

    def test_get_interview_summary(self, temp_db):
        """Test interview summary generation."""
        interviewer = LifeInterviewer(temp_db)

        interviewer.birth_info = BirthInfo(
            birth_date="1985-03-15",
            birth_location="Amsterdam"
        )

        period = LifePeriod(
            start_date="1990-01-01",
            end_date="1995-12-31",
            location="Rotterdam"
        )
        interviewer.life_periods.append(period)
        interviewer.current_period = period

        summary = interviewer.get_interview_summary()

        assert summary['birth_info_collected'] is True
        assert summary['periods_count'] == 1
        assert summary['current_period'] == "Rotterdam"


class TestPatternAnalyzer:
    """Tests for PatternAnalyzer class."""

    @pytest.fixture
    def temp_db(self):
        """Create a temporary database for testing."""
        temp_dir = tempfile.mkdtemp()
        db_path = os.path.join(temp_dir, "test.db")
        db = EncryptedDatabase(db_path, "test_password")
        db.create_tables()

        yield db

        # Cleanup
        shutil.rmtree(temp_dir)

    def test_analyzer_initialization(self, temp_db):
        """Test analyzer initialization."""
        analyzer = PatternAnalyzer(temp_db)

        assert analyzer.db == temp_db
        assert analyzer.timeline is not None
        assert analyzer.patterns == []
        assert analyzer.gaps == []
        assert analyzer.validation_issues == []

    def test_analyze_empty_timeline(self, temp_db):
        """Test analysis with no data."""
        analyzer = PatternAnalyzer(temp_db)

        results = analyzer.analyze_timeline()

        assert results['status'] == 'no_data'
        assert results['patterns'] == []
        assert results['gaps'] == []

    def test_detect_travel_patterns(self, temp_db):
        """Test travel pattern detection."""
        analyzer = PatternAnalyzer(temp_db)

        # Create travel events
        events = [
            {'date': '1990-07-15', 'title': 'Travel to Paris', 'event_type': 'travel'},
            {'date': '1991-07-20', 'title': 'Travel to Paris', 'event_type': 'travel'},
            {'date': '1992-07-10', 'title': 'Travel to Paris', 'event_type': 'travel'},
            {'date': '1990-12-20', 'title': 'Travel to London', 'event_type': 'travel'},
        ]

        analyzer._detect_travel_patterns([], events)

        # Should detect repeat destination pattern
        paris_patterns = [p for p in analyzer.patterns if 'Paris' in p.description]
        assert len(paris_patterns) >= 1

    def test_validate_data_consistency(self, temp_db):
        """Test data consistency validation."""
        analyzer = PatternAnalyzer(temp_db)

        # Create overlapping periods
        periods = [
            {'id': 1, 'start_date': '1990-01-01', 'end_date': '1995-12-31', 'location': 'Rotterdam'},
            {'id': 2, 'start_date': '1993-01-01', 'end_date': '1998-12-31', 'location': 'Rotterdam'},
        ]

        analyzer._validate_data_consistency(periods, [])

        # Should detect overlapping periods
        overlap_issues = [i for i in analyzer.validation_issues if i.issue_type == 'overlapping_periods']
        assert len(overlap_issues) >= 1

    def test_identify_gaps(self, temp_db):
        """Test gap identification."""
        analyzer = PatternAnalyzer(temp_db)

        # Create periods with a gap
        periods = [
            {'id': 1, 'start_date': '1990-01-01', 'end_date': '1992-12-31', 'location': 'Rotterdam', 'activities': json.dumps(['school'])},
            {'id': 2, 'start_date': '1995-01-01', 'end_date': '1998-12-31', 'location': 'Amsterdam', 'activities': json.dumps(['work'])},
        ]

        analyzer._identify_gaps(periods, [])

        # Should detect the gap
        gap_issues = [g for g in analyzer.gaps if g.gap_type == 'period_gap']
        assert len(gap_issues) >= 1

    def test_calculate_correlations(self, temp_db):
        """Test correlation calculation."""
        analyzer = PatternAnalyzer(temp_db)

        periods = [
            {'id': 1, 'start_date': '1990-01-01', 'end_date': '1995-12-31', 'location': 'Rotterdam', 'activities': json.dumps(['football', 'school'])},
            {'id': 2, 'start_date': '1996-01-01', 'end_date': '2000-12-31', 'location': 'Amsterdam', 'activities': json.dumps(['football', 'work'])},
        ]

        analyzer._calculate_correlations(periods, [])

        # Should detect football correlation
        football_correlations = [c for c in analyzer.correlations if c.get('activity') == 'football']
        assert len(football_correlations) >= 1

    def test_get_suggested_questions(self, temp_db):
        """Test suggested questions generation."""
        analyzer = PatternAnalyzer(temp_db)

        # Add a gap
        analyzer.gaps.append(Gap(
            gap_type='period_gap',
            start_date='1992-12-31',
            end_date='1995-01-01',
            description='Gap between periods',
            severity='medium',
            suggested_questions=['Where were you during this time?']
        ))

        questions = analyzer.get_suggested_questions()

        assert len(questions) > 0
        assert 'Where were you during this time?' in questions

    def test_validate_period(self, temp_db):
        """Test period validation."""
        analyzer = PatternAnalyzer(temp_db)

        # Add a period to database
        timeline = TimelineData(temp_db)
        period_id = timeline.add_life_period(
            start_date='1990-01-01',
            end_date='1995-12-31',
            location='Rotterdam',
            activities=['school'],
            confidence_score=0.9
        )

        result = analyzer.validate_period(period_id)

        assert result['valid'] is True
        assert result['period_id'] == period_id
        assert result['confidence'] == 0.9

    def test_calculate_coverage_score(self, temp_db):
        """Test coverage score calculation."""
        analyzer = PatternAnalyzer(temp_db)

        # Empty periods
        score = analyzer._calculate_coverage_score([], [])
        assert score == 0.0

        # Periods with events
        periods = [
            {'start_date': '1990-01-01', 'end_date': '1995-12-31', 'activities': json.dumps(['school', 'sports'])},
            {'start_date': '1996-01-01', 'end_date': '2000-12-31', 'activities': json.dumps(['work', 'hobbies'])},
        ]
        events = [
            {'date': '1990-09-01', 'title': 'Started school'},
            {'date': '1995-06-15', 'title': 'Graduated'},
            {'date': '1996-01-15', 'title': 'Started work'},
        ]

        score = analyzer._calculate_coverage_score(periods, events)
        assert 0.0 < score <= 1.0

    def test_assess_data_quality(self, temp_db):
        """Test data quality assessment."""
        analyzer = PatternAnalyzer(temp_db)

        # High quality data
        good_periods = [
            {'confidence_score': 0.9, 'activities': json.dumps(['school', 'sports'])},
            {'confidence_score': 0.85, 'activities': json.dumps(['work'])},
        ]
        quality = analyzer._assess_data_quality(good_periods, [])
        assert quality in ['good', 'excellent']

        # Low quality data
        poor_periods = [
            {'confidence_score': 0.3},
            {'confidence_score': 0.2},
        ]
        quality = analyzer._assess_data_quality(poor_periods, [])
        assert quality in ['poor', 'fair']


class TestIntegration:
    """Integration tests for interviewer and analyzer."""

    @pytest.fixture
    def temp_db(self):
        """Create a temporary database for testing."""
        temp_dir = tempfile.mkdtemp()
        db_path = os.path.join(temp_dir, "test.db")
        db = EncryptedDatabase(db_path, "test_password")
        db.create_tables()

        yield db

        # Cleanup
        shutil.rmtree(temp_dir)

    def test_full_workflow(self, temp_db):
        """Test complete workflow from interview to analysis."""
        # Create interviewer and collect data
        interviewer = LifeInterviewer(temp_db)

        interviewer.birth_info = BirthInfo(
            birth_date="1985-03-15",
            birth_location="Amsterdam"
        )

        # Add life periods
        period1 = LifePeriod(
            start_date="1990-01-01",
            end_date="1995-12-31",
            location="Rotterdam",
            schools=[{"name": "Primary School", "type": "primary"}],
            hobbies=["football", "reading"],
            activities=["school", "sports"]
        )
        period2 = LifePeriod(
            start_date="1996-01-01",
            end_date="2000-12-31",
            location="Amsterdam",
            schools=[{"name": "High School", "type": "secondary"}],
            hobbies=["football", "music"],
            activities=["school", "music"]
        )

        interviewer.life_periods = [period1, period2]
        interviewer.patterns['locations'] = [
            {'location': 'Rotterdam', 'start': '1990-01-01', 'end': '1995-12-31'},
            {'location': 'Amsterdam', 'start': '1996-01-01', 'end': '2000-12-31'}
        ]
        interviewer.patterns['activities'] = {"school", "sports", "music"}

        # Save to database
        interviewer.save_to_database()

        # Now analyze
        analyzer = PatternAnalyzer(temp_db)
        results = analyzer.analyze_timeline()

        # Verify results
        assert results['status'] == 'analyzed'
        assert results['summary']['total_periods'] == 2
        assert results['summary']['coverage_score'] > 0

        # Check for patterns
        assert len(results['patterns']) > 0

        # Check for correlations (football spans both periods)
        football_correlations = [c for c in results['correlations'] if c.get('activity') == 'football']
        assert len(football_correlations) >= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
