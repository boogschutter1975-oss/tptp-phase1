# Product Requirements Document: TPTP (Timeline Past to Present)

**Version**: 1.0
**Date**: February 5, 2026
**Status**: Initial Draft
**Logo Concept**: Two teepees (⛺⛺) representing the journey from past to present

---

## Executive Summary

TPTP (Timeline Past to Present) is a personal life archaeology tool that uses AI investigator agents to scan the internet, correlate information, and create a comprehensive visual timeline of a person's life from birth to present. The system combines user-provided information with automated public data discovery to uncover photos, videos, and records the user may never have known existed.

**Primary Value Proposition**: Discover forgotten moments and unknown documentation of your own life by intelligently searching public archives, news databases, tourist attractions, and historical records.

---

## Problem Statement

People have incomplete records of their own lives. Many photos, videos, and documents exist in public archives (news, tourism sites, event photography) that individuals don't know about. Memories fade, and without a systematic way to correlate life events with public records, personal history is lost.

**Current Pain Points**:
- No centralized way to organize a lifetime of personal data
- Public photos/videos of oneself are scattered across unknown sources
- Memory gaps make it difficult to date old photos or recall exact timelines
- Family history is lost when people don't document it systematically
- Manual searching is time-consuming and incomplete

---

## Target Users

**Primary**: Individuals seeking personal nostalgia and life documentation
- People who want to preserve their life story
- Those looking to trigger forgotten memories
- Individuals creating a personal legacy document

**Secondary Use Cases**:
- Family history research (documenting parents/grandparents before memories fade)
- Professional biography creation (authors, journalists, archivists)

---

## Core Features

### 1. Interactive Timeline Builder (Foundation)

**Base Timeline Setup**:
- User provides: birth date/location, places lived, moves over the years
- AI creates chronological framework with location mapping
- Visual timeline with draggable events and location pins

**AI Investigator Interviews**:
- Systematic questioning about life periods:
  - Schools attended (names, years, locations)
  - Friend networks and social circles
  - Holidays and travel (destinations, duration, exact places)
  - Hobbies and activities (sports, instruments, clubs)
  - Jobs and career milestones
  - Major life events (moves, relationships, achievements)

**Pattern Recognition & Correlation**:
- Calculate travel patterns (weekly commute to sports = lived nearby)
- Establish routine patterns for each life period
- Cross-reference activities with locations to validate timeline
- Identify gaps and prompt user for missing information
- Build confidence scores for each timeline segment

### 2. Personal Media Management

**User-Uploaded Content**:
- Drag-and-drop photos and videos
- EXIF data extraction for automatic dating
- AI visual analysis for approximate dating when EXIF missing
- Location detection from image content
- Automatic placement on timeline near suggested dates

**Uncertain Date Handling**:
- Confidence scores for each media item
- Flagged review queue for ambiguous dates
- AI provides reasoning: "Based on clothing style, hairstyle, and visible technology, likely 1992-1995"
- User approval required before finalizing placement

### 3. AI-Powered Public Discovery Engine

**Multi-Source Search System**:
- **News Archives**: Historical newspapers, local news, digitized print media
- **Tourism & Attractions**: Theme parks, museums, tourist sites with dated photo collections
- **Sports & Events**: Competition results, event photography, school records, sports clubs
- **Historical Archives**: Public records, yearbooks, community databases
- **Social Media**: Public posts and images (with geographical and temporal filtering)

**Intelligent Search Strategy**:
- Only search locations where user was present during relevant time periods
- Filter by date ranges matching user's timeline
- Cross-reference with known activities (if user attended Disneyland on X date, search Disneyland archives for that date)
- Build candidate list of 100+ possible images where subject might appear

**Geographic & Temporal Intelligence**:
- If user lived in Netherlands 1985-1990, only search Dutch sources for that period
- Include holiday destinations during travel dates
- Search venues for attended events (concerts, sporting events, attractions)
- Consider news coverage of witnessed events

### 4. Facial Recognition & Identity Verification

**Local-Only Privacy Model**:
- Use local facial recognition models (face_recognition Python library)
- No cloud-based facial data transmission
- All face embeddings stored encrypted on local device

**Smart Matching Algorithm**:
- Age progression consideration (younger/older appearance)
- Historical context clues (80s vs 90s clothing, hairstyles)
- Multiple reference photos from different ages
- Confidence threshold for matches
- User review required before adding to definitive database

**Review Workflow**:
1. AI generates candidate list (100+ possible images)
2. Facial recognition narrows to likely matches (20-30 images)
3. User reviews each match with context: "You at Efteling, July 1989?"
4. Approved matches added to timeline
5. Rejected matches stored separately (can be reconsidered later)

### 5. Text Mining & Mention Discovery

**Public Text Search**:
- Search for user's name in news archives
- Find mentions in event programs, competition results
- Discover historical records (school, clubs, organizations)
- Filter by known locations and time periods

**Context Validation**:
- Cross-reference mentions with user's timeline
- Verify plausibility (was user actually in that location/context?)
- Flag suspicious or uncertain matches for review

---

## Technical Architecture

### Technology Stack

**Platform**: Claude Code CLI Skill (Local execution, AI-powered)

**Why Claude Code Skill?**
- Leverages Claude's AI capabilities for investigation and correlation
- Runs completely locally for privacy
- Easy distribution to users
- Integrates with user's local file system
- Can spawn subagents for parallel processing

**Core Components**:

```
TPTP-Skill/
├── agents/
│   ├── interviewer.py        # AI interview system
│   ├── pattern_analyzer.py   # Timeline pattern recognition
│   ├── web_scraper.py         # Public data discovery
│   ├── facial_recognition.py # Local face matching
│   └── media_analyzer.py      # Photo/video dating
├── storage/
│   ├── encrypted_db.py        # Local encrypted database
│   ├── timeline_data.py       # Timeline structure
│   └── media_vault.py         # Local media storage
├── search/
│   ├── news_archives.py       # Newspaper database APIs
│   ├── tourism_sites.py       # Attraction databases
│   ├── social_scraper.py      # Public social media
│   └── general_search.py      # Web search engine
├── ui/
│   ├── timeline_viewer.html   # Interactive timeline
│   ├── review_queue.html      # Uncertain items UI
│   └── settings.html          # Privacy controls
└── SKILL.md                   # Skill documentation
```

**Subagent Architecture**:
- **Interviewer Agent**: Conducts systematic life history interviews
- **Pattern Agent**: Analyzes timeline for correlations and validates data
- **Search Agent**: Coordinates web scraping across multiple sources
- **Analysis Agent**: Evaluates photos/videos for dating and relevance
- **Review Agent**: Manages uncertain items and user approval queue

### Self-Hosted Automation Option

**Cron Job / Scheduled Script**:
- User can set up automated weekly/monthly searches
- Script runs on self-hosted server or local machine
- AI creates search plan, script executes from home IP
- Results added to review queue for user approval
- Avoids rate limiting and distributes search load

**Architecture**:
```
User's Computer (Claude Code)
    ↓ (creates search plan)
Self-Hosted Server / Local Cron
    ↓ (executes searches)
Public Data Sources
    ↓ (results)
Review Queue (User Approval)
    ↓ (approved items)
Encrypted Timeline Database
```

---

## Privacy & Security

### Zero-Knowledge Encryption

**Data Storage**:
- All personal data encrypted at rest using AES-256
- Encryption key derived from user's master password (never stored)
- Database files unreadable without user's password
- No plaintext data ever written to disk

**Self-Hosted Option**:
- Users can run their own TPTP server for family sharing
- Full control over data location and access
- No third-party service providers involved

**Hybrid Cloud Backup** (Optional):
- Encrypted backup to user's iCloud/Dropbox
- Service providers cannot decrypt data
- User controls backup frequency and destination

### Access Control

**Single-User Model**:
- Each timeline only accessible by creator
- No sharing features in MVP (prevents accidental exposure)
- Family sharing via self-hosted option only

**No Cloud Dependencies**:
- All AI processing runs locally (Claude Code)
- Facial recognition uses local models
- No data leaves user's machine except for web scraping

### Ethical Safeguards

**User Consent Required**:
- All public image matches require user approval before adding
- User can delete any item from timeline at any time
- Clear disclosure of what data sources are being searched

**Automated with Review**:
- AI can automatically search and run facial recognition
- User reviews all matches before finalizing
- Confidence scores and explanations provided for each match

**Right to Be Forgotten**:
- User can exclude specific sources or time periods
- Ability to permanently delete timeline and all data
- No recovery possible after deletion (true privacy)

---

## Data Sources (Comprehensive List)

### News & Media Archives
- Google News Archive
- Newspaper databases (national/local)
- Historical news photo collections
- School newspapers and yearbooks
- Community newsletters

### Tourism & Attractions
- Theme park photo databases (Disney, Efteling, Universal)
- Museum visitor photo collections
- Tourist attraction archives
- Hotel/resort photo galleries
- Tour operator photo databases

### Sports & Competitions
- Sports league databases
- Marathon/race photo services (Sportagraphy, Marathon Foto)
- School sports archives
- Amateur sports club records
- Competition result databases

### Educational Records
- Digitized yearbooks
- School photo archives
- University alumni databases (public sections)
- Graduation ceremony photos

### Social & Public Events
- Concert and festival photo archives
- Public event photography
- Wedding venues (public galleries)
- Community event databases

### Public Social Media
- Instagram location tags (public posts)
- Facebook public events and photos
- Flickr geotags and date searches
- YouTube event videos

### Historical Archives
- Public records (non-sensitive)
- Historical society databases
- Library photo collections
- Community archives

---

## User Flow

### Phase 1: Initial Setup (30-60 minutes)

1. **Installation**
   - User installs TPTP Claude Code skill
   - Runs initial setup: `claude tptp init`
   - Creates master password for encryption

2. **Base Timeline Creation**
   - AI asks: "Where and when were you born?"
   - AI asks: "Where did you live over the years?" (moves, addresses, cities)
   - AI creates geographical timeline with location pins

3. **Life Period Interviews**
   - AI systematically asks about each life period:
     - "Tell me about 1985-1990. Where did you live? What schools did you attend?"
     - "What hobbies or sports did you do during this time?"
     - "Any memorable trips or holidays?"
   - AI builds pattern profiles for each period

4. **Photo Upload (Optional)**
   - User drags existing photos into TPTP
   - AI dates and organizes them on timeline
   - Creates reference faces for future matching

### Phase 2: Discovery Engine (Runs in Background)

1. **Search Plan Creation**
   - AI analyzes timeline and creates search strategy
   - Example: "Search Efteling archives for July 15-20, 1989"
   - Prioritizes high-probability sources

2. **Automated Searching**
   - Subagent crawls public data sources
   - Downloads candidate images (100+)
   - Logs all sources for attribution

3. **Facial Recognition Filtering**
   - Local models match faces against user references
   - Narrows to 20-30 likely matches
   - Scores each match with confidence level

4. **Review Queue Population**
   - Matched images added to review queue
   - Organized by confidence score (highest first)
   - Context provided: date, location, source, reason for match

### Phase 3: User Review & Refinement (Ongoing)

1. **Review Workflow**
   - User sees: "Possible match at Disneyland, August 1995"
   - Image displayed with context clues
   - User chooses: "Yes, that's me" / "No" / "Unsure"

2. **Timeline Integration**
   - Approved images added to timeline
   - Geotagged and dated automatically
   - Linked to related events

3. **Iterative Refinement**
   - AI learns from user feedback
   - Adjusts search strategy based on successful matches
   - Suggests new data sources to explore

### Phase 4: Exploration & Export

1. **Interactive Timeline Navigation**
   - Scroll through life chronologically
   - Filter by location, event type, confidence level
   - Click images for full-screen view and context

2. **Memory Triggers**
   - "On this day" style notifications
   - Suggested new searches based on gaps
   - Correlation insights: "You were at this concert? There might be photos!"

3. **Export Options** (Future)
   - Generate PDF life book
   - Export to video montage
   - Create shareable HTML archive

---

## MVP Scope (Version 1.0)

### ✅ Included in MVP

**Core Timeline System**:
- ✅ Base timeline creation (birth, locations, moves)
- ✅ AI interview system for life period data collection
- ✅ Pattern recognition and correlation engine
- ✅ Visual interactive timeline (HTML/JS)

**Media Management**:
- ✅ User photo/video upload
- ✅ EXIF extraction and AI dating
- ✅ Automatic timeline placement
- ✅ Confidence scores and review queue

**Public Discovery**:
- ✅ Multi-source web scraping (news, tourism, sports, events)
- ✅ Geographic and temporal filtering
- ✅ Candidate image collection (100+ per search cycle)

**Facial Recognition**:
- ✅ Local-only facial recognition (face_recognition library)
- ✅ Age-aware matching
- ✅ Context clue analysis (clothing, hairstyle)
- ✅ User review and approval workflow

**Privacy & Security**:
- ✅ Local encrypted database (AES-256)
- ✅ Zero-knowledge encryption model
- ✅ Self-hosted automation option (cron job support)

**Data Sources** (MVP):
- ✅ News archives (Google News Archive, newspaper APIs)
- ✅ Tourism sites (major theme parks, museums)
- ✅ Sports events (race photos, competition results)
- ✅ Public social media (Instagram, Flickr geotagged public posts)

### ❌ Deferred to Future Versions

- ❌ Cloud sync with encrypted backup (local-only for MVP)
- ❌ Export to PDF/video (timeline viewing only)
- ❌ Family sharing via self-hosted server (single-user MVP)
- ❌ Mobile app (desktop/CLI only)
- ❌ Advanced AI features (predictive memory triggers, "this day" notifications)
- ❌ Expanded data sources (yearbook databases, specialized archives)

---

## Technical Implementation Details

### Facial Recognition Setup

**Library**: `face_recognition` (Python)
**Model**: dlib HOG-based detection + 128-dimensional face encoding

**Installation**:
```bash
pip install face_recognition
pip install opencv-python
```

**Face Encoding Workflow**:
1. User uploads reference photos
2. Extract face encodings (128-d vectors)
3. Store encodings encrypted in database
4. For each candidate image:
   - Extract all faces
   - Compare encodings (Euclidean distance)
   - Threshold: < 0.6 = likely match
5. Sort by confidence and present to user

**Age Progression Handling**:
- Multiple reference photos from different ages
- Lower matching threshold for distant time periods
- Context clues (location, date) increase confidence
- Visual inspection by user is final validation

### Web Scraping Strategy

**Rate Limiting**:
- Respect robots.txt
- 1-2 second delays between requests
- Rotate user agents
- Self-hosted option spreads load over days/weeks

**API Integrations** (where available):
- Flickr API (geotagged photos)
- Archive.org API (historical newspapers)
- Google Custom Search API (news archives)

**Fallback Scraping**:
- Selenium for JavaScript-heavy sites
- BeautifulSoup for static content
- Screenshot + OCR for text in images

### Data Storage Schema

**Timeline Database** (SQLite encrypted):

```sql
-- Life periods with location context
CREATE TABLE life_periods (
    id INTEGER PRIMARY KEY,
    start_date DATE,
    end_date DATE,
    location TEXT,
    activities JSON,  -- [sports, school, job, etc.]
    confidence_score FLOAT
);

-- Timeline events
CREATE TABLE events (
    id INTEGER PRIMARY KEY,
    date DATE,
    title TEXT,
    description TEXT,
    location_lat FLOAT,
    location_lon FLOAT,
    event_type TEXT,  -- school, sport, travel, news, etc.
    confidence_score FLOAT
);

-- Media items (photos/videos)
CREATE TABLE media (
    id INTEGER PRIMARY KEY,
    file_path TEXT,
    date DATE,
    location_lat FLOAT,
    location_lon FLOAT,
    source TEXT,  -- user_upload, web_discovery, etc.
    confidence_score FLOAT,
    approved BOOLEAN,
    face_encoding BLOB  -- 128-d vector
);

-- Search results (review queue)
CREATE TABLE review_queue (
    id INTEGER PRIMARY KEY,
    image_url TEXT,
    source_url TEXT,
    date DATE,
    location TEXT,
    confidence_score FLOAT,
    facial_match_score FLOAT,
    context_clues JSON,
    reviewed BOOLEAN DEFAULT FALSE
);
```

### Timeline Visualization

**Technology**: HTML + JavaScript (D3.js or vis-timeline)

**Features**:
- Horizontal scrolling timeline
- Zoomable (decade → year → month → day)
- Clustered events (multiple items per day)
- Map integration (Leaflet.js)
- Image galleries per event
- Confidence indicators (color-coded)

**Example Interface**:
```
[1980]────[1985]────[1990]────[1995]────[2000]────[2025]
   📸        📸📸       📸         📸📸📸     📸📸
  Born    School    Sports    Travel   Work     Today
           🏫        ⚽🎸      ✈️🏖️     💼🏢
```

---

## Success Metrics

### User Satisfaction
- **Discovery Rate**: % of users who find previously unknown photos of themselves
- **Timeline Completeness**: Average % of life periods with documented events
- **Engagement**: Time spent exploring timeline, frequency of returns

### Technical Performance
- **Search Accuracy**: % of review queue items confirmed by user as correct matches
- **Processing Speed**: Time to analyze 100 images (target: < 2 minutes)
- **False Positive Rate**: % of facial matches rejected by user (target: < 20%)

### Privacy & Security
- **Zero Data Breaches**: No unauthorized access to user timelines
- **Encryption Uptime**: 100% of data encrypted at rest
- **User Trust**: Survey responses on privacy comfort level

---

## Open Questions & Future Research

### Technical Challenges

1. **Facial Recognition Accuracy**:
   - How well do local models perform on historical photos (low resolution, poor lighting)?
   - Should we train custom models on user's reference photos?

2. **Search Scalability**:
   - How many data sources can realistically be searched in reasonable time?
   - Should we prioritize sources based on success rate?

3. **EXIF Data Reliability**:
   - Many old photos lack EXIF data. How accurate is AI visual dating?
   - Can we use context clues (fashion, technology visible) to narrow date ranges?

### Product Questions

1. **Monetization**:
   - Free open-source tool vs. paid premium features?
   - Self-hosted free, hosted service subscription?

2. **Legal Compliance**:
   - GDPR implications for scraping public data?
   - Right to be forgotten for discovered images?
   - Copyright on found images (user viewing vs. storing)?

3. **Ethical Boundaries**:
   - Should there be age limits (no childhood photos without parental consent)?
   - How to handle sensitive discoveries (news events, accidents)?
   - What if user finds photos they don't want to see?

### User Experience

1. **Onboarding Complexity**:
   - Is 30-60 minute initial interview too long?
   - Can we gamify the process (achievements, progress bars)?

2. **Review Queue Fatigue**:
   - If 100+ images need review, will users abandon the process?
   - Should we auto-approve high-confidence matches (>95%)?

3. **Timeline Gaps**:
   - How do we handle periods with no data?
   - Should AI proactively suggest how to fill gaps?

---

## Next Steps

### Phase 1: Prototype (Weeks 1-4)
1. Build basic timeline interview system
2. Create encrypted local database
3. Implement user photo upload and EXIF parsing
4. Develop simple timeline visualization

### Phase 2: Core AI (Weeks 5-8)
1. Integrate face_recognition library
2. Build pattern recognition engine
3. Develop web scraping framework
4. Create review queue UI

### Phase 3: Data Sources (Weeks 9-12)
1. Integrate 3-5 priority data sources (news, tourism)
2. Test facial recognition on real-world data
3. Refine search algorithms based on results
4. Build self-hosted automation scripts

### Phase 4: Beta Testing (Weeks 13-16)
1. Internal testing with 5-10 users
2. Gather feedback on UX and accuracy
3. Iterate on privacy controls
4. Prepare for public release

---

## Appendix: Logo Concept

**TPTP** - Two Teepees (⛺⛺)

**Design Rationale**:
- Two teepees represent past and present
- Journey metaphor: traveling through one's life
- Shelters of memory and experience
- Simple, recognizable icon

**Visual Style**:
- Minimalist line art
- Warm earthy tones (brown, orange, beige)
- Could animate: left teepee (past) fading, right teepee (present) solid

---

## Contact & Collaboration

**Creator**: Marald Bes
**Date**: February 5, 2026
**Status**: Concept stage - seeking feedback and technical validation

---

**End of PRD**
