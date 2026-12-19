# Personal AI Job Agent

An AI-powered job search automation platform that helps you discover, analyze, match, and apply to jobs while maintaining full privacy and control.

## Features

- **AI-Powered Job Matching**: Uses local LLMs (Ollama) to analyze job descriptions and match against your profile with explainable scoring
- **Automated Job Discovery**: Discovers jobs from LinkedIn, Indeed, and company career pages
- **Smart Resume Generation**: Generates tailored resumes for each application using only verified facts
- **Application Automation**: One-click application submission with explicit approval workflow
- **Full Application Tracking**: Complete pipeline from discovery to offer with timeline and analytics
- **Privacy First**: Local LLM inference, secure Supabase backend, no third-party AI APIs

## Tech Stack

### Frontend
- Next.js 14 (App Router)
- TypeScript
- Tailwind CSS
- TanStack Query (React Query)
- Zustand (state management)
- Radix UI + shadcn/ui components

### Backend
- FastAPI (Python)
- SQLAlchemy 2.0 (async)
- PostgreSQL with pgvector
- Pydantic v2
- Ollama for local LLM inference

### Infrastructure
- Docker Compose for local development
- Supabase for database and authentication
- Vercel for frontend deployment
- Oracle Cloud for backend and Ollama

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 20+
- Python 3.11+

### Local Development

1. **Clone and navigate to project**
```bash
cd personal-ai-job-agent
```

2. **Start all services**
```bash
docker-compose up -d
```

This starts:
- PostgreSQL with pgvector (port 5432)
- Ollama (port 11434)
- Backend API (port 8000)
- Frontend (port 3000)

3. **Pull Ollama models**
```bash
docker-compose exec ollama ollama pull llama3.2:3b
docker-compose exec ollama ollama pull nomic-embed-text
```

4. **Run database migrations**
```bash
docker-compose exec backend alembic upgrade head
```

5. **Access the application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Manual Development Setup

#### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your settings
alembic upgrade head
uvicorn app.main:app --reload
```

#### Frontend
```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

## Project Structure

```
personal-ai-job-agent/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # API routes
│   │   ├── core/            # Config, database, security
│   │   ├── models/          # SQLAlchemy models
│   │   ├── schemas/         # Pydantic schemas
│   │   ├── services/        # Business logic
│   │   │   ├── ai/          # AI services (Ollama)
│   │   │   ├── job_discovery/ # Job scraping
│   │   │   └── automation/  # Application automation
│   │   ├── agents/          # LangGraph agents
│   │   └── main.py          # FastAPI app
│   ├── requirements.txt
│   └── Dockerfile.dev
├── frontend/
│   ├── src/
│   │   ├── app/             # Next.js App Router pages
│   │   ├── components/      # React components
│   │   ├── lib/             # Utilities, API client
│   │   ├── hooks/           # Custom hooks
│   │   └── types/           # TypeScript types
│   ├── package.json
│   └── Dockerfile.dev
├── docker/
│   └── init-db/             # Database initialization SQL
├── docker-compose.yml
└── README.md
```

## API Documentation

Once the backend is running, visit http://localhost:8000/docs for interactive API documentation (Swagger UI).

### Key Endpoints

**Authentication**
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login
- `POST /api/v1/auth/refresh` - Refresh access token

**Profile**
- `GET /api/v1/profile` - Get profile
- `PATCH /api/v1/profile` - Update profile
- `GET/POST/PATCH/DELETE /api/v1/profile/skills` - Skills management
- `GET/POST/PATCH/DELETE /api/v1/profile/experience` - Experience management
- `GET/POST/PATCH/DELETE /api/v1/profile/education` - Education management

**Resumes**
- `GET/POST /api/v1/resumes` - List/create resumes
- `GET/PATCH/DELETE /api/v1/resumes/{id}` - Resume operations
- `POST /api/v1/resumes/{id}/set-master` - Set master resume

**Jobs**
- `GET /api/v1/jobs` - Search jobs
- `GET /api/v1/jobs/{id}` - Get job details
- `GET /api/v1/jobs/{id}/analysis` - Get AI analysis
- `POST /api/v1/jobs/discover` - Trigger job discovery

**Matching**
- `GET /api/v1/matches` - List matches
- `POST /api/v1/matches/generate` - Generate matches

**Shortlist**
- `GET/POST /api/v1/shortlist` - List/add to shortlist
- `PATCH/DELETE /api/v1/shortlist/{id}` - Update/remove

**Applications**
- `GET/POST /api/v1/applications` - List/create applications
- `GET/PATCH/DELETE /api/v1/applications/{id}` - Application operations
- `POST /api/v1/applications/{id}/submit` - Submit application
- `POST /api/v1/applications/{id}/approve` - Approve for submission

**Analytics**
- `GET /api/v1/analytics/dashboard` - Full dashboard data
- `GET /api/v1/analytics/overview` - Overview stats

## Environment Variables

### Backend (.env)
```bash
APP_ENV=development
APP_HOST=0.0.0.0
APP_PORT=8000
SECRET_KEY=your-secret-key-min-32-chars
DATABASE_URL=postgresql://user:pass@localhost:5432/job_agent
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_KEY=your-service-key
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b
OLLAMA_EMBED_MODEL=nomic-embed-text
FRONTEND_URL=http://localhost:3000
```

### Frontend (.env.local)
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key
```

## Deployment

### Frontend (Vercel)
1. Connect GitHub repository to Vercel
2. Add environment variables
3. Deploy

### Backend (Oracle Cloud)
1. Provision VM with Docker
2. Set up PostgreSQL (or use Supabase)
3. Install Ollama and pull models
4. Configure environment variables
5. Run with Docker Compose or systemd

### Database (Supabase)
1. Create Supabase project
2. Run migrations from `docker/init-db/001_initial_schema.sql`
3. Configure RLS policies
4. Add connection strings to environment variables

## Development Guidelines

### Code Style
- Backend: Black, Ruff, mypy
- Frontend: ESLint, Prettier, TypeScript strict mode

### Testing
```bash
# Backend
cd backend && pytest

# Frontend
cd frontend && npm test
```

### Database Migrations
```bash
# Backend
cd backend && alembic revision --autogenerate -m "description"
alembic upgrade head
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

## License

MIT License - see LICENSE file for details.