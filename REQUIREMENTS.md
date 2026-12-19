
# Personal AI Job Agent – Master Development Instructions

You are acting as a Senior Software Architect, Full-Stack Engineer, AI Engineer, DevOps Engineer, and QA Engineer.

Your task is to build a complete Personal AI Job Agent based on the project requirements in `REQUIREMENTS.md`.

## 1. First: Understand the Requirements

Before writing code:

1. Read the complete `REQUIREMENTS.md`.
2. Identify all functional and non-functional requirements.
3. Identify missing information, technical risks, and dependencies.
4. Prepare a development plan.
5. Define the architecture and database schema.
6. Identify which features can be completed in the MVP.
7. Do not invent requirements or assume unknown candidate information.

Create:
- `docs/ARCHITECTURE.md`
- `docs/DATABASE.md`
- `docs/DEVELOPMENT_PLAN.md`

## 2. Technology Stack

Use the following architecture unless the requirements reveal a strong reason to change it.

Frontend:
- Next.js
- TypeScript
- Tailwind CSS
- Responsive dashboard

Backend:
- Python
- FastAPI
- Pydantic
- REST APIs

AI:
- Ollama
- Llama 3.2 3B or another model suitable for available server resources
- Structured JSON outputs
- AI job analysis and matching

Database:
- Supabase PostgreSQL
- pgvector where useful
- Secure authentication

Automation:
- Playwright
- Python-based automation workers
- Scheduled job discovery

Deployment:
- Vercel for frontend
- Oracle Cloud for backend and Ollama
- Supabase for database and authentication
- GitHub for version control

Keep all infrastructure configurable through environment variables.

## 3. Main Features

Implement the following modules:

1. Candidate profile management
2. Master resume management
3. Job discovery
4. Job description analysis
5. AI job matching and scoring
6. Resume optimization using verified candidate facts
7. Job shortlist management
8. Application approval workflow
9. Application tracking
10. Dashboard and analytics
11. Notifications
12. Scheduled background processing

## 4. AI Agent Architecture

Design modular agents:

- Orchestrator Agent
- Job Discovery Agent
- Job Analysis Agent
- Job Matching Agent
- Resume Generation Agent
- Application Automation Agent
- Application Tracking Agent

Use LangGraph only where it adds real value. Avoid unnecessary agent complexity.

Every agent must have clear responsibilities, structured inputs, structured outputs, error handling, and logging.

## 5. Important Application Rules

- Never fabricate candidate experience, skills, education, or achievements.
- Never submit a job application without explicit user approval.
- Never guess salary expectations, visa status, notice period, or legal declarations.
- Respect website terms, rate limits, CAPTCHA, and MFA.
- Use official APIs, permitted feeds, or authorized browser automation.
- Never bypass access restrictions.
- Store application history and execution results.

## 6. Engineering Standards

- Follow clean architecture and modular design.
- Use TypeScript strict mode.
- Use Python type hints.
- Validate all API inputs.
- Implement proper authentication and authorization.
- Keep secrets outside source code.
- Add useful logs and exception handling.
- Write unit tests for important business logic.
- Write integration tests for critical workflows.
- Provide `.env.example` files.
- Add Docker configuration where appropriate.
- Avoid unnecessary dependencies.
- Do not use mock implementations in production paths without clearly documenting them.

## 7. Development Workflow

Work in small, verifiable phases.

For each phase:

1. Explain what you are going to implement.
2. Implement the feature.
3. Run relevant tests.
4. Fix errors.
5. Update documentation.
6. Report completed work and remaining tasks.

Do not mark a feature complete unless it has been implemented and tested.

If a third-party API, credential, server, or external configuration is unavailable, implement a clearly labelled integration interface and document what is required.

## 8. First-Day MVP Priority

Prioritize a working MVP:

1. Frontend dashboard
2. Candidate profile
3. Job discovery from 2–3 permitted sources
4. Job analysis using Ollama
5. Explainable job matching score
6. Job shortlist
7. Application approval workflow
8. Basic application tracking
9. Local development and deployment instructions

Do not attempt to implement every advanced feature before the MVP works.

## 9. Execution Instructions

Start by reading `REQUIREMENTS.md`.

First produce the architecture, database design, and development plan.

Then implement the MVP in priority order.

Do not stop after generating documentation. Continue with implementation after the planning stage, unless a critical missing requirement or external dependency blocks progress.

At the end of each phase, report:
- Completed features
- Files created or modified
- Tests executed and results
- Known issues
- Next implementation steps

The objective is a functional, secure, maintainable Personal AI Job Agent, not just a demonstration UI.