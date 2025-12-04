# Implementation Plan: EdAI Educator Portal - Content Generation Tools

**Branch**: `001-educator-portal` | **Date**: 2025-11-16 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/001-educator-portal/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

The EdAI Educator Portal is an AI-powered educational assistant platform focused on medical education. The MVP (Phase 1) delivers worksheet generation, lesson plan creation, content library management, and customization features for medical educators. The platform uses AI (LLM) to generate educational content based on educator-provided topics and parameters, helping educators save 30+ minutes per worksheet and 40% reduction in lesson planning time.

**Primary Requirements**:
- AI-generated worksheets with questions, case scenarios, and answer keys (< 30 seconds)
- AI-generated lesson plans with objectives, activities, timing, and assessment strategies
- Content library with search, organization, versioning, and export capabilities
- Email/password authentication with 500MB storage per educator

**Technical Approach** (from [research.md](research.md)):
- Next.js 15 + React 19 frontend, Python FastAPI backend
- OpenAI GPT-4o (primary) + Anthropic Claude 3.7 Sonnet (fallback) for LLM
- PostgreSQL 16 with JSONB for flexible content storage
- NextAuth.js v5 for authentication and session management
- Puppeteer (PDF) + docx (Word) for exports, Cloudflare R2 for file storage
- Deployment: Vercel (frontend) + AWS ECS (backend)

## Technical Context

**Language/Version**:
- Frontend: TypeScript 5.7, React 19, Next.js 15.1, Node.js 22 LTS
- Backend: Python 3.12, FastAPI 0.115

**Primary Dependencies**:
- Frontend: Next.js, React, TanStack Query, Zustand, shadcn/ui, Tailwind CSS
- Backend: FastAPI, asyncpg, SQLAlchemy, OpenAI SDK 1.60, Anthropic SDK 0.45, NextAuth.js v5
- Export: Puppeteer 23 (PDF), docx (Word)

**Storage**:
- Database: PostgreSQL 16+ (JSONB for flexible schemas, full-text search)
- File Storage: Cloudflare R2 (S3-compatible, zero egress fees)
- Cache: Redis (optional, for topic caching per FR-024)

**Testing**:
- Frontend: Vitest 2.x + React Testing Library (80% coverage target)
- Backend: pytest + pytest-asyncio (70% coverage target)
- E2E: Playwright 1.50 (auth, generation, export flows)

**Target Platform**: Web application (responsive desktop/tablet, Chrome 90+, Firefox 88+, Safari 14+, Edge 90+)

**Project Type**: Web application (frontend + backend)

**Performance Goals**:
- Content generation: < 30 sec (target < 20 sec avg per SC-002)
- Search queries: < 2 sec for 500 items (SC-012)
- Concurrent users: 50 simultaneous generations (SC-011)
- Page load: < 3 sec initial, < 1 sec navigation

**Constraints**:
- OpenAI rate limits: 10K requests/day Tier 1 (request Tier 2 for production)
- Storage: 500MB per educator, notify at 80% (FR-026, FR-027)
- Session timeout: 60 minutes inactivity (FR-014)
- Cost target: ~$600/month year 1 (100 educators)

**Scale/Scope**:
- Year 1: 100 educators, 10K content items, ~50-100GB database
- Year 2: 500 educators, 50K content items
- Year 3+: 2000 educators, 200K content items

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Status**: No project-specific constitution configured (template file exists). Applying standard web application best practices:

✅ **Modularity**: Frontend and backend will be separated with clear API contracts
✅ **Testing**: Unit, integration, and E2E tests will be implemented
✅ **Security**: Authentication, authorization, input validation, session management
✅ **Simplicity**: Start with straightforward architecture, avoid premature optimization
✅ **Documentation**: API contracts, data models, quickstart guide

**No violations detected. Proceeding to Phase 0 research.**

## Project Structure

### Documentation (this feature)

```text
specs/001-educator-portal/
├── spec.md              # Feature specification
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
│   ├── api.yaml         # OpenAPI 3.0 specification
│   └── events.md        # Event schemas (if async processing needed)
├── checklists/
│   └── requirements.md  # Requirements validation checklist
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created yet)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/              # Data schemas (Educator, Worksheet, LessonPlan, Session)
│   ├── services/            # Business logic (AIService, ContentService, AuthService, StorageService)
│   ├── api/                 # API layer
│   │   ├── routes/          # Route definitions
│   │   ├── controllers/     # Request handlers
│   │   └── middleware/      # Auth, validation, error handling, rate limiting
│   ├── utils/               # Helpers (validation, formatting, logger)
│   ├── config/              # Configuration (database, AI API keys, environment)
│   └── server.js/ts         # Express/Fastify app initialization
├── tests/
│   ├── unit/                # Service and utility tests
│   ├── integration/         # API endpoint tests
│   └── fixtures/            # Test data
├── package.json
└── [config files]           # tsconfig.json, .env.example, etc.

frontend/
├── src/
│   ├── components/          # Reusable React/Vue components
│   │   ├── auth/            # Login, Register, PasswordReset
│   │   ├── content/         # WorksheetForm, LessonPlanForm, ContentViewer
│   │   ├── library/         # LibraryView, SearchBar, FilterPanel, ContentCard
│   │   └── common/          # Buttons, Inputs, Modals, ProgressBar, Notifications
│   ├── pages/               # Route-level components
│   │   ├── LoginPage
│   │   ├── DashboardPage
│   │   ├── GeneratePage
│   │   ├── LibraryPage
│   │   └── SettingsPage
│   ├── services/            # API client, auth service
│   ├── hooks/               # Custom hooks (useAuth, useContent, useLibrary)
│   ├── context/             # State management (AuthContext, ContentContext)
│   ├── utils/               # Formatters, validators
│   ├── types/               # TypeScript interfaces (if using TS)
│   ├── App.[jsx|tsx]
│   └── main.[jsx|tsx]
├── tests/
│   ├── unit/                # Component tests
│   └── e2e/                 # End-to-end tests (Playwright/Cypress)
├── public/                  # Static assets
├── package.json
└── [config files]           # vite.config.js, tsconfig.json, etc.

shared/ (optional)           # Shared types/schemas between frontend and backend
└── types/
    ├── educator.ts
    ├── worksheet.ts
    └── lessonPlan.ts
```

**Structure Decision**:

Selected **Web application structure** (frontend + backend separation) because:
1. **Clear separation of concerns**: Frontend (UI) and backend (API, business logic, AI integration) are independent
2. **Independent deployment**: Frontend can be deployed to CDN/Vercel, backend to cloud server
3. **Technology flexibility**: Can choose optimal frontend framework (React/Vue/Svelte) and backend framework (Express/Fastify) independently
4. **Team scalability**: Different developers can work on frontend and backend in parallel
5. **Testing strategy**: Separate test suites for UI components and API contracts

The `shared/` directory (optional) allows type definitions to be shared between frontend and backend if using TypeScript, ensuring type safety across the full stack.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No violations detected. Standard web application architecture is appropriate for this feature.
