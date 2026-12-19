# Personal AI Job Agent - Architecture Document

## 1. System Overview

The Personal AI Job Agent is a full-stack application that automates job discovery, analysis, matching, and application workflows for a single candidate. The system uses a modular agent architecture with AI-powered job analysis and matching.

## 2. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                            CLIENT LAYER (Frontend)                          │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐             │
│  │  Dashboard      │  │  Profile Mgmt   │  │  Job Mgmt       │             │
│  │  - Analytics    │  │  - Candidate    │  │  - Discovery    │             │
│  │  - Shortlist    │  │  - Master Resume│  │  - Analysis     │             │
│  │  - Tracking     │  │  - Skills       │  │  - Matching     │             │
│  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘             │
│           │                    │                    │                       │
│           └────────────────────┼────────────────────┘                       │
│                                │                                           │
│                    ┌───────────▼───────────┐                               │
│                    │   Next.js App Router   │                               │
│                    │   + React Server Comp  │                               │
│                    │   + Tailwind CSS       │                               │
│                    └───────────┬───────────┘                               │
└────────────────────────────────┼────────────────────────────────────────────┘
                                 │ HTTPS/REST + WebSocket
                                 ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           API GATEWAY LAYER                                 │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                    FastAPI Application                              │   │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐  │   │
│  │  │ Auth     │ │ Profile  │ │ Jobs     │ │ Matching │ │ Tracking │  │   │
│  │  │ Router   │ │ Router   │ │ Router   │ │ Router   │ │ Router   │  │   │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘  │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└────────────────────────────────┼────────────────────────────────────────────┘
                                 │
         ┌───────────────────────┼───────────────────────┐
         ▼                       ▼                       ▼
┌─────────────────┐   ┌─────────────────┐   ┌─────────────────┐
│  Supabase       │   │  Ollama LLM     │   │  Job Sources    │
│  PostgreSQL     │   │  (Llama 3.2 3B) │   │  (API/Scraping) │
│  + pgvector     │   │                 │   │  - LinkedIn     │
│  + Auth         │   │  Structured JSON│   │  - Indeed       │
│                 │   │  Output         │   │  - Company API  │
└─────────────────┘   └─────────────────┘   └─────────────────┘
```

## 3. Component Architecture

### 3.1 Frontend (Next.js 14+ App Router)

**Structure:**
```
frontend/
├── app/
│   ├── (auth)/           # Auth group (login, register)
│   ├── (dashboard)/      # Protected dashboard routes
│   │   ├── dashboard/    # Main dashboard
│   │   ├── profile/      # Candidate profile
│   │   ├── resume/       # Master resume
│   │   ├── jobs/         # Job discovery & analysis
│   │   ├── shortlist/    # Job shortlist
│   │   ├── applications/ # Application tracking
│   │   └── settings/     # User settings
│   ├── api/              # API routes (if needed)
│   ├── layout.tsx
│   └── page.tsx          # Landing page
├── components/
│   ├── ui/               # Reusable UI components
│   ├── forms/            # Form components
│   ├── charts/           # Analytics charts
│   └── layout/           # Layout components
├── lib/
│   ├── api.ts            # API client
│   ├── auth.ts           # Auth utilities
│   ├── hooks/            # Custom React hooks
│   └── utils.ts          # Utilities
├── types/                # TypeScript types
└── styles/               # Global styles
```

### 3.2 Backend (FastAPI)

**Structure:**
```
backend/
├── app/
│   ├── api/
│   │   ├── v1/
│   │   │   ├── auth.py
│   │   │   ├── profile.py
│   │   │   ├── resume.py
│   │   │   ├── jobs.py
│   │   │   ├── matching.py
│   │   │   ├── shortlist.py
│   │   │   ├── applications.py
│   │   │   └── analytics.py
│   │   └── deps.py       # Dependencies
│   ├── core/
│   │   ├── config.py     # Settings
│   │   ├── security.py   # Auth, JWT
│   │   ├── database.py   # DB connection
│   │   └── logging.py    # Logging config
│   ├── models/           # SQLAlchemy models
│   ├── schemas/          # Pydantic schemas
│   ├── services/
│   │   ├── ai/           # AI services
│   │   │   ├── ollama_client.py
│   │   │   ├── job_analysis.py
│   │   │   ├── job_matching.py
│   │   │   └── resume_generation.py
│   │   ├── job_discovery/
│   │   │   ├── base.py
│   │   │   ├── linkedin.py
│   │   │   ├── indeed.py
│   │   │   └── company_api.py
│   │   ├── automation/
│   │   │   ├── playwright_worker.py
│   │   │   └── application_submitter.py
│   │   └── notifications/
│   ├── agents/           # LangGraph agents
│   │   ├── orchestrator.py
│   │   ├── job_discovery_agent.py
│   │   ├── job_analysis_agent.py
│   │   ├── job_matching_agent.py
│   │   ├── resume_generation_agent.py
│   │   └── application_automation_agent.py
│   ├── tasks/            # Background tasks (Celery/APScheduler)
│   └── main.py           # FastAPI app entry
├── tests/
└── requirements.txt
```

### 3.3 AI Agent Architecture

Each agent follows a consistent interface:

```python
# Base Agent Interface
class BaseAgent:
    async def execute(self, input: AgentInput) -> AgentOutput:
        """Execute agent with structured input/output"""
        pass
    
    def validate_input(self, input: AgentInput) -> bool:
        """Validate input schema"""
        pass
    
    def handle_error(self, error: Exception) -> AgentError:
        """Standardized error handling"""
        pass
```

**Agent Responsibilities:**

| Agent | Input | Output | Key Responsibility |
|-------|-------|--------|-------------------|
| Orchestrator | User request / schedule | Workflow coordination | Coordinates multi-agent workflows |
| Job Discovery | Search criteria | Raw job postings | Fetches jobs from 2-3 sources |
| Job Analysis | Raw job posting | Structured job analysis | Extracts requirements, skills, metadata |
| Job Matching | Candidate profile + Job analysis | Match score + explanation | Semantic matching with reasoning |
| Resume Generation | Candidate profile + Job analysis | Tailored resume | Generates optimized resume from verified facts |
| Application Automation | Approved application | Submission result | Submits via permitted channels |
| Application Tracking | Application ID | Status updates | Monitors application status |

## 4. Data Flow

### 4.1 Job Discovery Flow
```
Scheduled Trigger / User Request
         │
         ▼
┌────────────────────────┐
│ Job Discovery Agent    │
│ - Query sources        │
│ - Normalize data       │
│ - Deduplicate          │
└───────────┬────────────┘
            │ Raw Jobs
            ▼
┌────────────────────────┐
│ Job Analysis Agent     │
│ - LLM analysis         │
│ - Extract: skills,     │
│   requirements,        │
│   salary range,        │
│   culture signals      │
└───────────┬────────────┘
            │ Structured Jobs
            ▼
┌────────────────────────┐
│ Job Matching Agent     │
│ - Candidate profile    │
│ - Semantic similarity  │
│ - Explainable scoring  │
└───────────┬────────────┘
            │ Matched Jobs
            ▼
┌────────────────────────┐
│ Store in Database      │
│ Notify User            │
└────────────────────────┘
```

### 4.2 Application Flow
```
User reviews shortlist
         │
         ▼
┌────────────────────────┐
│ Approve Application    │
│ - Select resume version│
│ - Confirm details      │
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│ Resume Generation      │
│ - Tailor to job        │
│ - Use verified facts   │
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│ Application Automation │
│ - Fill form / API      │
│ - Handle MFA/CAPTCHA   │
│ - Record submission    │
└───────────┬────────────┘
            │
            ▼
┌────────────────────────┐
│ Application Tracking   │
│ - Monitor status       │
│ - Update timeline      │
└────────────────────────┘
```

## 5. Security Architecture

### 5.1 Authentication
- **Supabase Auth**: Email/password, OAuth providers
- **JWT Tokens**: Access tokens (15min), Refresh tokens (7 days)
- **Row Level Security (RLS)**: All data scoped to user_id

### 5.2 Authorization
- **API Level**: FastAPI dependencies verify JWT
- **Database Level**: RLS policies enforce ownership
- **Agent Level**: Agents only access user-scoped data

### 5.3 Data Protection
- **Secrets**: Environment variables only, never in code
- **PII**: Encrypted at rest (Supabase), TLS in transit
- **API Keys**: Stored in Supabase Vault or env vars

## 6. Deployment Architecture

### 6.1 Local Development
```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Frontend   │     │  Backend    │     │  Database   │
│  (Vercel    │────▶│  (FastAPI   │────▶│  (Supabase  │
│   Dev CLI)  │     │   Local)    │     │   Local)    │
└─────────────┘     └─────────────┘     └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │   Ollama    │
                    │  (Local)    │
                    └─────────────┘
```

### 6.2 Production
```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Frontend   │     │  Backend    │     │  Database   │
│  (Vercel)   │────▶│  (Oracle    │────▶│  (Supabase  │
│             │     │   Cloud)    │     │   Cloud)    │
└─────────────┘     └─────────────┘     └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │   Ollama    │
                    │ (Oracle     │
                    │  Cloud GPU) │
                    └─────────────┘
```

## 7. Technology Decisions

| Layer | Choice | Rationale |
|-------|--------|-----------|
| Frontend Framework | Next.js 14+ App Router | Server components, streaming, SEO |
| Styling | Tailwind CSS | Utility-first, responsive, dark mode |
| State Management | React Server Components + Zustand | Minimal client state, server-first |
| Backend Framework | FastAPI | Async, type hints, OpenAPI, performance |
| ORM | SQLAlchemy 2.0 + asyncpg | Async, mature, Supabase compatible |
| Vector Search | pgvector | Native Postgres, no extra infra |
| AI Runtime | Ollama | Local/private, no API costs, structured output |
| LLM Model | Llama 3.2 3B | Good quality/size ratio, JSON mode |
| Job Discovery | Playwright + APIs | Flexible, handles dynamic sites |
| Scheduling | APScheduler | Lightweight, no Celery/Redis needed for MVP |
| Auth | Supabase Auth | Managed, RLS, social providers |
| Deployment | Vercel + Oracle Cloud | Free tier friendly, global CDN |

## 8. Scalability Considerations

- **Stateless Backend**: Horizontal scaling on Oracle Cloud
- **Database**: Supabase handles connection pooling
- **AI Inference**: Ollama can run multiple workers; queue via APScheduler
- **Job Discovery**: Rate-limited per source; parallelizable
- **Frontend**: Vercel edge functions for global performance

## 9. Monitoring & Observability

- **Logging**: Structured JSON logs (Python logging + Next.js)
- **Metrics**: Custom metrics for job discovery, matching accuracy
- **Error Tracking**: Sentry (optional for MVP)
- **Health Checks**: `/health` endpoints for all services