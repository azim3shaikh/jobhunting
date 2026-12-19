# Personal AI Job Agent - Database Design

## 1. Database Overview

- **Database**: PostgreSQL (via Supabase)
- **Extensions**: `pgvector` for semantic search, `uuid-ossp` for UUIDs
- **Authentication**: Supabase Auth (managed)
- **Row Level Security (RLS)**: Enabled on all user-scoped tables

## 2. Entity Relationship Diagram

```
┌─────────────────┐       ┌─────────────────┐       ┌─────────────────┐
│   candidates    │       │   resumes       │       │  resume_sections│
├─────────────────┤       ├─────────────────┤       ├─────────────────┤
│ id (PK)         │◄──────│ id (PK)         │◄──────│ id (PK)         │
│ user_id (FK)    │       │ candidate_id(FK)│       │ resume_id (FK)  │
│ email           │       │ title           │       │ section_type    │
│ full_name       │       │ is_master       │       │ content (JSONB) │
│ headline        │       │ content (JSONB) │       │ display_order   │
│ location        │       │ version         │       └─────────────────┘
│ phone           │       │ created_at      │
│ linkedin_url    │       │ updated_at      │
│ github_url      │       └────────┬────────┘
│ portfolio_url   │                │
│ summary         │                │
│ created_at      │                │
│ updated_at      │                │
└────────┬────────┘                │
         │                         │
         │              ┌──────────┴──────────┐
         │              │                     │
         ▼              ▼                     ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│ candidate_skills│ │ candidate_exp   │ │ candidate_edu   │
├─────────────────┤ ├─────────────────┤ ├─────────────────┤
│ id (PK)         │ │ id (PK)         │ │ id (PK)         │
│ candidate_id(FK)│ │ candidate_id(FK)│ │ candidate_id(FK)│
│ skill_name      │ │ company         │ │ institution     │
│ proficiency     │ │ title           │ │ degree          │
│ category        │ │ location        │ │ field_of_study  │
│ years_experience│ │ start_date      │ │ start_date      │
│ is_verified     │ │ end_date        │ │ end_date        │
│ source          │ │ is_current      │ │ grade           │
│ created_at      │ │ description     │ │ activities      │
└─────────────────┘ │ achievements    │ └─────────────────┘
                    │ technologies    │
                    └─────────────────┘
                    ┌─────────────────┐
                    │ candidate_certs │
                    ├─────────────────┤
                    │ id (PK)         │
                    │ candidate_id(FK)│
                    │ name            │
                    │ issuer          │
                    │ issue_date      │
                    │ expiry_date     │
                    │ credential_id   │
                    │ url             │
                    └─────────────────┘
                    ┌─────────────────┐
                    │ candidate_proj  │
                    ├─────────────────┤
                    │ id (PK)         │
                    │ candidate_id(FK)│
                    │ name            │
                    │ description     │
                    │ url             │
                    │ start_date      │
                    │ end_date        │
                    │ technologies    │
                    └─────────────────┘

┌─────────────────┐       ┌─────────────────┐       ┌─────────────────┐
│     jobs        │       │  job_analysis   │       │  job_matches    │
├─────────────────┤       ├─────────────────┤       ├─────────────────┤
│ id (PK)         │◄──────│ id (PK)         │◄──────│ id (PK)         │
│ source          │       │ job_id (FK)     │       │ job_id (FK)     │
│ source_url      │       │ title           │       │ candidate_id(FK)│
│ source_job_id   │       │ company         │       │ match_score     │
│ title           │       │ location        │       │ match_details   │
│ company         │       │ employment_type │       │ (JSONB)         │
│ location        │       │ experience_level│       │ status          │
│ description     │       │ salary_min      │       │ created_at      │
│ description_html│       │ salary_max      │       │ reviewed_at     │
│ posted_date     │       │ salary_currency │       └─────────────────┘
│ scraped_at      │       │ remote_policy   │
│ is_active       │       │ visa_sponsorship│
│ created_at      │       │ required_skills │
│ updated_at      │       │ preferred_skills│
└────────┬────────┘       │ nice_to_have    │
         │               │ responsibilities  │
         │               │ benefits          │
         │               │ culture_signals   │
         │               │ embedding (vec)   │
         │               │ analyzed_at       │
         │               │ model_version     │
         │               └─────────────────┘
         │
         ▼
┌─────────────────┐       ┌─────────────────┐       ┌─────────────────┐
│  shortlist      │       │ applications    │       │ app_timeline    │
├─────────────────┤       ├─────────────────┤       ├─────────────────┤
│ id (PK)         │       │ id (PK)         │       │ id (PK)         │
│ candidate_id(FK)│       │ candidate_id(FK)│       │ application_id  │
│ job_id (FK)     │       │ job_id (FK)     │       │ (FK)            │
│ match_score     │       │ resume_id (FK)  │       │ status          │
│ priority        │       │ cover_letter    │       │ notes           │
│ notes           │       │ status          │       │ changed_by      │
│ added_at        │       │ submitted_at    │       │ created_at      │
│ reviewed_at     │       │ source          │       └─────────────────┘
│ removed_at      │       │ external_id     │
└─────────────────┘       │ metadata (JSONB)│
                          │ created_at      │
                          │ updated_at      │
                          └─────────────────┘

┌─────────────────┐       ┌─────────────────┐       ┌─────────────────┐
│  notifications  │       │  job_sources    │       │  audit_logs     │
├─────────────────┤       ├─────────────────┤       ├─────────────────┤
│ id (PK)         │       │ id (PK)         │       │ id (PK)         │
│ user_id (FK)    │       │ name            │       │ user_id (FK)    │
│ type            │       │ base_url        │       │ action          │
│ title           │       │ api_config      │       │ entity_type     │
│ message         │       │ rate_limit      │       │ entity_id       │
│ data (JSONB)    │       │ is_active       │       │ old_values      │
│ is_read         │       │ last_scraped    │       │ new_values      │
│ created_at      │       │ created_at      │       │ ip_address      │
│ read_at         │       └─────────────────┘       │ user_agent      │
└─────────────────┘                                 │ created_at      │
                                                    └─────────────────┘
```

## 3. Table Definitions

### 3.1 Core Tables

#### candidates
```sql
CREATE TABLE candidates (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    email VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    headline VARCHAR(500),
    location VARCHAR(255),
    phone VARCHAR(50),
    linkedin_url VARCHAR(500),
    github_url VARCHAR(500),
    portfolio_url VARCHAR(500),
    summary TEXT,
    visa_status VARCHAR(100),
    notice_period_days INTEGER,
    salary_expectation_min INTEGER,
    salary_expectation_max INTEGER,
    salary_currency VARCHAR(3) DEFAULT 'USD',
    preferred_locations TEXT[],
    preferred_employment_types TEXT[],
    remote_preference VARCHAR(50),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id)
);

-- RLS Policy
ALTER TABLE candidates ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can manage own profile" ON candidates
    FOR ALL USING (auth.uid() = user_id);
```

#### resumes
```sql
CREATE TABLE resumes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    candidate_id UUID NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    is_master BOOLEAN DEFAULT FALSE,
    content JSONB NOT NULL,  -- Structured resume data
    version INTEGER DEFAULT 1,
    latex_source TEXT,       -- For PDF generation
    pdf_url VARCHAR(500),    -- Supabase storage URL
    ats_score INTEGER,       -- 0-100
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Only one master resume per candidate
CREATE UNIQUE INDEX one_master_resume ON resumes(candidate_id) WHERE is_master = TRUE;

-- RLS Policy
ALTER TABLE resumes ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can manage own resumes" ON resumes
    FOR ALL USING (
        EXISTS (SELECT 1 FROM candidates WHERE id = resumes.candidate_id AND user_id = auth.uid())
    );
```

#### resume_sections
```sql
CREATE TABLE resume_sections (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    resume_id UUID NOT NULL REFERENCES resumes(id) ON DELETE CASCADE,
    section_type VARCHAR(50) NOT NULL,  -- 'summary', 'experience', 'education', 'skills', 'projects', 'certifications', 'custom'
    content JSONB NOT NULL,             -- Structured section content
    display_order INTEGER DEFAULT 0,
    is_visible BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- RLS Policy (via resume -> candidate)
ALTER TABLE resume_sections ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can manage own resume sections" ON resume_sections
    FOR ALL USING (
        EXISTS (
            SELECT 1 FROM resumes r
            JOIN candidates c ON c.id = r.candidate_id
            WHERE r.id = resume_sections.resume_id AND c.user_id = auth.uid()
        )
    );
```

### 3.2 Candidate Detail Tables

#### candidate_skills
```sql
CREATE TABLE candidate_skills (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    candidate_id UUID NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
    skill_name VARCHAR(255) NOT NULL,
    proficiency VARCHAR(20) CHECK (proficiency IN ('beginner', 'intermediate', 'advanced', 'expert')),
    category VARCHAR(100),  -- 'programming', 'framework', 'tool', 'language', 'soft', 'domain'
    years_experience DECIMAL(3,1),
    is_verified BOOLEAN DEFAULT FALSE,  -- Verified by user
    source VARCHAR(50),  -- 'manual', 'resume_parse', 'linkedin', 'github'
    evidence JSONB,      -- Supporting evidence (project, certification, etc.)
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(candidate_id, skill_name)
);

-- RLS Policy
ALTER TABLE candidate_skills ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can manage own skills" ON candidate_skills
    FOR ALL USING (
        EXISTS (SELECT 1 FROM candidates WHERE id = candidate_skills.candidate_id AND user_id = auth.uid())
    );
```

#### candidate_experience
```sql
CREATE TABLE candidate_experience (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    candidate_id UUID NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
    company VARCHAR(255) NOT NULL,
    title VARCHAR(255) NOT NULL,
    location VARCHAR(255),
    start_date DATE NOT NULL,
    end_date DATE,
    is_current BOOLEAN DEFAULT FALSE,
    description TEXT,
    achievements JSONB,  -- Array of achievement strings
    technologies TEXT[], -- Technologies used
    employment_type VARCHAR(50),  -- 'full-time', 'part-time', 'contract', 'internship', 'freelance'
    company_url VARCHAR(500),
    display_order INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- RLS Policy
ALTER TABLE candidate_experience ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can manage own experience" ON candidate_experience
    FOR ALL USING (
        EXISTS (SELECT 1 FROM candidates WHERE id = candidate_experience.candidate_id AND user_id = auth.uid())
    );
```

#### candidate_education
```sql
CREATE TABLE candidate_education (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    candidate_id UUID NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
    institution VARCHAR(255) NOT NULL,
    degree VARCHAR(255) NOT NULL,
    field_of_study VARCHAR(255),
    location VARCHAR(255),
    start_date DATE,
    end_date DATE,
    grade VARCHAR(100),
    activities TEXT,
    display_order INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- RLS Policy
ALTER TABLE candidate_education ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can manage own education" ON candidate_education
    FOR ALL USING (
        EXISTS (SELECT 1 FROM candidates WHERE id = candidate_education.candidate_id AND user_id = auth.uid())
    );
```

#### candidate_certifications
```sql
CREATE TABLE candidate_certifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    candidate_id UUID NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    issuer VARCHAR(255) NOT NULL,
    issue_date DATE,
    expiry_date DATE,
    credential_id VARCHAR(255),
    credential_url VARCHAR(500),
    display_order INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- RLS Policy
ALTER TABLE candidate_certifications ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can manage own certifications" ON candidate_certifications
    FOR ALL USING (
        EXISTS (SELECT 1 FROM candidates WHERE id = candidate_certifications.candidate_id AND user_id = auth.uid())
    );
```

#### candidate_projects
```sql
CREATE TABLE candidate_projects (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    candidate_id UUID NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    url VARCHAR(500),
    github_url VARCHAR(500),
    start_date DATE,
    end_date DATE,
    technologies TEXT[],
    highlights JSONB,  -- Key achievements
    display_order INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- RLS Policy
ALTER TABLE candidate_projects ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can manage own projects" ON candidate_projects
    FOR ALL USING (
        EXISTS (SELECT 1 FROM candidates WHERE id = candidate_projects.candidate_id AND user_id = auth.uid())
    );
```

### 3.3 Job Tables

#### jobs
```sql
CREATE TABLE jobs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    source VARCHAR(50) NOT NULL,  -- 'linkedin', 'indeed', 'company_api', 'manual'
    source_url VARCHAR(1000) NOT NULL,
    source_job_id VARCHAR(255),   -- Original ID from source
    title VARCHAR(500) NOT NULL,
    company VARCHAR(255) NOT NULL,
    location VARCHAR(500),
    description TEXT,
    description_html TEXT,
    posted_date TIMESTAMPTZ,
    scraped_at TIMESTAMPTZ DEFAULT NOW(),
    expires_at TIMESTAMPTZ,
    is_active BOOLEAN DEFAULT TRUE,
    employment_type VARCHAR(50),
    experience_level VARCHAR(50),
    salary_min INTEGER,
    salary_max INTEGER,
    salary_currency VARCHAR(3),
    remote_policy VARCHAR(50),  -- 'remote', 'hybrid', 'onsite', 'flexible'
    visa_sponsorship BOOLEAN,
    application_url VARCHAR(1000),
    company_logo_url VARCHAR(500),
    company_size VARCHAR(50),
    industry VARCHAR(100),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(source, source_job_id)
);

CREATE INDEX idx_jobs_active ON jobs(is_active) WHERE is_active = TRUE;
CREATE INDEX idx_jobs_search ON jobs USING GIN (to_tsvector('english', title || ' ' || company || ' ' || COALESCE(description, '')));

-- RLS Policy (jobs are global, readable by all authenticated users)
ALTER TABLE jobs ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Authenticated users can view active jobs" ON jobs
    FOR SELECT USING (auth.role() = 'authenticated' AND is_active = TRUE);
```

#### job_analysis
```sql
CREATE TABLE job_analysis (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    job_id UUID NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
    title VARCHAR(500),
    company VARCHAR(255),
    location VARCHAR(500),
    employment_type VARCHAR(50),
    experience_level VARCHAR(50),
    salary_min INTEGER,
    salary_max INTEGER,
    salary_currency VARCHAR(3),
    remote_policy VARCHAR(50),
    visa_sponsorship BOOLEAN,
    required_skills JSONB,      -- [{name, importance, evidence}]
    preferred_skills JSONB,
    nice_to_have_skills JSONB,
    responsibilities JSONB,     -- Array of responsibility strings
    benefits JSONB,             -- Array of benefit strings
    culture_signals JSONB,      -- Extracted culture indicators
    keywords TEXT[],            -- Important keywords for matching
    embedding VECTOR(768),      -- pgvector for semantic search
    analyzed_at TIMESTAMPTZ DEFAULT NOW(),
    model_version VARCHAR(100), -- e.g., 'llama3.2:3b'
    confidence_score DECIMAL(3,2),  -- 0.00-1.00
    raw_response JSONB,         -- Full LLM response for debugging
    UNIQUE(job_id)
);

-- Vector index for semantic search
CREATE INDEX idx_job_analysis_embedding ON job_analysis USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);

-- RLS Policy
ALTER TABLE job_analysis ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Authenticated users can view job analysis" ON job_analysis
    FOR SELECT USING (
        auth.role() = 'authenticated' AND
        EXISTS (SELECT 1 FROM jobs WHERE id = job_analysis.job_id AND is_active = TRUE)
    );
```

#### job_matches
```sql
CREATE TABLE job_matches (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    job_id UUID NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
    candidate_id UUID NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
    match_score DECIMAL(4,2) NOT NULL,  -- 0.00-100.00
    match_details JSONB NOT NULL,       -- {skill_match, experience_match, location_match, salary_match, culture_match, explanation}
    skill_gaps JSONB,                   -- Missing skills with importance
    strengths JSONB,                    -- Strong matching areas
    status VARCHAR(20) DEFAULT 'new' CHECK (status IN ('new', 'reviewed', 'shortlisted', 'applied', 'rejected', 'archived')),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    reviewed_at TIMESTAMPTZ,
    UNIQUE(job_id, candidate_id)
);

CREATE INDEX idx_job_matches_candidate ON job_matches(candidate_id, status);
CREATE INDEX idx_job_matches_score ON job_candidates(candidate_id, match_score DESC);

-- RLS Policy
ALTER TABLE job_matches ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can manage own job matches" ON job_matches
    FOR ALL USING (
        EXISTS (SELECT 1 FROM candidates WHERE id = job_matches.candidate_id AND user_id = auth.uid())
    );
```

### 3.4 Application Workflow Tables

#### shortlist
```sql
CREATE TABLE shortlist (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    candidate_id UUID NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
    job_id UUID NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
    match_score DECIMAL(4,2),
    priority INTEGER DEFAULT 0,  -- Higher = more important
    notes TEXT,
    added_at TIMESTAMPTZ DEFAULT NOW(),
    reviewed_at TIMESTAMPTZ,
    removed_at TIMESTAMPTZ,
    removal_reason VARCHAR(255),
    UNIQUE(candidate_id, job_id)
);

-- RLS Policy
ALTER TABLE shortlist ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can manage own shortlist" ON shortlist
    FOR ALL USING (
        EXISTS (SELECT 1 FROM candidates WHERE id = shortlist.candidate_id AND user_id = auth.uid())
    );
```

#### applications
```sql
CREATE TABLE applications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    candidate_id UUID NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
    job_id UUID NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
    resume_id UUID NOT NULL REFERENCES resumes(id) ON DELETE RESTRICT,
    cover_letter TEXT,
    status VARCHAR(30) DEFAULT 'draft' CHECK (status IN (
        'draft', 'pending_approval', 'approved', 'submitting', 'submitted',
        'under_review', 'interview_scheduled', 'interview_completed',
        'offer_received', 'offer_accepted', 'offer_declined', 'rejected', 'withdrawn', 'archived'
    )),
    submitted_at TIMESTAMPTZ,
    source VARCHAR(50),  -- 'manual', 'linkedin_easy_apply', 'company_portal', 'email', 'api'
    external_id VARCHAR(255),  -- ID from external system
    external_status VARCHAR(100),
    metadata JSONB,  -- Additional tracking data
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_applications_candidate ON applications(candidate_id, status);
CREATE INDEX idx_applications_job ON applications(job_id);

-- RLS Policy
ALTER TABLE applications ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can manage own applications" ON applications
    FOR ALL USING (
        EXISTS (SELECT 1 FROM candidates WHERE id = applications.candidate_id AND user_id = auth.uid())
    );
```

#### application_timeline
```sql
CREATE TABLE application_timeline (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    application_id UUID NOT NULL REFERENCES applications(id) ON DELETE CASCADE,
    status VARCHAR(30) NOT NULL,
    notes TEXT,
    changed_by VARCHAR(50),  -- 'user', 'system', 'automation', 'external'
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- RLS Policy
ALTER TABLE application_timeline ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can view own application timeline" ON application_timeline
    FOR SELECT USING (
        EXISTS (
            SELECT 1 FROM applications a
            JOIN candidates c ON c.id = a.candidate_id
            WHERE a.id = application_timeline.application_id AND c.user_id = auth.uid()
        )
    );
CREATE POLICY "System can insert timeline events" ON application_timeline
    FOR INSERT WITH CHECK (true);  -- Service role bypasses
```

### 3.5 System Tables

#### job_sources
```sql
CREATE TABLE job_sources (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL UNIQUE,
    display_name VARCHAR(100) NOT NULL,
    base_url VARCHAR(500),
    api_config JSONB,  -- API keys, endpoints, headers
    rate_limit_rpm INTEGER DEFAULT 60,  -- Requests per minute
    rate_limit_rpd INTEGER DEFAULT 1000,  -- Requests per day
    is_active BOOLEAN DEFAULT TRUE,
    last_scraped_at TIMESTAMPTZ,
    last_scrape_status VARCHAR(50),
    last_scrape_error TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- RLS Policy (admin only for management)
ALTER TABLE job_sources ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Authenticated users can view active sources" ON job_sources
    FOR SELECT USING (auth.role() = 'authenticated' AND is_active = TRUE);
```

#### notifications
```sql
CREATE TABLE notifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    type VARCHAR(50) NOT NULL,  -- 'job_match', 'application_update', 'deadline', 'system', 'error'
    title VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    data JSONB,  -- Related entity IDs, action URLs
    is_read BOOLEAN DEFAULT FALSE,
    priority INTEGER DEFAULT 0,  -- Higher = more urgent
    created_at TIMESTAMPTZ DEFAULT NOW(),
    read_at TIMESTAMPTZ
);

CREATE INDEX idx_notifications_user ON notifications(user_id, is_read, created_at DESC);

-- RLS Policy
ALTER TABLE notifications ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can manage own notifications" ON notifications
    FOR ALL USING (auth.uid() = user_id);
```

#### audit_logs
```sql
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES auth.users(id) ON DELETE SET NULL,
    action VARCHAR(100) NOT NULL,
    entity_type VARCHAR(50) NOT NULL,
    entity_id UUID,
    old_values JSONB,
    new_values JSONB,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_audit_logs_user ON audit_logs(user_id, created_at DESC);
CREATE INDEX idx_audit_logs_entity ON audit_logs(entity_type, entity_id);

-- RLS Policy (users can only see their own logs)
ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can view own audit logs" ON audit_logs
    FOR SELECT USING (auth.uid() = user_id);
```

## 4. Vector Search Configuration

### 4.1 Embedding Model
- **Model**: `nomic-embed-text` via Ollama (768 dimensions)
- **Alternative**: `all-MiniLM-L6-v2` (384 dimensions) for faster indexing

### 4.2 pgvector Index
```sql
-- For 768-dim vectors, use IVFFlat with appropriate lists
CREATE INDEX idx_job_analysis_embedding ON job_analysis 
USING ivfflat (embedding vector_cosine_ops) 
WITH (lists = 100);

-- For HNSW (better recall, slower build)
-- CREATE INDEX idx_job_analysis_embedding_hnsw ON job_analysis 
-- USING hnsw (embedding vector_cosine_ops) 
-- WITH (m = 16, ef_construction = 64);
```

### 4.3 Similarity Search Query
```sql
-- Find similar jobs to a candidate profile embedding
SELECT j.*, ja.match_score, ja.match_details
FROM job_analysis ja
JOIN jobs j ON j.id = ja.job_id
WHERE ja.embedding <=> $1 < 0.7  -- Cosine distance threshold
AND j.is_active = TRUE
ORDER BY ja.embedding <=> $1
LIMIT 20;
```

## 5. Migration Strategy

### 5.1 Initial Migration (001_initial_schema.sql)
- All core tables
- RLS policies
- Indexes
- Triggers for `updated_at`

### 5.2 Triggers
```sql
-- Auto-update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply to all tables with updated_at
CREATE TRIGGER update_candidates_updated_at BEFORE UPDATE ON candidates
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
-- Repeat for all tables...
```

## 6. Seed Data

### 6.1 Default Job Sources
```sql
INSERT INTO job_sources (name, display_name, base_url, rate_limit_rpm, rate_limit_rpd) VALUES
('linkedin', 'LinkedIn', 'https://www.linkedin.com', 30, 500),
('indeed', 'Indeed', 'https://www.indeed.com', 60, 1000),
('company_api', 'Company Career Pages', NULL, 120, 5000);
```

## 7. Backup & Recovery

- **Supabase**: Automatic daily backups (7-day retention on free tier)
- **Point-in-time recovery**: Available on Pro plan
- **Export**: Use `pg_dump` for manual backups

## 8. Performance Considerations

1. **Connection Pooling**: Supabase PgBouncer (transaction mode)
2. **Query Optimization**: 
   - Use partial indexes for common filters
   - Materialized views for dashboard analytics
   - Pagination with cursor-based approach
3. **Vector Search**: 
   - Pre-filter with metadata before vector search
   - Use appropriate `lists` parameter for IVFFlat
4. **Caching**: Redis for frequently accessed data (future enhancement)

## 9. TypeScript Types (Shared with Frontend)

```typescript
// types/database.ts
export interface Candidate {
  id: string;
  user_id: string;
  email: string;
  full_name: string;
  headline: string | null;
  location: string | null;
  // ... all fields
}

export interface Resume {
  id: string;
  candidate_id: string;
  title: string;
  is_master: boolean;
  content: ResumeContent;
  version: number;
  // ...
}

export interface Job {
  id: string;
  source: JobSource;
  source_url: string;
  title: string;
  company: string;
  // ...
}

export interface JobAnalysis {
  id: string;
  job_id: string;
  required_skills: SkillRequirement[];
  preferred_skills: SkillRequirement[];
  embedding: number[];  // 768-dim
  // ...
}

export interface JobMatch {
  id: string;
  job_id: string;
  candidate_id: string;
  match_score: number;
  match_details: MatchDetails;
  status: MatchStatus;
  // ...
}

export interface Application {
  id: string;
  candidate_id: string;
  job_id: string;
  resume_id: string;
  status: ApplicationStatus;
  // ...
}
```