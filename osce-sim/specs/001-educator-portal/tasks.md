# Tasks: EdAI Educator Portal - Content Generation Tools

**Feature Branch**: `001-educator-portal`
**Input**: Design documents from `/specs/001-educator-portal/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/api.yaml

**Tests**: Not explicitly requested in specification - focusing on implementation tasks with optional testing recommendations.

**Organization**: Tasks grouped by user story to enable independent implementation and testing. Architecture designed for extensible module system - currently implements 2 modules (worksheet, lesson plan) with infrastructure for future modules.

**Worksheet Module Specifics**:
- Accepts detailed topic information OR just a topic name
- If only topic name provided, uses web research to gather information
- Generates structured output: topic overview + 5 fill-in-blank (with word bank) + 5 multiple choice (4 choices each) + 3 open-ended + complete answer key
- Validation ensures all required sections are present

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: User story this task belongs to (US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

Per plan.md structure (Web application):
- **Backend**: `backend/src/`, `backend/tests/`
- **Frontend**: `frontend/src/`, `frontend/tests/`
- **Shared**: `shared/types/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 Create project structure: `backend/`, `frontend/`, `shared/` directories with subdirectories per plan.md
- [ ] T002 Initialize backend Python project with `requirements.txt` (FastAPI 0.115, asyncpg, OpenAI SDK 1.60, Anthropic SDK 0.45, bcryptjs, Pydantic, SQLAlchemy, pytest, pytest-asyncio)
- [ ] T003 [P] Initialize frontend Next.js 15.1 project with TypeScript 5.7, React 19, TailwindCSS, shadcn/ui
- [ ] T004 [P] Create `.env.example` files for backend (`DATABASE_URL`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `R2_*`, `NEXTAUTH_SECRET`) and frontend (`NEXT_PUBLIC_API_URL`, `NEXTAUTH_URL`)
- [ ] T005 [P] Setup ESLint and Prettier for frontend in `frontend/.eslintrc.json` and `frontend/.prettierrc`
- [ ] T006 [P] Setup Python linting (black, flake8, mypy) in `backend/pyproject.toml`
- [ ] T007 [P] Create shared TypeScript types in `shared/types/` (educator.ts, worksheet.ts, lessonPlan.ts, contentModule.ts - extensible base interface)
- [ ] T008 Initialize Git repository with `.gitignore` (exclude `.env`, `node_modules/`, `venv/`, `__pycache__/`, `.next/`)
- [ ] T009 Create README.md with quickstart instructions referencing `specs/001-educator-portal/quickstart.md`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story implementation

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Database & Core Models

- [ ] T010 Setup PostgreSQL database locally (Docker or native) and create `eduai_dev` database
- [ ] T011 Run database initialization script from `specs/001-educator-portal/data-model.md` to create schema (educators, content, content_audit, export_files, sessions, generation_requests tables)
- [ ] T012 Setup Alembic migrations in `backend/alembic/` for schema versioning
- [ ] T013 [P] Create base model classes in `backend/src/models/base.py` (BaseModel with UUID, timestamps, common methods)
- [ ] T014 [P] Create Educator model in `backend/src/models/educator.py` (id, email, password_hash, name, institution, specialty, storage_used, preferences, status)
- [ ] T015 [P] Create Session model in `backend/src/models/session.py` (JWT session tracking, 60-min expiration)
- [ ] T016 Create extensible ContentModule base class in `backend/src/models/content_module.py` (abstract base for all module types - worksheet, lesson_plan, future modules)
- [ ] T017 Create Content model in `backend/src/models/content.py` (id, educator_id, module_type, title, topic, content JSONB, metadata, version, status, search_vector) - uses ContentModule system
- [ ] T018 [P] Create ContentAudit model in `backend/src/models/content_audit.py` (version history tracking per FR-011)
- [ ] T019 [P] Create ExportFile model in `backend/src/models/export_file.py` (PDF/Word export tracking)
- [ ] T020 [P] Create GenerationRequest model in `backend/src/models/generation_request.py` (analytics and cost tracking per FR-017)

### Configuration & Database Connection

- [ ] T021 Create configuration management in `backend/src/config/settings.py` (load environment variables, validate required configs)
- [ ] T022 [P] Setup database connection pool in `backend/src/config/database.py` (asyncpg with pool size 5-20 connections)
- [ ] T023 [P] Create database session dependency in `backend/src/api/dependencies.py` for FastAPI route injection

### Authentication Foundation

- [ ] T024 Implement password hashing utilities in `backend/src/utils/security.py` (bcrypt with 12 rounds, JWT token generation/validation)
- [ ] T025 Create authentication service in `backend/src/services/auth_service.py` (register, login, logout, token refresh)
- [ ] T026 Create authentication middleware in `backend/src/api/middleware/auth.py` (JWT validation, session timeout enforcement per FR-014)
- [ ] T027 Create `get_current_user` dependency in `backend/src/api/dependencies.py` for protected routes

### API Infrastructure

- [ ] T028 Create FastAPI application in `backend/src/main.py` (app initialization, CORS middleware for Next.js origin)
- [ ] T029 [P] Setup API routing structure in `backend/src/api/routes/__init__.py` (register route modules)
- [ ] T030 [P] Create error handling middleware in `backend/src/api/middleware/error_handler.py` (standardized error responses)
- [ ] T031 [P] Create rate limiting middleware in `backend/src/api/middleware/rate_limiter.py` (100 requests/min per IP, 10 generations/hour per educator)
- [ ] T032 [P] Create request validation utilities in `backend/src/utils/validators.py` (Pydantic schemas for common validations)
- [ ] T033 [P] Create logging configuration in `backend/src/config/logging.py` (structured logging with correlation IDs)

### AI Integration Foundation (Extensible Module System)

- [ ] T034 Create AI service base class in `backend/src/services/ai/base_ai_service.py` (abstract interface for LLM providers - OpenAI, Anthropic, future providers)
- [ ] T035 Create OpenAI service in `backend/src/services/ai/openai_service.py` (GPT-4o integration with streaming, retry logic using tenacity)
- [ ] T036 [P] Create Anthropic service in `backend/src/services/ai/anthropic_service.py` (Claude 3.7 Sonnet fallback integration)
- [ ] T037 Create AI provider selector in `backend/src/services/ai/provider_selector.py` (primary/fallback logic, cost tracking)
- [ ] T038 Create web research service in `backend/src/services/web_research_service.py` (searches web for topic information when instructor provides only topic name without context - uses Tavily/Perplexity API or web scraping for medical education content)
- [ ] T039 Create content generation orchestrator in `backend/src/services/content_generation_service.py` (extensible system for module plugins - coordinates prompt generation, LLM calls, web research if needed, response parsing for ANY module type)
- [ ] T040 Create module registry in `backend/src/services/content_generation_service.py` (plugin system for registering new content module generators - worksheet and lesson_plan initially, open for expansion)

### Storage Foundation

- [ ] T041 Create Cloudflare R2 client in `backend/src/services/storage/r2_client.py` (S3-compatible SDK initialization)
- [ ] T042 Create storage service in `backend/src/services/storage/storage_service.py` (upload, download, pre-signed URLs, quota enforcement per FR-026/FR-027)
- [ ] T043 Create storage quota checker in `backend/src/services/storage/quota_checker.py` (80% warning notification per FR-027)

### Frontend Foundation

- [ ] T044 Setup NextAuth.js v5 configuration in `frontend/src/auth.config.ts` (email/password provider, JWT strategy, 60-min session)
- [ ] T045 [P] Create API client in `frontend/src/services/api-client.ts` (Axios instance with auth interceptor, base URL from env)
- [ ] T046 [P] Create auth service in `frontend/src/services/auth-service.ts` (login, register, logout, token refresh)
- [ ] T047 Create AuthContext in `frontend/src/context/AuthContext.tsx` (React context for user state, session management)
- [ ] T048 [P] Create useAuth hook in `frontend/src/hooks/useAuth.ts` (access user, login, logout methods)
- [ ] T049 Create authentication pages: `frontend/src/pages/auth/signin.tsx` and `frontend/src/pages/auth/register.tsx`
- [ ] T050 [P] Create protected route wrapper in `frontend/src/components/auth/ProtectedRoute.tsx` (redirect to login if unauthenticated)

**Checkpoint**: Foundation ready - extensible module system in place, user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Generate Educational Worksheets (Priority: P1) 🎯 MVP

**Goal**: Enable educators to generate AI-powered worksheets by pasting topic information OR just a topic name. System generates: topic overview, 5 fill-in-blank questions (with word bank), 5 multiple choice questions (4 choices each), 3 open-ended questions, and complete answer key. If only topic name provided (e.g., "cystic fibrosis"), system researches online to gather sufficient information.

**Independent Test**:
- **Test 1**: Educator pastes detailed information about "cardiac arrhythmias", receives worksheet with overview + 5 fill-blank + 5 MCQ + 3 open-ended + answer key within 30 seconds
- **Test 2**: Educator enters only "cystic fibrosis" (no context), system researches topic online, generates complete worksheet with same structure

**Module Architecture Note**: This implements the FIRST module in the extensible system. The worksheet generator will serve as the reference implementation for future modules.

**Worksheet Structure**:
```
1. Topic Overview (2-3 paragraphs summarizing key concepts)
2. Fill-in-the-Blank Section (5 questions)
   - Word Bank (all answers provided)
3. Multiple Choice Section (5 questions, 4 choices each)
4. Open-Ended Questions (3 questions)
5. Answer Key (separate section with all answers and explanations)
```

### Backend Implementation

- [ ] T051 [P] [US1] Create worksheet module schema in `backend/src/schemas/modules/worksheet_schema.py` (Pydantic model: overview{}, fill_in_blank{questions[], word_bank[]}, multiple_choice{questions[], choices[], correct[]}, open_ended{questions[]}, answer_key{})
- [ ] T052 [P] [US1] Create content enrichment service in `backend/src/services/content_enrichment_service.py` (detects if input is just topic vs detailed content, triggers web research if needed, formats enriched content for prompt)
- [ ] T053 [P] [US1] Create worksheet prompt builder in `backend/src/services/modules/worksheet_prompt_builder.py` (generates structured prompt: "Create overview, 5 fill-blank with word bank, 5 MCQ with 4 choices, 3 open-ended, answer key" - uses enriched content)
- [ ] T054 [US1] Create worksheet generator in `backend/src/services/modules/worksheet_generator.py` (implements ContentModule interface, checks if research needed, uses AI service with structured prompt, parses response into strict worksheet schema with all 5+5+3 questions)
- [ ] T055 [US1] Create worksheet validator in `backend/src/utils/worksheet_validator.py` (validates output has exactly 5 fill-blank, 5 MCQ, 3 open-ended, word bank matches blanks, MCQ has 4 choices each, answer key is complete)
- [ ] T056 [US1] Register worksheet module in module registry in `backend/src/services/content_generation_service.py` (plugin registration: `registry.register('worksheet', WorksheetGenerator)`)
- [ ] T057 [US1] Create content generation routes in `backend/src/api/routes/content.py` (`POST /content/generate` endpoint using module registry, supports both detailed input and topic-only input)
- [ ] T058 [US1] Implement content retrieval route in `backend/src/api/routes/content.py` (`GET /content/{contentId}` with streaming status support)
- [ ] T059 [US1] Implement content save logic in `backend/src/services/content_service.py` (save to database, update storage_used, trigger audit log per FR-007, FR-011)
- [ ] T060 [US1] Add generation request logging in content generation service (token count, cost, duration tracking, whether research was used per FR-017)
- [ ] T061 [US1] Add medical content disclaimer in response metadata per FR-015

### Frontend Implementation

- [ ] T062 [P] [US1] Create worksheet form component in `frontend/src/components/content/WorksheetForm.tsx` (large text area for topic information OR topic name, difficulty level dropdown, "Auto-research if needed" checkbox)
- [ ] T063 [P] [US1] Create worksheet preview component in `frontend/src/components/content/WorksheetPreview.tsx` (displays: overview, fill-in-blank section with word bank, MCQ section with radio buttons, open-ended section, answer key toggle button showing separate answer key)
- [ ] T064 [P] [US1] Create generation progress indicator in `frontend/src/components/content/GenerationProgress.tsx` (shows "Researching topic..." if research triggered, then "Generating worksheet...", estimated time)
- [ ] T065 [US1] Create generate page in `frontend/src/pages/generate.tsx` (worksheet form, progress indicator with research status, preview integration)
- [ ] T066 [US1] Create content service in `frontend/src/services/content-service.ts` (API calls: generateContent with input_text and auto_research flag, getContent, saveContent)
- [ ] T067 [US1] Create useContentGeneration hook in `frontend/src/hooks/useContentGeneration.ts` (manages generation state, displays research status if applicable, polling for status)
- [ ] T068 [US1] Add error handling for generation failures (timeout after 30 sec, display error message, suggest adding more detail or retry)
- [ ] T069 [US1] Add success notification with save option after generation completes
- [ ] T070 [US1] Add worksheet structure validation in preview (verify 5 fill-blank, 5 MCQ, 3 open-ended present before allowing save)

**Checkpoint**: Worksheet generation module fully functional with web research capability - demonstrates extensible module pattern for future additions

---

## Phase 4: User Story 2 - Create Lesson Plans (Priority: P2)

**Goal**: Enable educators to generate structured lesson plans with objectives, activities, timing breakdown, and assessment strategies, demonstrating the second module in the extensible system.

**Independent Test**: Educator selects "Create Lesson Plan", inputs "acute coronary syndrome" with "60-minute session", receives structured lesson plan with timing allocated to introduction, core content, practice, assessment. Can save to library.

**Module Architecture Note**: This implements the SECOND module using the same extensible pattern as worksheet module, validating the plugin architecture.

### Backend Implementation

- [ ] T071 [P] [US2] Create lesson plan module schema in `backend/src/schemas/modules/lesson_plan_schema.py` (Pydantic model: learning_objectives[], session_details{}, activities[], assessment{}, resources[])
- [ ] T072 [P] [US2] Create lesson plan prompt builder in `backend/src/services/modules/lesson_plan_prompt_builder.py` (generates prompts based on topic, duration, learning level - follows worksheet pattern, can use web research if needed)
- [ ] T073 [US2] Create lesson plan generator in `backend/src/services/modules/lesson_plan_generator.py` (implements ContentModule interface, uses AI service, parses response into lesson plan schema)
- [ ] T074 [US2] Register lesson plan module in module registry in `backend/src/services/content_generation_service.py` (plugin registration: `registry.register('lesson_plan', LessonPlanGenerator)`)
- [ ] T075 [US2] Extend content generation routes to support lesson_plan type (same `/content/generate` endpoint, module registry handles routing)
- [ ] T076 [US2] Add ACGME competency framework alignment in lesson plan metadata (learning objectives mapped to competency milestones)

### Frontend Implementation

- [ ] T077 [P] [US2] Create lesson plan form component in `frontend/src/components/content/LessonPlanForm.tsx` (topic, duration, session format, target learners inputs)
- [ ] T078 [P] [US2] Create lesson plan preview component in `frontend/src/components/content/LessonPlanPreview.tsx` (displays objectives, activities timeline, assessment methods)
- [ ] T079 [US2] Add lesson plan tab to generate page in `frontend/src/pages/generate.tsx` (tab switcher: Worksheet | Lesson Plan)
- [ ] T080 [US2] Extend content service to handle lesson_plan type in `frontend/src/services/content-service.ts`
- [ ] T081 [US2] Add duration visualization in lesson plan preview (timeline graph showing activity breakdown)

**Checkpoint**: Two modules implemented - worksheet and lesson plan both functional, module system proven extensible

---

## Phase 5: User Story 3 - Manage Content Library (Priority: P3)

**Goal**: Enable educators to organize, search, and reuse generated content (worksheets, lesson plans, and future modules) with folders, tags, versioning, and editing capabilities.

**Independent Test**: Educator saves multiple worksheets and lesson plans, navigates to "My Library", sees all content organized by date, searches for "cardiology", filters results, duplicates a worksheet, edits it without affecting original. Version history shows last 5 changes per FR-011.

### Backend Implementation

- [ ] T078 [P] [US3] Create search service in `backend/src/services/search_service.py` (PostgreSQL full-text search using search_vector, filters by type/status/difficulty, pagination)
- [ ] T079 [P] [US3] Create content library routes in `backend/src/api/routes/library.py` (`GET /content/search`, query params: q, type, difficulty_level, status, limit, offset)
- [ ] T080 [US3] Implement content update route in `backend/src/api/routes/content.py` (`PUT /content/{contentId}` with version increment, audit trail trigger per FR-011)
- [ ] T081 [US3] Implement content duplicate route in `backend/src/api/routes/content.py` (`POST /content/{contentId}/duplicate` creates new ID, resets version to 1)
- [ ] T082 [US3] Implement content delete route in `backend/src/api/routes/content.py` (`DELETE /content/{contentId}` soft delete with status='archived')
- [ ] T083 [US3] Implement version history route in `backend/src/api/routes/content.py` (`GET /content/{contentId}/versions` returns last 5 versions from content_audit table)
- [ ] T084 [US3] Add folder/tag management in content metadata (JSONB field: tags[], folder_id) - enable organization per FR-008
- [ ] T085 [US3] Optimize search query performance (ensure GIN index on search_vector, test < 2 sec for 500 items per SC-012)

### Frontend Implementation

- [ ] T086 [P] [US3] Create library page in `frontend/src/pages/library.tsx` (content grid, search bar, filters, pagination)
- [ ] T087 [P] [US3] Create content card component in `frontend/src/components/library/ContentCard.tsx` (displays title, topic, type, date, actions: view/edit/duplicate/delete)
- [ ] T088 [P] [US3] Create search bar component in `frontend/src/components/library/SearchBar.tsx` (text search, real-time results)
- [ ] T089 [P] [US3] Create filter panel component in `frontend/src/components/library/FilterPanel.tsx` (type, difficulty, status filters)
- [ ] T090 [US3] Create library service in `frontend/src/services/library-service.ts` (API calls: searchContent, updateContent, duplicateContent, deleteContent, getVersionHistory)
- [ ] T091 [US3] Create useLibrary hook in `frontend/src/hooks/useLibrary.ts` (manages search state, filters, pagination)
- [ ] T092 [US3] Create content editor modal in `frontend/src/components/library/ContentEditor.tsx` (edit mode with module-specific form, save/cancel actions)
- [ ] T093 [US3] Create version history modal in `frontend/src/components/library/VersionHistory.tsx` (displays last 5 versions with diff view, restore option)
- [ ] T094 [US3] Add folder/tag organization UI in library page (create folder, assign tags, filter by folder/tag)
- [ ] T095 [US3] Add bulk actions: select multiple content items, bulk delete/archive/tag

**Checkpoint**: Full library management functional - search, organize, version, edit all working for current and future modules

---

## Phase 6: User Story 4 - Customize AI Generation Parameters (Priority: P4)

**Goal**: Enable educators to control AI generation style, terminology level, question formats, and citation requirements to match teaching philosophy and institutional standards. Parameters apply to ALL current and future modules.

**Independent Test**: Educator accesses "Advanced Options" when generating worksheet, sets "Use Socratic questioning style" and "Include evidence-based citations", generates content, verifies output matches preferences. Saves as default, generates new content, preferences automatically applied.

### Backend Implementation

- [ ] T096 [P] [US4] Create generation preferences schema in `backend/src/schemas/generation_preferences.py` (Pydantic model: style, terminology_level, question_formats[], citation_requirements, institution_profiles[])
- [ ] T097 [US4] Add preferences field to Educator model in `backend/src/models/educator.py` (JSONB column for generation_preferences)
- [ ] T098 [US4] Create preferences service in `backend/src/services/preferences_service.py` (CRUD for educator preferences, institution profile management)
- [ ] T099 [US4] Extend worksheet/lesson plan prompt builders to incorporate preferences (inject style, citations, terminology adjustments into prompts)
- [ ] T100 [US4] Create preferences routes in `backend/src/api/routes/preferences.py` (`GET /profile/preferences`, `PUT /profile/preferences`, `POST /profile/preferences/profiles` for institution-specific profiles)
- [ ] T101 [US4] Add preference override parameter to generation endpoint (allow per-request preferences or use saved defaults)

### Frontend Implementation

- [ ] T102 [P] [US4] Create advanced options panel in `frontend/src/components/content/AdvancedOptions.tsx` (style dropdown, terminology slider, question format checkboxes, citation toggle)
- [ ] T103 [US4] Create preferences page in `frontend/src/pages/settings/preferences.tsx` (manage default preferences, create institution profiles)
- [ ] T104 [US4] Create institution profile manager in `frontend/src/components/settings/InstitutionProfiles.tsx` (add/edit/delete profiles, switch between profiles)
- [ ] T105 [US4] Extend worksheet and lesson plan forms to include advanced options toggle
- [ ] T106 [US4] Create preferences service in `frontend/src/services/preferences-service.ts` (API calls: getPreferences, updatePreferences, createProfile)
- [ ] T107 [US4] Add "Save as Default" button in advanced options panel

**Checkpoint**: Customization system complete - educators can tailor AI generation for all modules to their needs

---

## Phase 7: Export & Storage Management (Cross-Story Feature)

**Purpose**: PDF/Word export and storage quota management - affects multiple user stories

### Export Implementation

- [ ] T108 [P] Create Puppeteer service in `backend/src/services/export/puppeteer_service.py` (PDF generation from HTML templates)
- [ ] T109 [P] Create docx service in `backend/src/services/export/docx_service.py` (Word document generation from content)
- [ ] T110 Create export orchestrator in `backend/src/services/export/export_service.py` (module-agnostic: detects content type, routes to appropriate template, generates export, uploads to R2, tracks in export_files table)
- [ ] T111 Create export routes in `backend/src/api/routes/export.py` (`POST /export/pdf`, `POST /export/docx`, `GET /export/{exportId}`)
- [ ] T112 [P] Create HTML templates for PDF export in `backend/src/templates/export/` (worksheet.html, lesson_plan.html - extensible for future modules)
- [ ] T113 Create export cleanup job in `backend/src/jobs/export_cleanup.py` (delete exports older than 90 days, runs nightly)
- [ ] T114 [P] Create export button component in `frontend/src/components/content/ExportButton.tsx` (PDF/Word/TXT options, download link)
- [ ] T115 Add export functionality to worksheet preview and lesson plan preview components

### Storage Management

- [ ] T116 Create storage monitoring service in `backend/src/services/storage/storage_monitor.py` (check quota, trigger warnings at 80% per FR-027)
- [ ] T117 Create storage warning email notification in `backend/src/services/notifications/storage_notification.py`
- [ ] T118 Create storage quota enforcement in content save and export operations (reject if quota exceeded per FR-026)
- [ ] T119 [P] Create storage usage component in `frontend/src/components/profile/StorageUsage.tsx` (progress bar showing used/total, warning at 80%)
- [ ] T120 Add storage usage to profile page in `frontend/src/pages/profile.tsx`

**Checkpoint**: Export works for all current and future modules, storage quota enforced

---

## Phase 8: Dashboard & User Profile

**Purpose**: Landing page after login, user profile management

- [ ] T121 [P] Create dashboard page in `frontend/src/pages/dashboard.tsx` (recent content, quick actions: Generate Worksheet, Generate Lesson Plan, View Library)
- [ ] T122 [P] Create recent content widget in `frontend/src/components/dashboard/RecentContent.tsx` (displays last 5 generated items)
- [ ] T123 [P] Create quick stats widget in `frontend/src/components/dashboard/QuickStats.tsx` (total worksheets, total lesson plans, storage used)
- [ ] T124 Create profile page in `frontend/src/pages/profile.tsx` (edit name, institution, specialty, change password)
- [ ] T125 Create profile update route in `backend/src/api/routes/profile.py` (`GET /profile`, `PUT /profile`, `PUT /profile/password`)
- [ ] T126 [P] Create navigation layout in `frontend/src/components/layout/Layout.tsx` (sidebar: Dashboard, Generate, Library, Profile, Logout)

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Improvements affecting multiple user stories, production readiness

### Performance Optimization

- [ ] T127 [P] Implement Redis caching for frequently requested topics in `backend/src/services/cache_service.py` per FR-024
- [ ] T128 Optimize database queries: add missing indexes, run EXPLAIN ANALYZE on slow queries (target < 2 sec for search per SC-012)
- [ ] T129 [P] Implement connection pooling optimization for concurrent generation requests (test 50 concurrent users per SC-011)
- [ ] T130 Add request/response compression middleware in `backend/src/main.py`

### Security Hardening

- [ ] T131 [P] Implement input sanitization for all user inputs (prevent XSS, SQL injection in JSONB content)
- [ ] T132 Add OWASP security headers in response middleware (CSP, X-Frame-Options, etc.)
- [ ] T133 [P] Implement content moderation using OpenAI moderation endpoint before saving generated content per FR-018
- [ ] T134 Add rate limiting per educator (not just per IP) for generation endpoint

### Error Handling & Logging

- [ ] T135 [P] Add structured error logging for all API routes (correlation ID, user ID, request details)
- [ ] T136 Implement graceful degradation for AI service failures (fallback to Claude if OpenAI fails, error message to user)
- [ ] T137 [P] Add monitoring alerts for critical errors (database connection loss, AI API quota exceeded)

### Testing & Validation (Optional)

- [ ] T138 [P] Create integration tests for worksheet generation flow in `backend/tests/integration/test_worksheet_generation.py`
- [ ] T139 [P] Create integration tests for lesson plan generation flow in `backend/tests/integration/test_lesson_plan_generation.py`
- [ ] T140 [P] Create E2E test for complete user journey in `frontend/tests/e2e/content-generation.spec.ts` (Playwright: login → generate worksheet → save → search → export)
- [ ] T141 Run quickstart.md validation: follow all steps, verify application works end-to-end

### Documentation

- [ ] T142 [P] Update README.md with deployment instructions and architecture overview
- [ ] T143 [P] Document module plugin system in `backend/docs/MODULE_PLUGIN_GUIDE.md` (how to add new content modules - reference worksheet/lesson_plan as examples)
- [ ] T144 [P] Document API endpoints in OpenAPI/Swagger (auto-generated at `/docs` by FastAPI)
- [ ] T145 Create user guide for educators in `docs/USER_GUIDE.md` (how to generate content, use advanced options, manage library)

### Deployment Preparation

- [ ] T146 Create Dockerfile for backend in `backend/Dockerfile` (Python 3.12, FastAPI with uvicorn, multi-stage build)
- [ ] T147 [P] Create docker-compose.yml for local development (backend, frontend, PostgreSQL, Redis)
- [ ] T148 Configure Vercel deployment for frontend (vercel.json, environment variables)
- [ ] T149 [P] Create AWS ECS task definition and deployment scripts in `deploy/ecs/`
- [ ] T150 Setup database migrations for production (Alembic upgrade, backup strategy)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phases 3-6)**: All depend on Foundational phase completion
  - **US1 (Worksheet)**: Can start after Foundational (Phase 2) - No dependencies on other stories, implements first module
  - **US2 (Lesson Plan)**: Can start after Foundational (Phase 2) - No dependencies on other stories, validates module pattern
  - **US3 (Library)**: Can start after Foundational (Phase 2) - Works with any module type (worksheet, lesson plan, future modules)
  - **US4 (Customization)**: Can start after Foundational (Phase 2) - Enhances all modules but independently testable
- **Export & Storage (Phase 7)**: Can start after Foundational, integrates with all stories once complete
- **Dashboard (Phase 8)**: Can start anytime after Foundational, depends on US1/US2/US3 for useful data
- **Polish (Phase 9)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Independent - implements first content module (worksheet)
- **User Story 2 (P2)**: Independent - implements second content module (lesson plan), validates extensible architecture
- **User Story 3 (P3)**: Independent - library works with any module type
- **User Story 4 (P4)**: Independent - preferences apply to all modules

### Module Extensibility Design

The architecture is specifically designed to allow **easy addition of new content modules** without modifying core systems:

1. **To add a new module** (e.g., "quiz", "flashcards", "simulation"):
   - Create schema in `backend/src/schemas/modules/<module>_schema.py`
   - Create prompt builder in `backend/src/services/modules/<module>_prompt_builder.py`
   - Create generator in `backend/src/services/modules/<module>_generator.py` (implements ContentModule interface)
   - Register in module registry: `registry.register('<module>', <Module>Generator)`
   - Create frontend form in `frontend/src/components/content/<Module>Form.tsx`
   - Create frontend preview in `frontend/src/components/content/<Module>Preview.tsx`
   - Add export template in `backend/src/templates/export/<module>.html`
   - **No changes required** to: core models, AI services, library, search, export orchestrator, preferences

2. **Module registration happens at runtime** - new modules are detected and routed automatically

3. **All cross-cutting concerns work automatically** for new modules:
   - Search (full-text search on module content)
   - Versioning (audit trail per FR-011)
   - Export (PDF/Word generation)
   - Preferences (style, citations apply to all modules)
   - Storage quota (counts toward 500MB limit)
   - Library management (organize, tag, duplicate)

### Within Each User Story

- Models before services
- Services before routes/endpoints
- Backend routes before frontend components
- Core implementation before UI integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- Models within a story marked [P] can run in parallel
- Frontend components within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1 (Worksheet Generation)

```bash
# Launch all backend models together:
Task: "Create worksheet module schema in backend/src/schemas/modules/worksheet_schema.py"
Task: "Create worksheet prompt builder in backend/src/services/modules/worksheet_prompt_builder.py"

# Launch all frontend components together after backend is done:
Task: "Create worksheet form component in frontend/src/components/content/WorksheetForm.tsx"
Task: "Create worksheet preview component in frontend/src/components/content/WorksheetPreview.tsx"
Task: "Create generation progress indicator in frontend/src/components/content/GenerationProgress.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - includes extensible module system)
3. Complete Phase 3: User Story 1 (Worksheet generation - first module demonstrating plugin pattern)
4. **STOP and VALIDATE**: Test worksheet generation independently
5. Deploy/demo MVP

### Incremental Delivery (Recommended)

1. Complete Setup + Foundational → Foundation ready with module plugin system
2. Add User Story 1 (Worksheet) → Test independently → Deploy/Demo (MVP! First module working)
3. Add User Story 2 (Lesson Plan) → Test independently → Deploy/Demo (Two modules prove extensibility)
4. Add User Story 3 (Library) → Test independently → Deploy/Demo (Management works for all modules)
5. Add User Story 4 (Customization) → Test independently → Deploy/Demo (Power user features)
6. Add Phase 7 (Export) → Deploy/Demo (Full feature set)
7. Each story adds value without breaking previous stories
8. **Future**: Add new modules (quiz, flashcards, simulation) using same plugin pattern - no architecture changes needed

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together (establish module architecture)
2. Once Foundational is done:
   - Developer A: User Story 1 (Worksheet module)
   - Developer B: User Story 2 (Lesson Plan module)
   - Developer C: User Story 3 (Library)
   - Developer D: User Story 4 (Customization)
3. Stories complete and integrate independently
4. **Module extensibility benefits**: Future developers can add modules without coordination

---

## Notes

- [P] tasks = different files, no dependencies, can run in parallel
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- **Module Architecture**: Worksheet and lesson plan are the first two implementations of the extensible ContentModule system. The architecture is designed for easy addition of future modules (quiz, flashcards, simulation, case studies, etc.) without modifying core infrastructure.
- **Extensibility Validation**: By Phase 4 completion, two modules working proves the plugin pattern. Adding future modules should take ~1-2 days per module (schema + generator + UI form/preview).
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Test module extensibility by planning a third module (e.g., "quiz") and verifying it can be added without touching foundational code

---

## Future Module Examples (Out of Scope - Reference Only)

To add a **Quiz Module** in the future (estimated 1-2 days):
- Create `quiz_schema.py` (questions[], answers[], scoring{})
- Create `quiz_generator.py` (implements ContentModule interface)
- Register: `registry.register('quiz', QuizGenerator)`
- Create `QuizForm.tsx` and `QuizPreview.tsx`
- Create `quiz.html` export template
- **Zero changes** to: database schema, AI services, library, search, export system, auth, storage

To add a **Flashcard Module**:
- Create `flashcard_schema.py` (cards[], category, spaced_repetition{})
- Create `flashcard_generator.py`
- Register: `registry.register('flashcard', FlashcardGenerator)`
- Create UI components
- **All cross-cutting features work automatically**

This demonstrates the architecture's forward-thinking design for medical education content generation at scale.
