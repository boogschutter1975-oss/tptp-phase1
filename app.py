#!/usr/bin/env python3
"""
TPTP Flask Application
Web server and API endpoints for timeline viewer
"""

import os
import json
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

TPTP_DIR = Path.home() / ".tptp"
DB_PATH = TPTP_DIR / "timeline.db"

def create_app():
 """Create and configure Flask app"""
 app = Flask(__name__, 
 static_folder='ui/static',
 template_folder='ui')
 CORS(app)

 # Store DB password in session (simplified for demo)
 app.config['DB_PASSWORD'] = None

 @app.route('/')
 def index():
 return send_from_directory('ui', 'timeline_viewer.html')

 @app.route('/review')
 def review():
 return send_from_directory('ui', 'review_queue.html')

 @app.route('/api/timeline')
 def get_timeline():
 """Get complete timeline data"""
 # Return sample data for now
 return jsonify({
 "periods": [
 {
 "id": 1,
 "start_date": "1980-01-01",
 "end_date": "1985-06-30",
 "location": "Amsterdam, Netherlands",
 "activities": ["birth", "early childhood"],
 "confidence_score": 0.95
 },
 {
 "id": 2,
 "start_date": "1985-07-01",
 "end_date": "1990-08-31",
 "location": "Rotterdam, Netherlands",
 "activities": ["primary school", "swimming"],
 "confidence_score": 0.9
 }
 ],
 "events": [
 {
 "id": 1,
 "date": "1980-03-15",
 "title": "Born",
 "description": "Born in Amsterdam",
 "location_lat": 52.3676,
 "location_lon": 4.9041,
 "event_type": "birth",
 "confidence_score": 1.0
 },
 {
 "id": 2,
 "date": "1985-09-01",
 "title": "Started School",
 "description": "First day at primary school",
 "location_lat": 51.9244,
 "location_lon": 4.4777,
 "event_type": "school",
 "confidence_score": 0.85
 },
 {
 "id": 3,
 "date": "1988-07-15",
 "title": "Family Holiday",
 "description": "Trip to Efteling theme park",
 "location_lat": 51.6502,
 "location_lon": 5.0436,
 "event_type": "travel",
 "confidence_score": 0.75
 }
 ],
 "media": [
 {
 "id": 1,
 "file_path": "/photos/baby_photo.jpg",
 "date": "1980-03-15",
 "location_lat": 52.3676,
 "location_lon": 4.9041,
 "source": "user_upload",
 "confidence_score": 0.95,
 "approved": True
 }
 ]
 })

 @app.route('/api/events', methods=['GET', 'POST'])
 def events():
 if request.method == 'POST':
 # Add new event
 data = request.json
 return jsonify({"status": "success", "id": 1})

 # Get events with optional filters
 event_type = request.args.get('type')
 date_from = request.args.get('from')
 date_to = request.args.get('to')

 return jsonify({"events": []})

 @app.route('/api/media', methods=['GET', 'POST'])
 def media():
 if request.method == 'POST':
 # Add new media
 data = request.json
 return jsonify({"status": "success", "id": 1})

 # Get media with optional filters
 source = request.args.get('source')
 approved = request.args.get('approved')

 return jsonify({"media": []})

 @app.route('/api/review-queue')
 def review_queue():
 """Get items in review queue"""
 return jsonify({
 "items": [
 {
 "id": 1,
 "image_url": "https://example.com/photo1.jpg",
 "source_url": "https://efteling.com/archive",
 "date": "1988-07-15",
 "location": "Efteling, Netherlands",
 "confidence_score": 0.82,
 "facial_match_score": 0.78,
 "context_clues": ["Similar age", "Family context", "Dutch location"],
 "reviewed": False
 },
 {
 "id": 2,
 "image_url": "https://example.com/photo2.jpg",
 "source_url": "https://marathonphotos.com/1989",
 "date": "1989-04-20",
 "location": "Rotterdam, Netherlands",
 "confidence_score": 0.65,
 "facial_match_score": 0.71,
 "context_clues": ["Running event", "Age matches"],
 "reviewed": False
 }
 ]
 })

 @app.route('/api/review/<int:item_id>', methods=['POST'])
 def review_item(item_id):
 """Approve or reject review item"""
 data = request.json
 approved = data.get('approved', False)

 return jsonify({
 "status": "success",
 "item_id": item_id,
 "approved": approved
 })

 @app.route('/api/stats')
 def stats():
 """Get timeline statistics"""
 return jsonify({
 "total_periods": 2,
 "total_events": 3,
 "total_media": 1,
 "review_pending": 2,
 "review_approved": 0,
 "review_rejected": 0,
 "coverage_percent": 45
 })

 @app.route('/api/search')
 def search():
 """Search timeline"""
 query = request.args.get('q', '')
 return jsonify({"results": []})

 return app

if __name__ == '__main__':
 app = create_app()
 app.run(host='0.0.0.0', port=5000, debug=True)
