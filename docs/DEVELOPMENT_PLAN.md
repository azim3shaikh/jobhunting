# Personal AI Job Agent - Development Plan

## 1. Phase Overview

| Phase | Duration | Focus | Deliverable |
|-------|----------|-------|-------------|
| 0 | 1 day | Setup & Foundation | Repo, CI/CD, Dev environment |
| 1 | 2 days | Backend Core | Auth, Database, API structure |
| 2 | 2 days | Frontend Core | Dashboard, Auth UI, Layout |
| 3 | 3 days | Candidate Profile | Profile CRUD, Resume management |
| 4 | 3 days | Job Discovery | 2-3 sources, Playwright workers |
| 5 | 3 days | AI Analysis & Matching | Ollama integration, Scoring |
| 6 | 2 days | Shortlist & Applications | Workflow, Tracking |
| 7 | 2 days | Dashboard & Analytics | Charts, Notifications |
| 8 | 1 day | Testing & Polish | E2E tests, Documentation |
| **Total** | **~19 days** | **MVP Complete** | **Functional Application** |

## 2. Phase 0: Setup & Foundation (Day 1)

### 2.1 Repository Structure
```
personal-ai-job-agent/
├── frontend/              # Next.js app
├── backend/               # FastAPI app
├── docs/                  # Architecture, Database, Plan
├── docker-compose.yml     # Local development
├── .env.example           # Environment template
├── README.md
└── CLAUDE.md              # This file
```

### 2.2 Tasks
- [ ] Initialize git repository
- [ ] Create frontend (Next.js 14 + TypeScript + Tailwind)
- [ ] Create backend (FastAPI + SQLAlchemy + Pydantic)
- [ ] Set up Docker Compose for local dev (PostgreSQL, Ollama)
- [ ] Configure Supabase project (local or cloud)
- [ ] Set up ESLint, Prettier, Black, Ruff
- [ ] Configure GitHub Actions CI
- [ ] Create `.env.example` files

### 2.3 Environment Variables

**Backend (`.env.example`):**
```bash
# App
APP_ENV=development
APP_HOST=0.0.0.0
APP_PORT=8000
SECRET_KEY=your-secret-key-min-32-chars

# Database (Supabase)
DATABASE_URL=postgresql://user:pass@localhost:5432/job_agent
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_KEY=your-service-key

# Ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b
OLLAMA_EMBED_MODEL=nomic-embed-text

# Job Sources
LINKEDIN_EMAIL=
LINKEDIN_PASSWORD=
INDEED_API_KEY=

# Frontend URL (for CORS)
FRONTEND_URL=http://localhost:3000
```

**Frontend (`.env.example`):**
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key
```

## 3. Phase 1: Backend Core (Days 2-3)

### 3.1 Database Setup
- [ ] Run Supabase migrations (from DATABASE.md)
- [ ] Create SQLAlchemy models
- [ ] Set up Alembic for migrations
- [ ] Configure async database session
- [ ] Implement RLS policy verification

### 3.2 Authentication
- [ ] Supabase Auth integration
- [ ] JWT verification middleware
- [ ] User registration/login endpoints
- [ ] Password reset flow
- [ ] OAuth providers (GitHub, Google, LinkedIn)

### 3.3 API Structure
- [ ] FastAPI app with lifespan events
- [ ] API versioning (/api/v1)
- [ ] Exception handlers
- [ ] Request/response logging
- [ ] Rate limiting
- [ ] CORS configuration

### 3.4 Core Endpoints
```
GET    /api/v1/health
POST   /api/v1/auth/register
POST   /api/v1/auth/login
POST   /api/v1/auth/refresh
POST   /api/v1/auth/logout
GET    /api/v1/users/me
PATCH  /api/v1/users/me
```

## 4. Phase 2: Frontend Core (Days 4-5)

### 4.1 Project Setup
- [ ] Next.js 14 App Router with TypeScript
- [ ] Tailwind CSS configuration
- [ ] shadcn/ui component library
- [ ] React Query (TanStack Query) for data fetching
- [ ] Zustand for client state
- [ ] React Hook Form + Zod validation

### 4.2 Authentication UI
- [ ] Login/Register pages
- [ ] Protected route wrapper
- [ ] Auth context/provider
- [ ] Token management (access/refresh)
- [ ] Redirect logic

### 4.3 Layout & Navigation
- [ ] Main layout with sidebar
- [ ] Responsive header
-   - User menu
   - Notifications bell
   - Theme toggle
- [ ] Navigation links (Dashboard, Profile, Jobs, Shortlist, Applications, Settings)
- [ ] Mobile drawer navigation

### 4.4 Dashboard Skeleton
- [ ] Stats cards (Jobs found, Matches, Applications, Interviews)
- [ ] Recent activity feed
- [ ] Quick actions
- [ ] Loading/error states

## 5. Phase 3: Candidate Profile (Days 6-8)

### 5.1 Backend - Profile API
```
GET    /api/v1/profile
PATCH  /api/v1/profile
GET    /api/v1/profile/skills
POST   /api/v1/profile/skills
PATCH  /api/v1/profile/skills/{id}
DELETE /api/v1/profile/skills/{id}
GET    /api/v1/profile/experience
POST   /api/v1/profile/experience
PATCH  /api/v1/profile/experience/{id}
DELETE /api/v1/profile/experience/{id}
GET    /api/v1/profile/education
POST   /api/v1/profile/education
... (similar for certifications, projects)
```

### 5.2 Backend - Resume API
```
GET    /api/v1/resumes
POST   /api/v1/resumes
GET    /api/v1/resumes/{id}
PATCH  /api/v1/resumes/{id}
DELETE /api/v1/resumes/{id}
POST   /api/v1/resumes/{id}/set-master
GET    /api/v1/resumes/{id}/sections
POST   /api/v1/resumes/{id}/sections
PATCH  /api/v1/resumes/{id}/sections/{section_id}
```

### 5.3 Frontend - Profile Pages
- [ ] Profile overview (read-only summary)
- [ ] Profile edit form (personal info, preferences)
- [ ] Skills management (add/edit/delete with proficiency)
- [ ] Experience timeline editor
- [ ] Education editor
- [ ] Certifications editor
- [ ] Projects editor
- [ ] Import from LinkedIn/Resume (future)

### 5.4 Frontend - Resume Management
- [ ] Resume list with master indicator
- [ ] Resume builder (section-based)
- [ ] JSON editor for advanced users
- [ ] Preview mode
- [ ] Export to PDF (future)

## 6. Phase 4: Job Discovery (Days 9-11)

### 6.1 Backend - Job Sources
- [ ] Abstract base class for job sources
- [ ] LinkedIn scraper (Playwright)
- [ ] Indeed scraper (Playwright)
- [ ] Company API integrations (Greenhouse, Lever, Ashby)
- [ ] Rate limiting per source
- [ ] Deduplication logic

### 6.2 Backend - Job Discovery API
```
POST   /api/v1/jobs/discover          # Trigger discovery
GET    /api/v1/jobs                   # List jobs (paginated, filtered)
GET    /api/v1/jobs/{id}              # Get job details
GET    /api/v1/jobs/sources           # List configured sources
POST   /api/v1/jobs/sources           # Add source (admin)
PATCH  /api/v1/jobs/sources/{id}      # Update source
```

### 6.3 Backend - Scheduled Discovery
- [ ] APScheduler configuration
- [ ] Daily discovery job
- [ ] Configurable search criteria per user
- [ ] Error handling & retries
- [ ] Logging & monitoring

### 6.4 Frontend - Job Discovery
- [ ] Job search page with filters
- [ ] Job cards with key info
- [ ] Job detail modal/page
- [ ] Manual discovery trigger
- [ ] Source status indicators

## 7. Phase 5: AI Analysis & Matching (Days 12-14)

### 7.1 Ollama Integration
- [ ] Ollama client with retry/timeout
- [ ] Structured output parsing (JSON mode)
- [ ] Prompt templates for each task
- [ ] Model health checks

### 7.2 Job Analysis Agent
- [ ] Prompt: Extract structured data from job description
- [ ] Output schema: required_skills, preferred_skills, responsibilities, benefits, culture_signals, salary_range, etc.
- [ ] Embedding generation for semantic search
- [ ] Confidence scoring

### 7.3 Job Matching Agent
- [ ] Prompt: Compare candidate profile vs job analysis
- [ ] Output schema: match_score (0-100), skill_match, experience_match, location_match, salary_match, culture_match, explanation, skill_gaps, strengths
- [ ] Weighted scoring algorithm
- [ ] Explainable output

### 7.4 Resume Generation Agent
- [ ] Prompt: Tailor master resume to job
- [ ] Constraints: Only use verified facts
- [ ] Output: Structured resume sections
- [ ] ATS optimization hints

### 7.5 API Endpoints
```
POST   /api/v1/jobs/{id}/analyze
GET    /api/v1/jobs/{id}/analysis
POST   /api/v1/jobs/{id}/match
GET    /api/v1/matches               # List matches for user
GET    /api/v1/matches/{id}
POST   /api/v1/resumes/generate      # Generate tailored resume
```

### 7.6 Frontend - AI Features
- [ ] Job analysis display (skills, requirements, culture)
- [ ] Match score breakdown with visual indicators
- [ ] Skill gap analysis
- [ ] Resume generation preview
- [ ] Regenerate options

## 8. Phase 6: Shortlist & Applications (Days 15-16)

### 8.1 Backend - Shortlist API
```
GET    /api/v1/shortlist
POST   /api/v1/shortlist
PATCH  /api/v1/shortlist/{id}
DELETE /api/v1/shortlist/{id}
```

### 8.2 Backend - Applications API
```
GET    /api/v1/applications
POST   /api/v1/applications
GET    /api/v1/applications/{id}
PATCH  /api/v1/applications/{id}
POST   /api/v1/applications/{id}/submit
GET    /api/v1/applications/{id}/timeline
```

### 8.3 Backend - Application Automation
- [ ] Playwright-based form filler
- [ ] LinkedIn Easy Apply handler
- [ ] Company portal handlers
- [ ] CAPTCHA/MFA handling (manual intervention)
- [ ] Submission logging

### 8.4 Frontend - Shortlist
- [ ] Shortlist view (kanban or list)
- [ ] Drag-drop priority ordering
- [ ] Quick actions (view, remove, apply)
- [ ] Match score display

### 8.5 Frontend - Applications
- [ ] Application tracker (status board)
- [ ] Application detail with timeline
- [ ] Approval workflow UI
- [ ] Document management (resume, cover letter)
- [ ] Status update forms

## 9. Phase 7: Dashboard & Analytics (Days 17-18)

### 9.1 Backend - Analytics API
```
GET    /api/v1/analytics/overview
GET    /api/v1/analytics/jobs-discovered
GET    /api/v1/analytics/match-distribution
GET    /api/v1/analytics/application-funnel
GET    /api/v1/analytics/skills-demand
GET    /api/v1/analytics/source-effectiveness
```

### 9.2 Frontend - Dashboard
- [ ] Overview stats cards
- [ ] Jobs discovered over time (line chart)
- [ ] Match score distribution (histogram)
- [ ] Application funnel (bar chart)
- [ ] Top skills in demand (horizontal bar)
- [ ] Source effectiveness (pie chart)
- [ ] Recent activity feed
- [ ] Upcoming deadlines

### 9.3 Notifications
- [ ] Real-time notifications (Supabase Realtime)
- [ ] Notification center
- [ ] Email notifications (future)
- [ ] In-app preferences

## 10. Phase 8: Testing & Polish (Day 19)

### 10.1 Testing
- [ ] Unit tests (backend: pytest, frontend: Vitest)
- [ ] Integration tests (API endpoints)
- [ ] E2E tests (Playwright: critical user flows)
- [ ] AI output validation tests

### 10.2 Documentation
- [ ] API documentation (OpenAPI/Swagger)
- [ ] User guide
- [ ] Deployment guide
- [ ] Development guide

### 10.3 Polish
- [ ] Error boundaries
- [ ] Loading states
- [ ] Empty states
- [ ] Accessibility audit
- [ ] Performance optimization

## 11. MVP Feature Checklist

| Feature | Phase | Status |
|---------|-------|--------|
| Frontend Dashboard | 2, 7 | ☐ |
| Candidate Profile | 3 | ☐ |
| Master Resume Management | 3 | ☐ |
| Job Discovery (2-3 sources) | 4 | ☐ |
| Job Analysis (Ollama) | 5 | ☐ |
| Explainable Job Matching | 5 | ☐ |
| Job Shortlist | 6 | ☐ |
| Application Approval Workflow | 6 | ☐ |
| Basic Application Tracking | 6 | ☐ |
| Local Development Setup | 0 | ☐ |
| Deployment Instructions | 8 | ☐ |

## 12. Technical Risks & Mitigations

| Risk | Impact | Likelihood | Mitigation |
|------|--------|------------|------------|
| Ollama model quality insufficient | High | Medium | Test early; have fallback prompts; consider larger model |
| Job site scraping blocked | High | High | Use official APIs where possible; respect rate limits; rotate IPs |
| Supabase RLS complexity | Medium | Medium | Test policies thoroughly; use service role for backend |
| Playwright flakiness | Medium | High | Robust selectors; retry logic; screenshot on failure |
| Vector search performance | Medium | Low | Proper indexing; pre-filter metadata; monitor query plans |
| Authentication edge cases | Medium | Medium | Comprehensive auth tests; clear error messages |

## 13. Dependencies & Prerequisites

### 13.1 External Services Required
- **Supabase Account**: Database + Auth (free tier sufficient for MVP)
- **Ollama**: Local or Oracle Cloud GPU instance
- **GitHub**: Repository + Actions

### 13.2 Optional for MVP
- LinkedIn Developer API (for official job search)
- Indeed Publisher API
- Email service (SendGrid, Resend) for notifications

### 13.3 Local Development Requirements
- Docker & Docker Compose
- Node.js 20+
- Python 3.11+
- pnpm (recommended) or npm

## 14. Success Criteria for MVP

1. **User can**: Register, login, and manage profile
2. **User can**: Create/maintain master resume with sections
3. **System can**: Discover jobs from 2+ sources on schedule
4. **System can**: Analyze job descriptions with AI (structured output)
5. **System can**: Match jobs to candidate with explainable scores
6. **User can**: View matches, add to shortlist, prioritize
7. **User can**: Approve applications, generate tailored resumes
8. **User can**: Track application status through pipeline
9. **User can**: View dashboard with key metrics
10. **All features work**: In local development environment

## 15. Post-MVP Roadmap (Not in Scope)

- Multi-user support (teams, recruiters)
- Advanced resume optimization (ATS scoring)
- Interview preparation agent
- Salary negotiation assistant
- Network mapping (LinkedIn connections at target companies)
- Mobile app (React Native)
- Browser extension for one-click apply
- Integration with ATS (Greenhouse, Lever, Workday)
- Advanced analytics (market trends, skill gaps)
- Automated follow-up emails