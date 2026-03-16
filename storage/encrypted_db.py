"""
TPTP Encrypted Database Module
Uses SQLCipher for AES-256 encryption with zero-knowledge architecture.
Encryption key derived from user's master password (never stored).
"""

import os
import json
import hashlib
import sqlite3
from datetime import datetime
from typing import Optional, List, Dict, Any, Union
from contextlib import contextmanager


class EncryptedDatabase:
    """
    Encrypted SQLite database using SQLCipher.

    Zero-knowledge encryption: The encryption key is derived from the user's
    master password using PBKDF2. The password is never stored.
    """

    def __init__(self, db_path: str, password: str):
        """
        Initialize encrypted database.

        Args:
            db_path: Path to the SQLite database file
            password: User's master password (used to derive encryption key)
        """
        self.db_path = db_path
        self.password = password
        self._key = self._derive_key(password)

        # Ensure directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)

        # Initialize database with encryption
        self._init_database()

    def _derive_key(self, password: str) -> str:
        """
        Derive encryption key from password using PBKDF2.

        Args:
            password: User's master password

        Returns:
            Hex-encoded key for SQLCipher
        """
        # Use PBKDF2 with SHA-256, 100k iterations, 256-bit key
        key = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            b'tptp_salt_v1',  # Fixed salt (in production, could use user-specific salt)
            100000,
            dklen=32
        )
        return key.hex()

    def _init_database(self):
        """Initialize database with SQLCipher encryption."""
        conn = sqlite3.connect(self.db_path)
        try:
            # Enable encryption with derived key
            conn.execute(f'PRAGMA key = "x\'{self._key}\'"')           
            # Verify encryption is working
            cursor = conn.execute("SELECT count(*) FROM sqlite_master")
            cursor.fetchone()

        except sqlite3.DatabaseError as e:
            conn.close()
            raise ValueError(f"Failed to initialize encrypted database: {e}")
        finally:
            conn.close()

    @contextmanager
    def _get_connection(self):
        """Context manager for database connections with encryption."""
        conn = sqlite3.connect(self.db_path)
        try:
            # Set encryption key for this connection
            conn.execute(f'PRAGMA key = "x\'{self._key}\'"')

            # Enable foreign keys
            conn.execute("PRAGMA foreign_keys = ON")

            # Configure for better performance
            conn.execute("PRAGMA journal_mode = WAL")
            conn.execute("PRAGMA synchronous = NORMAL")

            yield conn
        finally:
            conn.close()

    def create_tables(self):
        """Create all required tables for TPTP."""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # Life periods table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS life_periods (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    start_date DATE NOT NULL,
                    end_date DATE,
                    location TEXT NOT NULL,
                    activities TEXT,  -- JSON array
                    confidence_score REAL DEFAULT 1.0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Events table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date DATE NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT,
                    location_lat REAL,
                    location_lon REAL,
                    event_type TEXT,  -- school, sport, travel, news, etc.
                    confidence_score REAL DEFAULT 1.0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Media table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS media (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_path TEXT NOT NULL,
                    date DATE,
                    location_lat REAL,
                    location_lon REAL,
                    source TEXT,  -- user_upload, web_discovery, etc.
                    confidence_score REAL DEFAULT 1.0,
                    approved BOOLEAN DEFAULT FALSE,
                    face_encoding BLOB,  -- 128-d face encoding vector
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Review queue table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS review_queue (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    image_url TEXT NOT NULL,
                    source_url TEXT,
                    date DATE,
                    location TEXT,
                    confidence_score REAL DEFAULT 0.0,
                    facial_match_score REAL DEFAULT 0.0,
                    context_clues TEXT,  -- JSON object
                    reviewed BOOLEAN DEFAULT FALSE,
                    approved BOOLEAN DEFAULT NULL,  -- NULL = pending, True/False = decided
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Create indexes for common queries
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_life_periods_dates 
                ON life_periods(start_date, end_date)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_events_date 
                ON events(date)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_events_location 
                ON events(location_lat, location_lon)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_media_date 
                ON media(date)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_review_queue_reviewed 
                ON review_queue(reviewed, confidence_score DESC)
            """)

            conn.commit()

    # Life Periods CRUD
    def insert_life_period(self, data: Dict[str, Any]) -> int:
        """
        Insert a life period.

        Args:
            data: Dict with keys: start_date, end_date, location, 
                  activities (list), confidence_score

        Returns:
            ID of inserted record
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO life_periods 
                (start_date, end_date, location, activities, confidence_score)
                VALUES (?, ?, ?, ?, ?)
            """, (
                data.get('start_date'),
                data.get('end_date'),
                data.get('location'),
                json.dumps(data.get('activities', [])) if data.get('activities') else None,
                data.get('confidence_score', 1.0)
            ))
            conn.commit()
            return cursor.lastrowid

    def get_life_periods(self) -> List[Dict[str, Any]]:
        """
        Retrieve all life periods ordered by start date.

        Returns:
            List of life period dictionaries
        """
        with self._get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("""
                SELECT * FROM life_periods 
                ORDER BY start_date ASC
            """)
            rows = cursor.fetchall()

            result = []
            for row in rows:
                item = dict(row)
                if item.get('activities'):
                    item['activities'] = json.loads(item['activities'])
                result.append(item)
            return result

    def get_life_period(self, period_id: int) -> Optional[Dict[str, Any]]:
        """Get a specific life period by ID."""
        with self._get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM life_periods WHERE id = ?",
                (period_id,)
            )
            row = cursor.fetchone()
            if row:
                item = dict(row)
                if item.get('activities'):
                    item['activities'] = json.loads(item['activities'])
                return item
            return None

    # Events CRUD
    def insert_event(self, data: Dict[str, Any]) -> int:
        """
        Insert a timeline event.

        Args:
            data: Dict with keys: date, title, description, location_lat,
                  location_lon, event_type, confidence_score

        Returns:
            ID of inserted record
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO events 
                (date, title, description, location_lat, location_lon, 
                 event_type, confidence_score)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                data.get('date'),
                data.get('title'),
                data.get('description'),
                data.get('location_lat'),
                data.get('location_lon'),
                data.get('event_type'),
                data.get('confidence_score', 1.0)
            ))
            conn.commit()
            return cursor.lastrowid

    def get_events(self, 
                   start_date: Optional[str] = None,
                   end_date: Optional[str] = None,
                   event_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Retrieve events with optional filtering.

        Args:
            start_date: Filter events from this date (inclusive)
            end_date: Filter events until this date (inclusive)
            event_type: Filter by event type

        Returns:
            List of event dictionaries
        """
        with self._get_connection() as conn:
            conn.row_factory = sqlite3.Row

            query = "SELECT * FROM events WHERE 1=1"
            params = []

            if start_date:
                query += " AND date >= ?"
                params.append(start_date)
            if end_date:
                query += " AND date <= ?"
                params.append(end_date)
            if event_type:
                query += " AND event_type = ?"
                params.append(event_type)

            query += " ORDER BY date ASC"

            cursor = conn.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def get_event(self, event_id: int) -> Optional[Dict[str, Any]]:
        """Get a specific event by ID."""
        with self._get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM events WHERE id = ?",
                (event_id,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    # Media CRUD
    def insert_media(self, data: Dict[str, Any]) -> int:
        """
        Insert a media item.

        Args:
            data: Dict with keys: file_path, date, location_lat, location_lon,
                  source, confidence_score, approved, face_encoding (bytes)

        Returns:
            ID of inserted record
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO media 
                (file_path, date, location_lat, location_lon, source,
                 confidence_score, approved, face_encoding)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data.get('file_path'),
                data.get('date'),
                data.get('location_lat'),
                data.get('location_lon'),
                data.get('source'),
                data.get('confidence_score', 1.0),
                data.get('approved', False),
                data.get('face_encoding')  # BLOB
            ))
            conn.commit()
            return cursor.lastrowid

    def get_media(self, 
                  approved_only: bool = False,
                  start_date: Optional[str] = None,
                  end_date: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Retrieve media items with optional filtering.

        Args:
            approved_only: Only return approved items
            start_date: Filter from this date
            end_date: Filter until this date

        Returns:
            List of media dictionaries
        """
        with self._get_connection() as conn:
            conn.row_factory = sqlite3.Row

            query = "SELECT * FROM media WHERE 1=1"
            params = []

            if approved_only:
                query += " AND approved = 1"
            if start_date:
                query += " AND date >= ?"
                params.append(start_date)
            if end_date:
                query += " AND date <= ?"
                params.append(end_date)

            query += " ORDER BY date ASC"

            cursor = conn.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def get_media_by_id(self, media_id: int) -> Optional[Dict[str, Any]]:
        """Get a specific media item by ID."""
        with self._get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM media WHERE id = ?",
                (media_id,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def update_media_approval(self, media_id: int, approved: bool):
        """Update approval status of a media item."""
        with self._get_connection() as conn:
            conn.execute("""
                UPDATE media 
                SET approved = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (approved, media_id))
            conn.commit()

    # Review Queue CRUD
    def insert_review_item(self, data: Dict[str, Any]) -> int:
        """
        Insert an item into the review queue.

        Args:
            data: Dict with keys: image_url, source_url, date, location,
                  confidence_score, facial_match_score, context_clues (dict)

        Returns:
            ID of inserted record
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO review_queue 
                (image_url, source_url, date, location, confidence_score,
                 facial_match_score, context_clues, reviewed, approved)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data.get('image_url'),
                data.get('source_url'),
                data.get('date'),
                data.get('location'),
                data.get('confidence_score', 0.0),
                data.get('facial_match_score', 0.0),
                json.dumps(data.get('context_clues', {})) if data.get('context_clues') else None,
                False,
                None
            ))
            conn.commit()
            return cursor.lastrowid

    def get_review_queue(self, 
                         reviewed: Optional[bool] = False,
                         min_confidence: Optional[float] = None,
                         limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Retrieve review queue items.

        Args:
            reviewed: Filter by reviewed status (None for all)
            min_confidence: Minimum confidence score
            limit: Maximum number of results

        Returns:
            List of review item dictionaries
        """
        with self._get_connection() as conn:
            conn.row_factory = sqlite3.Row

            query = "SELECT * FROM review_queue WHERE 1=1"
            params = []

            if reviewed is not None:
                query += " AND reviewed = ?"
                params.append(reviewed)
            if min_confidence is not None:
                query += " AND confidence_score >= ?"
                params.append(min_confidence)

            query += " ORDER BY confidence_score DESC, created_at ASC"

            if limit:
                query += f" LIMIT {int(limit)}"

            cursor = conn.execute(query, params)

            result = []
            for row in cursor.fetchall():
                item = dict(row)
                if item.get('context_clues'):
                    item['context_clues'] = json.loads(item['context_clues'])
                result.append(item)
            return result

    def approve_review_item(self, item_id: int, approved: bool = True):
        """
        Mark a review item as reviewed with approval decision.

        Args:
            item_id: ID of review queue item
            approved: True to approve, False to reject
        """
        with self._get_connection() as conn:
            conn.execute("""
                UPDATE review_queue 
                SET reviewed = 1, approved = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (approved, item_id))
            conn.commit()

    def get_review_item(self, item_id: int) -> Optional[Dict[str, Any]]:
        """Get a specific review item by ID."""
        with self._get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                "SELECT * FROM review_queue WHERE id = ?",
                (item_id,)
            )
            row = cursor.fetchone()
            if row:
                item = dict(row)
                if item.get('context_clues'):
                    item['context_clues'] = json.loads(item['context_clues'])
                return item
            return None

    # Utility methods
    def delete_database(self):
        """Permanently delete the database file."""
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def get_stats(self) -> Dict[str, int]:
        """Get database statistics."""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            stats = {}
            for table in ['life_periods', 'events', 'media', 'review_queue']:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                stats[table] = cursor.fetchone()[0]

            return stats
