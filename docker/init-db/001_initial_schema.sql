-- Personal AI Job Agent - Initial Database Schema
-- Run this on PostgreSQL with pgvector extension

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgvector";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- ============================================================
-- CORE TABLES
-- ============================================================

-- Candidates (linked to Supabase auth.users)
CREATE TABLE candidates (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL UNIQUE,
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
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Resumes
CREATE TABLE resumes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    candidate_id UUID NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    is_master BOOLEAN DEFAULT FALSE,
    content JSONB NOT NULL,
    version INTEGER DEFAULT 1,
    latex_source TEXT,
    pdf_url VARCHAR(500),
    ats_score INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Only one master resume per candidate
CREATE UNIQUE INDEX one_master_resume ON resumes(candidate_id) WHERE is_master = TRUE;

-- Resume Sections
CREATE TABLE resume_sections (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    resume_id UUID NOT NULL REFERENCES resumes(id) ON DELETE CASCADE,
    section_type VARCHAR(50) NOT NULL,
    content JSONB NOT NULL,
    display_order INTEGER DEFAULT 0,
    is_visible BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================
-- CANDIDATE DETAIL TABLES
-- ============================================================

-- Candidate Skills
CREATE TABLE candidate_skills (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    candidate_id UUID NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
    skill_name VARCHAR(255) NOT NULL,
    proficiency VARCHAR(20) CHECK (proficiency IN ('beginner', 'intermediate', 'advanced', 'expert')),
    category VARCHAR(100),
    years_experience DECIMAL(3,1),
    is_verified BOOLEAN DEFAULT FALSE,
    source VARCHAR(50),
    evidence JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(candidate_id, skill_name)
);

-- Candidate Experience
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
    achievements JSONB,
    technologies TEXT[],
    employment_type VARCHAR(50),
    company_url VARCHAR(500),
    display_order INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Candidate Education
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

-- Candidate Certifications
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

-- Candidate Projects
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
    highlights JSONB,
    display_order INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================
-- JOB TABLES
-- ============================================================

-- Jobs
CREATE TABLE jobs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    source VARCHAR(50) NOT NULL,
    source_url VARCHAR(1000) NOT NULL,
    source_job_id VARCHAR(255),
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
    remote_policy VARCHAR(50),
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
CREATE INDEX idx_jobs_company ON jobs(company);
CREATE INDEX idx_jobs_location ON jobs(location);
CREATE INDEX idx_jobs_posted_date ON jobs(posted_date DESC);

-- Job Analysis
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
    required_skills JSONB,
    preferred_skills JSONB,
    nice_to_have_skills JSONB,
    responsibilities JSONB,
    benefits JSONB,
    culture_signals JSONB,
    keywords TEXT[],
    embedding VECTOR(768),
    analyzed_at TIMESTAMPTZ DEFAULT NOW(),
    model_version VARCHAR(100),
    confidence_score DECIMAL(3,2),
    raw_response JSONB,
    UNIQUE(job_id)
);

-- Vector index for semantic search (IVFFlat)
CREATE INDEX idx_job_analysis_embedding ON job_analysis USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);

-- Job Matches
CREATE TABLE job_matches (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    job_id UUID NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
    candidate_id UUID NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
    match_score DECIMAL(4,2) NOT NULL,
    match_details JSONB NOT NULL,
    skill_gaps JSONB,
    strengths JSONB,
    status VARCHAR(20) DEFAULT 'new' CHECK (status IN ('new', 'reviewed', 'shortlisted', 'applied', 'rejected', 'archived')),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    reviewed_at TIMESTAMPTZ,
    UNIQUE(job_id, candidate_id)
);

CREATE INDEX idx_job_matches_candidate ON job_matches(candidate_id, status);
CREATE INDEX idx_job_matches_score ON job_matches(candidate_id, match_score DESC);

-- ============================================================
-- APPLICATION WORKFLOW TABLES
-- ============================================================

-- Shortlist
CREATE TABLE shortlist (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    candidate_id UUID NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
    job_id UUID NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
    match_score DECIMAL(4,2),
    priority INTEGER DEFAULT 0,
    notes TEXT,
    added_at TIMESTAMPTZ DEFAULT NOW(),
    reviewed_at TIMESTAMPTZ,
    removed_at TIMESTAMPTZ,
    removal_reason VARCHAR(255),
    UNIQUE(candidate_id, job_id)
);

-- Applications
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
    source VARCHAR(50),
    external_id VARCHAR(255),
    external_status VARCHAR(100),
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_applications_candidate ON applications(candidate_id, status);
CREATE INDEX idx_applications_job ON applications(job_id);

-- Application Timeline
CREATE TABLE application_timeline (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    application_id UUID NOT NULL REFERENCES applications(id) ON DELETE CASCADE,
    status VARCHAR(30) NOT NULL,
    notes TEXT,
    changed_by VARCHAR(50),
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_app_timeline_application ON application_timeline(application_id, created_at);

-- ============================================================
-- SYSTEM TABLES
-- ============================================================

-- Job Sources
CREATE TABLE job_sources (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL UNIQUE,
    display_name VARCHAR(100) NOT NULL,
    base_url VARCHAR(500),
    api_config JSONB,
    rate_limit_rpm INTEGER DEFAULT 60,
    rate_limit_rpd INTEGER DEFAULT 1000,
    is_active BOOLEAN DEFAULT TRUE,
    last_scraped_at TIMESTAMPTZ,
    last_scrape_status VARCHAR(50),
    last_scrape_error TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Notifications
CREATE TABLE notifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    type VARCHAR(50) NOT NULL,
    title VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    data JSONB,
    is_read BOOLEAN DEFAULT FALSE,
    priority INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    read_at TIMESTAMPTZ
);

CREATE INDEX idx_notifications_user ON notifications(user_id, is_read, created_at DESC);

-- Audit Logs
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID,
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

-- ============================================================
-- TRIGGERS FOR UPDATED_AT
-- ============================================================

CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_candidates_updated_at BEFORE UPDATE ON candidates
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_resumes_updated_at BEFORE UPDATE ON resumes
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_resume_sections_updated_at BEFORE UPDATE ON resume_sections
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_candidate_skills_updated_at BEFORE UPDATE ON candidate_skills
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_candidate_experience_updated_at BEFORE UPDATE ON candidate_experience
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_candidate_education_updated_at BEFORE UPDATE ON candidate_education
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_candidate_certifications_updated_at BEFORE UPDATE ON candidate_certifications
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_candidate_projects_updated_at BEFORE UPDATE ON candidate_projects
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_jobs_updated_at BEFORE UPDATE ON jobs
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_job_sources_updated_at BEFORE UPDATE ON job_sources
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_applications_updated_at BEFORE UPDATE ON applications
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================
-- SEED DATA
-- ============================================================

-- Default Job Sources
INSERT INTO job_sources (name, display_name, base_url, rate_limit_rpm, rate_limit_rpd) VALUES
('linkedin', 'LinkedIn', 'https://www.linkedin.com', 30, 500),
('indeed', 'Indeed', 'https://www.indeed.com', 60, 1000),
('company_api', 'Company Career Pages', NULL, 120, 5000)
ON CONFLICT (name) DO NOTHING;

-- ============================================================
-- ROW LEVEL SECURITY (RLS) POLICIES
-- Note: These assume Supabase Auth with auth.uid()
-- For local development without Supabase Auth, policies are permissive
-- ============================================================

-- Enable RLS on all tables
ALTER TABLE candidates ENABLE ROW LEVEL SECURITY;
ALTER TABLE resumes ENABLE ROW LEVEL SECURITY;
ALTER TABLE resume_sections ENABLE ROW LEVEL SECURITY;
ALTER TABLE candidate_skills ENABLE ROW LEVEL SECURITY;
ALTER TABLE candidate_experience ENABLE ROW LEVEL SECURITY;
ALTER TABLE candidate_education ENABLE ROW LEVEL SECURITY;
ALTER TABLE candidate_certifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE candidate_projects ENABLE ROW LEVEL SECURITY;
ALTER TABLE jobs ENABLE ROW LEVEL SECURITY;
ALTER TABLE job_analysis ENABLE ROW LEVEL SECURITY;
ALTER TABLE job_matches ENABLE ROW LEVEL SECURITY;
ALTER TABLE shortlist ENABLE ROW LEVEL SECURITY;
ALTER TABLE applications ENABLE ROW LEVEL SECURITY;
ALTER TABLE application_timeline ENABLE ROW LEVEL SECURITY;
ALTER TABLE job_sources ENABLE ROW LEVEL SECURITY;
ALTER TABLE notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY;

-- Candidates: Users can only access their own profile
CREATE POLICY "Users can manage own profile" ON candidates
    FOR ALL USING (auth.uid() = user_id);

-- Resumes: Users can manage their own resumes
CREATE POLICY "Users can manage own resumes" ON resumes
    FOR ALL USING (
        EXISTS (SELECT 1 FROM candidates WHERE id = resumes.candidate_id AND user_id = auth.uid())
    );

-- Resume Sections: Via resume -> candidate
CREATE POLICY "Users can manage own resume sections" ON resume_sections
    FOR ALL USING (
        EXISTS (
            SELECT 1 FROM resumes r
            JOIN candidates c ON c.id = r.candidate_id
            WHERE r.id = resume_sections.resume_id AND c.user_id = auth.uid()
        )
    );

-- Candidate Skills
CREATE POLICY "Users can manage own skills" ON candidate_skills
    FOR ALL USING (
        EXISTS (SELECT 1 FROM candidates WHERE id = candidate_skills.candidate_id AND user_id = auth.uid())
    );

-- Candidate Experience
CREATE POLICY "Users can manage own experience" ON candidate_experience
    FOR ALL USING (
        EXISTS (SELECT 1 FROM candidates WHERE id = candidate_experience.candidate_id AND user_id = auth.uid())
    );

-- Candidate Education
CREATE POLICY "Users can manage own education" ON candidate_education
    FOR ALL USING (
        EXISTS (SELECT 1 FROM candidates WHERE id = candidate_education.candidate_id AND user_id = auth.uid())
    );

-- Candidate Certifications
CREATE POLICY "Users can manage own certifications" ON candidate_certifications
    FOR ALL USING (
        EXISTS (SELECT 1 FROM candidates WHERE id = candidate_certifications.candidate_id AND user_id = auth.uid())
    );

-- Candidate Projects
CREATE POLICY "Users can manage own projects" ON candidate_projects
    FOR ALL USING (
        EXISTS (SELECT 1 FROM candidates WHERE id = candidate_projects.candidate_id AND user_id = auth.uid())
    );

-- Jobs: Readable by all authenticated users (global job board)
CREATE POLICY "Authenticated users can view active jobs" ON jobs
    FOR SELECT USING (auth.role() = 'authenticated' AND is_active = TRUE);

-- Job Analysis: Via jobs
CREATE POLICY "Authenticated users can view job analysis" ON job_analysis
    FOR SELECT USING (
        auth.role() = 'authenticated' AND
        EXISTS (SELECT 1 FROM jobs WHERE id = job_analysis.job_id AND is_active = TRUE)
    );

-- Job Matches: Users can manage their own matches
CREATE POLICY "Users can manage own job matches" ON job_matches
    FOR ALL USING (
        EXISTS (SELECT 1 FROM candidates WHERE id = job_matches.candidate_id AND user_id = auth.uid())
    );

-- Shortlist: Users can manage their own shortlist
CREATE POLICY "Users can manage own shortlist" ON shortlist
    FOR ALL USING (
        EXISTS (SELECT 1 FROM candidates WHERE id = shortlist.candidate_id AND user_id = auth.uid())
    );

-- Applications: Users can manage their own applications
CREATE POLICY "Users can manage own applications" ON applications
    FOR ALL USING (
        EXISTS (SELECT 1 FROM candidates WHERE id = applications.candidate_id AND user_id = auth.uid())
    );

-- Application Timeline: Users can view their own timeline
CREATE POLICY "Users can view own application timeline" ON application_timeline
    FOR SELECT USING (
        EXISTS (
            SELECT 1 FROM applications a
            JOIN candidates c ON c.id = a.candidate_id
            WHERE a.id = application_timeline.application_id AND c.user_id = auth.uid()
        )
    );

-- System can insert timeline events (service role)
CREATE POLICY "System can insert timeline events" ON application_timeline
    FOR INSERT WITH CHECK (true);

-- Job Sources: Readable by authenticated users
CREATE POLICY "Authenticated users can view active sources" ON job_sources
    FOR SELECT USING (auth.role() = 'authenticated' AND is_active = TRUE);

-- Notifications: Users can manage their own
CREATE POLICY "Users can manage own notifications" ON notifications
    FOR ALL USING (auth.uid() = user_id);

-- Audit Logs: Users can view their own
CREATE POLICY "Users can view own audit logs" ON audit_logs
    FOR SELECT USING (auth.uid() = user_id);