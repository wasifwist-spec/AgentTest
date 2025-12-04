# Data Model: EdAI Educator Portal

**Feature**: 001-educator-portal
**Date**: 2025-11-16
**Database**: PostgreSQL 16+

## Overview

This document defines the database schema for the EdAI Educator Portal. The design uses PostgreSQL's hybrid approach: relational tables for structured data (users, sessions) and JSONB columns for flexible content structures (worksheets vs lesson plans have different fields).

---

## Entity Relationship Diagram

```
┌──────────────┐         ┌──────────────────┐         ┌────────────────┐
│   Educator   │────────<│     Content      │────────<│ ContentAudit   │
│              │ 1     n │                  │ 1     n │                │
│ - id (PK)    │         │ - id (PK)        │         │ - audit_id (PK)│
│ - email      │         │ - educator_id FK │         │ - content_id FK│
│ - password   │         │ - type           │         │ - version      │
│ - created_at │         │ - title          │         │ - snapshot     │
└──────────────┘         │ - content (JSONB)│         │ - changed_at   │
        │                │ - version        │         └────────────────┘
        │                │ - created_at     │
        │                └──────────────────┘
        │                         │
        │                         │
        │                ┌────────────────┐
        │                │   ExportFile   │
        │                │                │
        │                │ - id (PK)      │
        │                │ - content_id FK│
        │                │ - file_url     │
        │                │ - format       │
        │                │ - file_size    │
        │                │ - created_at   │
        │                └────────────────┘
        │
        │
┌───────────────┐
│    Session    │
│               │
│ - id (PK)     │
│ - educator_id │
│ - token       │
│ - expires_at  │
│ - created_at  │
└───────────────┘
```

---

## Core Entities

### 1. Educator

Represents a registered user (medical educator) who creates content.

**Table**: `educators`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY, DEFAULT uuid_generate_v4() | Unique educator identifier |
| email | VARCHAR(255) | UNIQUE, NOT NULL | Educator's email address |
| password_hash | VARCHAR(255) | NOT NULL | bcrypt hashed password (12 rounds) |
| name | VARCHAR(255) | | Educator's full name |
| institution | VARCHAR(255) | | Medical institution/hospital name |
| specialty | VARCHAR(100) | | Medical specialty (e.g., "Cardiology", "Pediatrics") |
| storage_used | BIGINT | DEFAULT 0, CHECK (storage_used >= 0) | Storage used in bytes (max 500MB = 524,288,000) |
| preferences | JSONB | DEFAULT '{}' | User preferences (theme, default difficulty, etc.) |
| status | VARCHAR(20) | DEFAULT 'active', CHECK (status IN ('active', 'suspended', 'deleted')) | Account status |
| created_at | TIMESTAMP | DEFAULT NOW() | Account creation timestamp |
| updated_at | TIMESTAMP | DEFAULT NOW() | Last profile update timestamp |

**Indexes**:
```sql
CREATE UNIQUE INDEX idx_educators_email ON educators(email);
CREATE INDEX idx_educators_status ON educators(status);
CREATE INDEX idx_educators_created_at ON educators(created_at DESC);
```

**Validation Rules** (from FR-012, FR-025):
- Email must be valid format (validated via Pydantic)
- Password must be >= 8 characters, hashed with bcrypt salt rounds = 12
- Storage_used cannot exceed 524,288,000 bytes (500MB per FR-026)
- Notify user at 419,430,400 bytes (80% of 500MB per FR-027)

---

### 2. Content

Stores generated worksheets and lesson plans with version history.

**Table**: `content`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY, DEFAULT uuid_generate_v4() | Unique content identifier |
| educator_id | UUID | FOREIGN KEY REFERENCES educators(id) ON DELETE CASCADE, NOT NULL | Content creator |
| type | VARCHAR(20) | NOT NULL, CHECK (type IN ('worksheet', 'lesson_plan')) | Content type |
| title | VARCHAR(500) | NOT NULL | Content title |
| topic | VARCHAR(255) | NOT NULL | Medical topic (e.g., "Cardiac Arrhythmias") |
| difficulty_level | VARCHAR(20) | CHECK (difficulty_level IN ('medical_student', 'intern', 'resident', 'fellow')) | Target audience level |
| content | JSONB | NOT NULL | Flexible content structure (see schemas below) |
| metadata | JSONB | DEFAULT '{}' | Generation metadata (model used, parameters, token count) |
| version | INTEGER | DEFAULT 1, CHECK (version > 0) | Current version number |
| status | VARCHAR(20) | DEFAULT 'draft', CHECK (status IN ('draft', 'published', 'archived')) | Content status |
| search_vector | TSVECTOR | | Full-text search vector (auto-generated) |
| created_at | TIMESTAMP | DEFAULT NOW() | Initial creation timestamp |
| updated_at | TIMESTAMP | DEFAULT NOW() | Last modification timestamp |

**Indexes**:
```sql
CREATE INDEX idx_content_educator ON content(educator_id, created_at DESC);
CREATE INDEX idx_content_type ON content(type);
CREATE INDEX idx_content_status ON content(status);
CREATE INDEX idx_content_topic ON content(topic);
CREATE INDEX idx_content_search_gin ON content USING GIN(content jsonb_path_ops);
CREATE INDEX idx_content_search_vector ON content USING GIN(search_vector);
```

**Full-Text Search Setup** (for SC-012: search < 2 sec):
```sql
-- Add tsvector column for full-text search
ALTER TABLE content ADD COLUMN search_vector tsvector;

-- Create trigger to auto-update search vector
CREATE OR REPLACE FUNCTION content_search_vector_update() RETURNS TRIGGER AS $$
BEGIN
  NEW.search_vector :=
    setweight(to_tsvector('english', COALESCE(NEW.title, '')), 'A') ||
    setweight(to_tsvector('english', COALESCE(NEW.topic, '')), 'B') ||
    setweight(to_tsvector('english', COALESCE(NEW.content::text, '')), 'C');
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER tsvectorupdate BEFORE INSERT OR UPDATE ON content
FOR EACH ROW EXECUTE FUNCTION content_search_vector_update();
```

**JSONB Content Schemas**:

**Worksheet Schema**:
```json
{
  "questions": [
    {
      "id": "q1",
      "type": "multiple_choice" | "short_answer" | "case_scenario",
      "question_text": "What is the first-line treatment for atrial fibrillation?",
      "options": ["A) Beta-blocker", "B) Calcium channel blocker", "C) Digoxin"],
      "correct_answer": "A",
      "explanation": "Beta-blockers are first-line for rate control...",
      "difficulty": "medium",
      "learning_objectives": ["Identify AFib treatment protocols"]
    }
  ],
  "answer_key": {
    "q1": {
      "answer": "A",
      "rationale": "Beta-blockers reduce heart rate...",
      "references": ["ACC/AHA 2023 Guidelines"]
    }
  },
  "settings": {
    "question_count": 10,
    "time_allocation_minutes": 30,
    "include_diagrams": false
  }
}
```

**Lesson Plan Schema**:
```json
{
  "learning_objectives": [
    "Identify common cardiac arrhythmias on ECG",
    "Describe initial management of unstable arrhythmias"
  ],
  "session_details": {
    "duration_minutes": 60,
    "format": "lecture" | "small_group" | "simulation",
    "target_learners": "intern"
  },
  "activities": [
    {
      "id": "act1",
      "type": "introduction",
      "duration_minutes": 10,
      "description": "Review cardiac conduction system anatomy",
      "materials": ["ECG simulator", "Slides"]
    },
    {
      "id": "act2",
      "type": "core_content",
      "duration_minutes": 30,
      "description": "Classify arrhythmias by mechanism",
      "teaching_methods": ["Lecture", "Case discussion"]
    }
  ],
  "assessment": {
    "type": "formative",
    "method": "ECG interpretation quiz",
    "timing": "end_of_session"
  },
  "resources": [
    {
      "title": "ACLS Guidelines 2023",
      "url": "https://example.com/acls",
      "type": "reference"
    }
  ]
}
```

**Validation Rules** (from FR-001 to FR-011):
- Title must be 1-500 characters
- Content JSONB must match type-specific schema
- Version increments on each update (FR-011: minimum 5 versions tracked in audit table)
- Search vector auto-updates on content changes

---

### 3. ContentAudit

Tracks version history for content edits (FR-011: minimum 5 previous versions).

**Table**: `content_audit`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| audit_id | BIGSERIAL | PRIMARY KEY | Unique audit entry identifier |
| content_id | UUID | FOREIGN KEY REFERENCES content(id) ON DELETE CASCADE, NOT NULL | Content being tracked |
| educator_id | UUID | NOT NULL | Who made the change |
| action | VARCHAR(10) | NOT NULL, CHECK (action IN ('INSERT', 'UPDATE', 'DELETE')) | Type of change |
| version | INTEGER | NOT NULL | Version number at time of change |
| content_snapshot | JSONB | NOT NULL | Full content state at this version |
| changed_at | TIMESTAMP | DEFAULT NOW() | When change occurred |
| change_summary | TEXT | | Optional description of changes |

**Indexes**:
```sql
CREATE INDEX idx_audit_content ON content_audit(content_id, version DESC);
CREATE INDEX idx_audit_changed_at ON content_audit(changed_at DESC);
```

**Audit Trigger** (auto-populate on content changes):
```sql
CREATE OR REPLACE FUNCTION audit_content_changes() RETURNS TRIGGER AS $$
BEGIN
  IF (TG_OP = 'DELETE') THEN
    INSERT INTO content_audit (content_id, educator_id, action, version, content_snapshot)
    VALUES (OLD.id, OLD.educator_id, 'DELETE', OLD.version, row_to_json(OLD)::jsonb);
    RETURN OLD;
  ELSIF (TG_OP = 'UPDATE') THEN
    INSERT INTO content_audit (content_id, educator_id, action, version, content_snapshot)
    VALUES (NEW.id, NEW.educator_id, 'UPDATE', NEW.version, row_to_json(NEW)::jsonb);
    RETURN NEW;
  ELSIF (TG_OP = 'INSERT') THEN
    INSERT INTO content_audit (content_id, educator_id, action, version, content_snapshot)
    VALUES (NEW.id, NEW.educator_id, 'INSERT', NEW.version, row_to_json(NEW)::jsonb);
    RETURN NEW;
  END IF;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER content_audit_trigger
AFTER INSERT OR UPDATE OR DELETE ON content
FOR EACH ROW EXECUTE FUNCTION audit_content_changes();
```

**Partitioning Strategy** (for scalability):
After 50,000 audit records, partition by month to maintain query performance:
```sql
-- Convert to partitioned table
ALTER TABLE content_audit PARTITION BY RANGE (changed_at);

-- Create monthly partitions
CREATE TABLE content_audit_2025_01 PARTITION OF content_audit
  FOR VALUES FROM ('2025-01-01') TO ('2025-02-01');

CREATE TABLE content_audit_2025_02 PARTITION OF content_audit
  FOR VALUES FROM ('2025-02-01') TO ('2025-03-01');

-- Automate partition creation with pg_cron or application logic
```

---

### 4. ExportFile

Tracks generated PDF/Word exports stored in Cloudflare R2.

**Table**: `export_files`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY, DEFAULT uuid_generate_v4() | Unique export identifier |
| content_id | UUID | FOREIGN KEY REFERENCES content(id) ON DELETE CASCADE, NOT NULL | Content being exported |
| educator_id | UUID | FOREIGN KEY REFERENCES educators(id) ON DELETE CASCADE, NOT NULL | Who requested export |
| file_url | VARCHAR(1000) | NOT NULL | Cloudflare R2 pre-signed URL or permanent URL |
| file_key | VARCHAR(500) | NOT NULL | R2 object key (e.g., "users/{user_id}/exports/{export_id}.pdf") |
| format | VARCHAR(10) | NOT NULL, CHECK (format IN ('pdf', 'docx', 'txt')) | Export format |
| file_size | BIGINT | NOT NULL, CHECK (file_size > 0) | File size in bytes |
| status | VARCHAR(20) | DEFAULT 'pending', CHECK (status IN ('pending', 'completed', 'failed')) | Export generation status |
| created_at | TIMESTAMP | DEFAULT NOW() | Export request timestamp |
| expires_at | TIMESTAMP | | Optional expiration date (auto-delete old exports) |

**Indexes**:
```sql
CREATE INDEX idx_exports_educator ON export_files(educator_id, created_at DESC);
CREATE INDEX idx_exports_content ON export_files(content_id);
CREATE INDEX idx_exports_expires ON export_files(expires_at) WHERE expires_at IS NOT NULL;
```

**Validation Rules** (from FR-019, FR-020):
- Format must be pdf, docx, or txt
- File size counts toward educator's storage_used quota (500MB limit)
- Exports older than 90 days auto-expire (lifecycle policy)

**Lifecycle Management** (delete old exports):
```sql
-- Nightly cleanup job (run via pg_cron or application scheduler)
DELETE FROM export_files
WHERE expires_at < NOW() AND status = 'completed';
```

---

### 5. Session

Manages active user sessions (FR-014: 60-minute timeout).

**Table**: `sessions`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY, DEFAULT uuid_generate_v4() | Unique session identifier |
| educator_id | UUID | FOREIGN KEY REFERENCES educators(id) ON DELETE CASCADE, NOT NULL | Session owner |
| token | VARCHAR(512) | UNIQUE, NOT NULL | JWT token or session token hash |
| ip_address | INET | | Client IP address (for security auditing) |
| user_agent | TEXT | | Client user agent string |
| last_activity | TIMESTAMP | DEFAULT NOW() | Last request timestamp |
| expires_at | TIMESTAMP | NOT NULL | Session expiration (60 minutes from creation) |
| created_at | TIMESTAMP | DEFAULT NOW() | Session creation timestamp |

**Indexes**:
```sql
CREATE INDEX idx_sessions_educator ON sessions(educator_id);
CREATE INDEX idx_sessions_token ON sessions(token);
CREATE INDEX idx_sessions_expires ON sessions(expires_at);
```

**Session Management Logic**:
```sql
-- Auto-cleanup expired sessions (run every 15 minutes)
DELETE FROM sessions WHERE expires_at < NOW();

-- Update last_activity on each authenticated request
UPDATE sessions
SET last_activity = NOW(),
    expires_at = NOW() + INTERVAL '60 minutes'
WHERE token = :session_token AND expires_at > NOW();
```

**Validation Rules** (from FR-014):
- Session expires after 60 minutes of inactivity
- Token must be unique and securely generated (JWT or random 256-bit hash)
- Expired sessions auto-delete via scheduled cleanup

---

### 6. GenerationRequest (Optional - for analytics)

Tracks AI content generation requests for monitoring and cost tracking (FR-017).

**Table**: `generation_requests`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY, DEFAULT uuid_generate_v4() | Unique request identifier |
| educator_id | UUID | FOREIGN KEY REFERENCES educators(id) ON DELETE CASCADE, NOT NULL | Who requested generation |
| content_id | UUID | FOREIGN KEY REFERENCES content(id) ON DELETE SET NULL | Generated content (if successful) |
| content_type | VARCHAR(20) | NOT NULL | 'worksheet' or 'lesson_plan' |
| prompt_text | TEXT | NOT NULL | User input prompt/topic |
| parameters | JSONB | DEFAULT '{}' | Generation parameters (difficulty, question count, etc.) |
| model_used | VARCHAR(50) | | LLM model (e.g., "gpt-4o-2024-11-20", "claude-3-7-sonnet") |
| tokens_input | INTEGER | | Input tokens consumed |
| tokens_output | INTEGER | | Output tokens generated |
| cost_usd | DECIMAL(10, 6) | | Estimated API cost in USD |
| duration_seconds | DECIMAL(6, 2) | | Time taken to generate (for SC-002: < 20 sec avg) |
| status | VARCHAR(20) | NOT NULL, CHECK (status IN ('pending', 'completed', 'failed', 'timeout')) | Request status |
| error_message | TEXT | | Error details if failed |
| created_at | TIMESTAMP | DEFAULT NOW() | Request timestamp |

**Indexes**:
```sql
CREATE INDEX idx_generation_educator ON generation_requests(educator_id, created_at DESC);
CREATE INDEX idx_generation_status ON generation_requests(status);
CREATE INDEX idx_generation_model ON generation_requests(model_used);
CREATE INDEX idx_generation_created ON generation_requests(created_at DESC);
```

**Analytics Queries**:
```sql
-- Average generation time (SC-002: target < 20 sec)
SELECT AVG(duration_seconds) AS avg_duration
FROM generation_requests
WHERE status = 'completed' AND created_at > NOW() - INTERVAL '7 days';

-- Total API costs
SELECT SUM(cost_usd) AS total_cost_usd
FROM generation_requests
WHERE created_at > NOW() - INTERVAL '30 days';

-- Success rate (SC-010: target 95%)
SELECT
  COUNT(*) FILTER (WHERE status = 'completed') * 100.0 / COUNT(*) AS success_rate
FROM generation_requests
WHERE created_at > NOW() - INTERVAL '7 days';
```

---

## Database Initialization Script

```sql
-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Enable pg_trgm for trigram similarity search
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Create educators table
CREATE TABLE educators (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  email VARCHAR(255) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  name VARCHAR(255),
  institution VARCHAR(255),
  specialty VARCHAR(100),
  storage_used BIGINT DEFAULT 0 CHECK (storage_used >= 0 AND storage_used <= 524288000),
  preferences JSONB DEFAULT '{}',
  status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'suspended', 'deleted')),
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

CREATE UNIQUE INDEX idx_educators_email ON educators(email);
CREATE INDEX idx_educators_status ON educators(status);

-- Create content table
CREATE TABLE content (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  educator_id UUID NOT NULL REFERENCES educators(id) ON DELETE CASCADE,
  type VARCHAR(20) NOT NULL CHECK (type IN ('worksheet', 'lesson_plan')),
  title VARCHAR(500) NOT NULL,
  topic VARCHAR(255) NOT NULL,
  difficulty_level VARCHAR(20) CHECK (difficulty_level IN ('medical_student', 'intern', 'resident', 'fellow')),
  content JSONB NOT NULL,
  metadata JSONB DEFAULT '{}',
  version INTEGER DEFAULT 1 CHECK (version > 0),
  status VARCHAR(20) DEFAULT 'draft' CHECK (status IN ('draft', 'published', 'archived')),
  search_vector TSVECTOR,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_content_educator ON content(educator_id, created_at DESC);
CREATE INDEX idx_content_search_gin ON content USING GIN(content jsonb_path_ops);
CREATE INDEX idx_content_search_vector ON content USING GIN(search_vector);

-- Full-text search trigger
CREATE OR REPLACE FUNCTION content_search_vector_update() RETURNS TRIGGER AS $$
BEGIN
  NEW.search_vector :=
    setweight(to_tsvector('english', COALESCE(NEW.title, '')), 'A') ||
    setweight(to_tsvector('english', COALESCE(NEW.topic, '')), 'B') ||
    setweight(to_tsvector('english', COALESCE(NEW.content::text, '')), 'C');
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER tsvectorupdate BEFORE INSERT OR UPDATE ON content
FOR EACH ROW EXECUTE FUNCTION content_search_vector_update();

-- Create content_audit table
CREATE TABLE content_audit (
  audit_id BIGSERIAL PRIMARY KEY,
  content_id UUID NOT NULL,
  educator_id UUID NOT NULL,
  action VARCHAR(10) NOT NULL CHECK (action IN ('INSERT', 'UPDATE', 'DELETE')),
  version INTEGER NOT NULL,
  content_snapshot JSONB NOT NULL,
  changed_at TIMESTAMP DEFAULT NOW(),
  change_summary TEXT
);

CREATE INDEX idx_audit_content ON content_audit(content_id, version DESC);

-- Audit trigger
CREATE OR REPLACE FUNCTION audit_content_changes() RETURNS TRIGGER AS $$
BEGIN
  IF (TG_OP = 'DELETE') THEN
    INSERT INTO content_audit (content_id, educator_id, action, version, content_snapshot)
    VALUES (OLD.id, OLD.educator_id, 'DELETE', OLD.version, row_to_json(OLD)::jsonb);
    RETURN OLD;
  ELSIF (TG_OP = 'UPDATE') THEN
    INSERT INTO content_audit (content_id, educator_id, action, version, content_snapshot)
    VALUES (NEW.id, NEW.educator_id, 'UPDATE', NEW.version, row_to_json(NEW)::jsonb);
    RETURN NEW;
  ELSIF (TG_OP = 'INSERT') THEN
    INSERT INTO content_audit (content_id, educator_id, action, version, content_snapshot)
    VALUES (NEW.id, NEW.educator_id, 'INSERT', NEW.version, row_to_json(NEW)::jsonb);
    RETURN NEW;
  END IF;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER content_audit_trigger
AFTER INSERT OR UPDATE OR DELETE ON content
FOR EACH ROW EXECUTE FUNCTION audit_content_changes();

-- Create export_files table
CREATE TABLE export_files (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  content_id UUID NOT NULL REFERENCES content(id) ON DELETE CASCADE,
  educator_id UUID NOT NULL REFERENCES educators(id) ON DELETE CASCADE,
  file_url VARCHAR(1000) NOT NULL,
  file_key VARCHAR(500) NOT NULL,
  format VARCHAR(10) NOT NULL CHECK (format IN ('pdf', 'docx', 'txt')),
  file_size BIGINT NOT NULL CHECK (file_size > 0),
  status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'completed', 'failed')),
  created_at TIMESTAMP DEFAULT NOW(),
  expires_at TIMESTAMP
);

CREATE INDEX idx_exports_educator ON export_files(educator_id, created_at DESC);

-- Create sessions table
CREATE TABLE sessions (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  educator_id UUID NOT NULL REFERENCES educators(id) ON DELETE CASCADE,
  token VARCHAR(512) UNIQUE NOT NULL,
  ip_address INET,
  user_agent TEXT,
  last_activity TIMESTAMP DEFAULT NOW(),
  expires_at TIMESTAMP NOT NULL,
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_sessions_educator ON sessions(educator_id);
CREATE INDEX idx_sessions_token ON sessions(token);

-- Create generation_requests table (optional analytics)
CREATE TABLE generation_requests (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  educator_id UUID NOT NULL REFERENCES educators(id) ON DELETE CASCADE,
  content_id UUID REFERENCES content(id) ON DELETE SET NULL,
  content_type VARCHAR(20) NOT NULL,
  prompt_text TEXT NOT NULL,
  parameters JSONB DEFAULT '{}',
  model_used VARCHAR(50),
  tokens_input INTEGER,
  tokens_output INTEGER,
  cost_usd DECIMAL(10, 6),
  duration_seconds DECIMAL(6, 2),
  status VARCHAR(20) NOT NULL CHECK (status IN ('pending', 'completed', 'failed', 'timeout')),
  error_message TEXT,
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_generation_educator ON generation_requests(educator_id, created_at DESC);
CREATE INDEX idx_generation_status ON generation_requests(status);
```

---

## Performance Optimization

### Query Optimization (SC-012: search < 2 sec for 500 items)

1. **Full-Text Search**:
```sql
-- Fast search with ranking
SELECT id, title, topic, ts_rank(search_vector, query) AS rank
FROM content, to_tsquery('english', 'cardiac & arrhythmia') AS query
WHERE search_vector @@ query
  AND educator_id = :user_id
ORDER BY rank DESC
LIMIT 20;
```

2. **JSONB Queries**:
```sql
-- Find worksheets with specific question type
SELECT id, title, content->>'questions' AS questions
FROM content
WHERE type = 'worksheet'
  AND content @> '{"questions": [{"type": "case_scenario"}]}';
```

3. **Connection Pooling**:
- Use `asyncpg` with pool size: min 5, max 20 connections
- Configure `pool_pre_ping=True` to avoid stale connections

### Storage Optimization

1. **Audit Table Partitioning**:
- Partition by month after 50,000 records
- Retain last 12 months, archive older data to S3

2. **Index Maintenance**:
```sql
-- Reindex monthly to maintain performance
REINDEX TABLE content;
REINDEX TABLE content_audit;
```

3. **Vacuum Strategy**:
```sql
-- Auto-vacuum settings in postgresql.conf
autovacuum = on
autovacuum_vacuum_scale_factor = 0.1
autovacuum_analyze_scale_factor = 0.05
```

---

## Migration Strategy

### Schema Versioning

Use Alembic (Python) for database migrations:
```python
# migrations/env.py
from alembic import op
import sqlalchemy as sa

def upgrade():
    op.create_table(
        'educators',
        sa.Column('id', sa.UUID(), server_default=sa.text('uuid_generate_v4()'), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        # ... other columns
        sa.PrimaryKeyConstraint('id')
    )

def downgrade():
    op.drop_table('educators')
```

### Data Migration

For schema changes affecting existing data:
```sql
-- Example: Add new column with default value
ALTER TABLE content ADD COLUMN tags VARCHAR(255)[] DEFAULT '{}';

-- Backfill data
UPDATE content SET tags = ARRAY['medical', content->>'topic']
WHERE tags IS NULL OR tags = '{}';
```

---

## Backup & Recovery

1. **Automated Backups**:
- AWS RDS: Enable automated backups (7-day retention)
- Daily snapshots at 3 AM UTC
- Point-in-time recovery enabled

2. **Disaster Recovery**:
- Multi-AZ deployment for high availability
- Cross-region backup replication for critical data
- Recovery Time Objective (RTO): 1 hour
- Recovery Point Objective (RPO): 1 hour

---

## Security Considerations

1. **Access Control**:
- Application uses dedicated PostgreSQL role with limited privileges
- No direct database access for educators (only via API)
- Row-level security policies for multi-tenancy:
```sql
ALTER TABLE content ENABLE ROW LEVEL SECURITY;

CREATE POLICY content_isolation ON content
  USING (educator_id = current_setting('app.current_user_id')::UUID);
```

2. **Data Encryption**:
- Enable at-rest encryption (AWS RDS encryption)
- TLS for all database connections
- Sensitive fields (password_hash) never logged

3. **Audit Logging**:
- Log all DDL changes (CREATE, ALTER, DROP)
- Monitor failed login attempts via sessions table
- Alert on unusual query patterns (e.g., full table scans)

---

## Monitoring Queries

```sql
-- Check storage usage per educator (FR-027: notify at 80%)
SELECT id, email, storage_used,
       ROUND(storage_used * 100.0 / 524288000, 2) AS percent_used
FROM educators
WHERE storage_used > 419430400  -- 80% of 500MB
ORDER BY storage_used DESC;

-- Find educators approaching storage limit
SELECT id, email, storage_used
FROM educators
WHERE storage_used BETWEEN 419430400 AND 524288000;

-- Average content generation time (SC-002)
SELECT AVG(duration_seconds) AS avg_generation_time
FROM generation_requests
WHERE status = 'completed' AND created_at > NOW() - INTERVAL '7 days';

-- Success rate (SC-010: target 95%)
SELECT
  COUNT(*) FILTER (WHERE status = 'completed') * 100.0 / COUNT(*) AS success_rate_percent
FROM generation_requests
WHERE created_at > NOW() - INTERVAL '7 days';
```

---

## Summary

This data model provides:
- **Flexibility**: JSONB columns for varied content structures
- **Performance**: Full-text search, JSONB indexing, connection pooling
- **Scalability**: Partitioning strategy for audit tables, optimized indexes
- **Compliance**: Version history (FR-011), storage quotas (FR-026), audit logging (FR-017)
- **Security**: Row-level security, encryption at rest/in transit, access controls

The schema supports all functional requirements while maintaining query performance for 10,000+ content items in year 1.
