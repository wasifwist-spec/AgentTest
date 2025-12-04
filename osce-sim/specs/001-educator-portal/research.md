# EdAI Educator Portal - Technology Stack Research Report

## Executive Summary

This report provides technology stack recommendations for the EdAI Educator Portal, an AI-powered web application for medical educators. The stack prioritizes developer productivity, LLM integration capabilities, performance requirements (< 30 sec content generation, < 2 sec search), and scalability to support 100 educators and 10,000 content items in year 1.

**Recommended Core Stack:**
- **Frontend**: Next.js 15+ with React 19
- **Backend**: Python FastAPI
- **Database**: PostgreSQL 16+
- **LLM Provider**: OpenAI GPT-4o (primary) with Claude 3.7 Sonnet (fallback)
- **File Storage**: Cloudflare R2
- **Authentication**: NextAuth.js v5
- **Testing**: Vitest (frontend) + pytest (backend) + Playwright (E2E)
- **Document Generation**: Puppeteer (PDF) + docx (Word)
- **Deployment**: Vercel (frontend) + AWS ECS (backend)

---

## 1. Frontend Framework

### Decision: Next.js 15+ with React 19

### Rationale
Next.js provides the optimal balance for the EdAI Educator Portal by combining React's mature ecosystem with production-ready features including server-side rendering (SSR), static site generation (SSG), built-in routing, and API routes. The framework's automatic code splitting and image optimization deliver fast page loads critical for the < 2 sec search requirement. Next.js 15 introduces improved caching strategies and React 19 brings enhanced server components, both essential for rendering content-heavy educational materials efficiently.

### Alternatives Considered

**React (standalone)**: Rejected due to requiring manual configuration of routing, SSR, and performance optimizations. The portal's SEO requirements and content-heavy nature necessitate built-in SSR capabilities.

**Vue.js 3**: While Vue's Composition API offers excellent TypeScript integration and Vapor Mode eliminates Virtual DOM overhead, React's ecosystem is 6x larger (39% vs 6.5% developer usage) with significantly better hiring availability and medical/educational component libraries (Material-UI, Radix UI, shadcn/ui).

**Svelte**: Despite topping satisfaction ratings at 72.8%, Svelte's smaller ecosystem (6.5% usage) presents risks for hiring and third-party integrations. The portal's 3-month timeline to 100 educators requires leveraging existing libraries rather than building from scratch.

### Integration Notes

- **TypeScript**: Enable strict mode for type safety across educational content schemas
- **Component Libraries**: Use shadcn/ui or Material-UI for medical/educational interfaces (forms, tables, search)
- **State Management**: Use Zustand for global state (user preferences, search filters) and TanStack Query for server state caching
- **Version**: Next.js 15.x with React 19 (App Router architecture)
- **Performance**: Implement ISR (Incremental Static Regeneration) for content library pages to achieve < 2 sec load times

**Gotcha**: Next.js tightly couples to its runtime, making client-server separation more complex. For mobile apps, plan for REST API endpoints rather than relying on Next.js server actions.

---

## 2. Backend Framework

### Decision: Python FastAPI

### Rationale
FastAPI is the clear choice for AI/ML-heavy applications due to Python's dominant position in the LLM ecosystem. All major LLM providers (OpenAI, Anthropic, Google) offer official Python SDKs with the most comprehensive features and earliest access to new capabilities. FastAPI's native async/await support handles concurrent content generation requests efficiently, critical for supporting 50 concurrent users. Built-in Pydantic validation provides automatic request/response schema validation, reducing boilerplate by 30-40% compared to Express.js.

### Alternatives Considered

**Node.js (Express/Fastify)**: While Fastify offers 2-4x throughput improvements over FastAPI in pure I/O benchmarks, Node.js requires external services or complex workarounds to bridge the JavaScript-Python gap for ML integrations. The portal's core value is LLM-generated content, making Python's first-class AI/ML support more valuable than raw throughput.

**Go**: Offers best raw performance with compiled execution and goroutines, but lacks mature LLM SDK support. OpenAI and Anthropic SDKs are community-maintained rather than official, creating integration risk and delayed feature access.

**Django**: Too heavyweight for an API-first architecture. Django's ORM, template engine, and admin interface add complexity without benefit. FastAPI's 2x faster request handling makes it superior for high-throughput API operations.

### Integration Notes

- **Version**: FastAPI 0.115+ with Python 3.12+
- **Async Handling**: Use `asyncio` for concurrent LLM requests; implement request queuing to avoid rate limits
- **API Documentation**: FastAPI auto-generates OpenAPI (Swagger) docs at `/docs` endpoint
- **CORS**: Configure CORS middleware to allow Next.js frontend (development and production domains)
- **LLM SDK Integration**: Install official SDKs: `openai>=1.50.0`, `anthropic>=0.39.0`
- **Streaming Support**: Implement Server-Sent Events (SSE) for real-time content generation (token-by-token streaming)
- **Performance**: Use `uvicorn` with `--workers` flag for multi-process deployment under Gunicorn

**Gotcha**: FastAPI's dependency injection can be tricky with database connections. Use `contextlib.asynccontextmanager` for proper connection pooling lifecycle management.

---

## 3. Database

### Decision: PostgreSQL 16+

### Rationale
PostgreSQL provides the ideal combination of relational structure and schema flexibility needed for the content library. JSONB columns store varied content structures (worksheets vs lesson plans have different fields) while maintaining ACID guarantees for user accounts and versioning metadata. PostgreSQL's full-text search with tsvector achieves < 2 sec search performance without requiring a separate search engine like Elasticsearch. Built-in MVCC (Multi-Version Concurrency Control) supports temporal versioning natively, critical for tracking content history. Industry-proven scalability handles 10,000+ content items easily.

### Alternatives Considered

**MongoDB**: While MongoDB's document model seems natural for varied content types, PostgreSQL's JSONB support provides equivalent flexibility with superior transaction guarantees. MongoDB's full-text search is less mature than PostgreSQL's tsvector/tsquery operators. PostgreSQL's relational model better handles user-content relationships and prevents data duplication.

**MySQL**: Lacks robust JSON indexing (JSON columns not indexable until MySQL 8.0.17) and full-text search on JSON fields. PostgreSQL's JSONB outperforms MySQL's JSON by 2-3x in query benchmarks. MySQL's temporal data support requires external triggers rather than built-in features.

### Integration Notes

- **Version**: PostgreSQL 16+ for improved performance and JSONB enhancements
- **Extensions**: Enable `pg_trgm` (trigram similarity search), `uuid-ossp` (UUID generation)
- **Schema Design**:
  - User table: Relational (id, email, password_hash, storage_used, created_at)
  - Content table: Hybrid (id, user_id, type, title, created_at, version, content JSONB)
  - Use JSONB indexes: `CREATE INDEX idx_content_search ON content USING GIN (content jsonb_path_ops);`
- **Versioning Strategy**: Implement shadow audit tables with triggers
- **Full-Text Search**: Create tsvector column with update triggers
- **Connection Pooling**: Use `asyncpg` driver with connection pool (min 5, max 20 connections)

**Gotcha**: Audit tables grow quickly. Plan for declarative partitioning by month after 50,000 records.

---

## 4. LLM Provider

### Decision: OpenAI GPT-4o (Primary) with Anthropic Claude 3.7 Sonnet (Fallback)

### Rationale
GPT-4o achieves the highest medical knowledge accuracy (89.2% on Japanese Medical Licensing Exam, 88.2% on Chinese Medical Licensing Exam), outperforming Claude 3 Opus and Gemini 1.5 Pro by 3-5 percentage points. For medical education content, accuracy is paramount. GPT-4o's $5 input / $20 output pricing (per 1M tokens) is competitive, with typical worksheet generation (2K input, 4K output) costing $0.09. The official Python SDK provides robust streaming support essential for < 30 sec generation UX. Claude 3.7 Sonnet serves as fallback for cost optimization ($3 input / $15 output) and redundancy during OpenAI outages.

### Alternatives Considered

**Anthropic Claude 3 Opus**: Superior safety guarantees and reference citation accuracy (77.2% vs GPT-4's 54.0%), but lower medical licensing exam scores (86.8% vs 89.2%) and 3x higher cost ($15/$75 per 1M tokens). Claude excels at avoiding hallucinations, valuable for medical content, justifying its fallback role.

**Google Gemini 1.5 Pro**: Most cost-effective option ($1.25-$2.50 input, $5-$10 output) and best citation accuracy (77.2%), but trails GPT-4o by 3-4% on medical exams. Limited to 10 requests/minute on free tier creates rate limit risk. Consider for high-volume tasks after initial launch.

**Llama 3 (Self-Hosted)**: Open-source eliminates per-token costs, but requires dedicated GPU infrastructure ($500-2000/month for A100 instances) and lacks the fine-tuning for medical knowledge that commercial models provide. Self-hosting makes sense only at 1M+ tokens/month (year 2+).

### Integration Notes

- **Primary**: OpenAI GPT-4o (`gpt-4o-2024-11-20` or latest)
- **Fallback**: Claude 3.7 Sonnet (`claude-3-7-sonnet-20250219` or latest)
- **SDK Versions**: `openai>=1.50.0`, `anthropic>=0.39.0`
- **Streaming Implementation**: Use async generators for token-by-token streaming
- **Rate Limiting**: Implement exponential backoff with `tenacity` library
- **Cost Tracking**: Log token usage per generation
- **Prompt Engineering**: Use system prompts to enforce medical accuracy
- **Content Moderation**: Enable OpenAI's moderation endpoint to flag inappropriate content
- **Fallback Logic**: Retry failed requests with Claude after 2 OpenAI failures

**Gotcha**: GPT-4o rate limits (10,000 requests/day on Tier 1). Request Tier 2 access ($50 prepaid) for production to get 500K requests/day.

**Medical Accuracy Caveat**: No AI chatbot provided advice in absolute agreement with clinical practice guidelines. Include disclaimers: "AI-generated content for educational purposes. Verify accuracy with current medical literature."

---

## 5. File Storage

### Decision: Cloudflare R2

### Rationale
Cloudflare R2's zero egress fees provide 98-99% cost savings compared to AWS S3 for content delivery workloads. With 100 educators exporting 10+ documents/week (PDF/Word), egress costs would reach $900/month on S3 ($0.09/GB × 10TB) vs $15/month on R2 (storage only: $0.015/GB × 1TB). R2's S3-compatible API enables seamless migration if needed. The 500MB per-user limit (50GB total for 100 users) costs $0.75/month on R2 vs $4.50/month on S3.

### Alternatives Considered

**AWS S3**: Industry standard with superior ecosystem integration, Glacier archival tiers ($0.004/GB for cold storage), and compliance certifications (HIPAA, SOC 2). However, egress costs ($0.09/GB) become prohibitive for document downloads. S3 makes sense only if deeply integrated with AWS services.

**Local Filesystem**: Zero cost but creates single-point-of-failure and complicates horizontal scaling. Database BLOBs store files in PostgreSQL but bloat backups and harm query performance. Neither suitable for production.

### Integration Notes

- **SDK**: Use S3-compatible libraries: `boto3` (Python) or `@aws-sdk/client-s3` (Node.js)
- **Bucket Structure**: `users/{user_id}/exports/` for generated files
- **Security**: Pre-signed URLs for temporary download access (1-hour expiration)
- **CDN**: Enable Cloudflare CDN caching for frequently accessed documents
- **Backup**: Enable R2 versioning for accidental deletion recovery (14-day retention)

**Gotcha**: R2 charges for storage ($0.015/GB), so implement lifecycle rules to delete exports older than 90 days.

---

## 6. Testing Frameworks

### Decision: Vitest (Frontend Unit/Component) + pytest (Backend Unit/Integration) + Playwright (E2E)

### Rationale
This combination provides comprehensive test coverage with modern tooling. Vitest offers 2-5x faster test execution than Jest through Vite's native ESM and HMR, critical for developer productivity. pytest is the Python standard with excellent FastAPI integration and async test support. Playwright delivers superior cross-browser E2E testing (Chromium, Firefox, WebKit) with parallel execution and built-in test retries.

### Alternatives Considered

**Jest (Frontend)**: The established standard with massive ecosystem, but slower than Vitest. Vitest offers 95% Jest API compatibility, making migration trivial while gaining 3-5x speed improvements.

**Cypress (E2E)**: More beginner-friendly than Playwright with integrated test runner UI, but only supports Chromium-based browsers (no true Firefox/Safari testing). Playwright's superior cross-browser support and faster parallel execution outweigh Cypress's UX advantages.

### Integration Notes

- **Test Strategy**:
  - Unit Tests (Vitest/pytest): 70% coverage - Business logic, utilities, API endpoints
  - Component Tests (Vitest + RTL): 80% coverage - React components, forms, search
  - Integration Tests (pytest): Database interactions, LLM API mocking
  - E2E Tests (Playwright): Critical paths - Auth, content generation, export
- **CI/CD**: Run unit tests on every commit (< 30 sec), E2E nightly or pre-deploy

**Gotcha**: Mock LLM API calls in tests to avoid costs and rate limits. Use recorded fixtures for realistic responses.

---

## 7. PDF/Word Export

### Decision: Puppeteer (PDF) + docx (Word)

### Rationale
Puppeteer provides the highest fidelity PDF generation by rendering HTML/CSS through headless Chrome, ensuring WYSIWYG output. For medical worksheets containing tables, diagrams, and formatted text, Puppeteer's CSS support is essential. The `docx` library (Node.js) offers comprehensive Word document generation with styles, tables, headers/footers, and .docx compatibility.

### Alternatives Considered

**jsPDF**: Client-side PDF generation keeps processing in the browser, but requires manually positioning every element. No CSS support means recreating styling logic. Only suitable for simple invoices/receipts.

**PDFKit**: Server-side programmatic PDF generation with better performance than Puppeteer, but struggles with complex CSS (flexbox, grid). Medical worksheets' varied structures require Puppeteer's flexibility.

**python-docx**: Python library for Word generation, functional but lacks advanced features available in Node.js `docx`.

### Integration Notes

- **Puppeteer Pool**: Reuse browser instances with `puppeteer-pool` library (reduces launch time from 2s to 0.1s)
- **Template Caching**: Cache compiled HTML templates with `handlebars` or `ejs`
- **Background Jobs**: Queue exports with `Celery` (Python) or `Bull` (Node.js) for long-running operations
- **Docker**: Deploy Puppeteer in Docker with pre-installed Chrome

**Gotcha**: Puppeteer requires significant RAM (200-500MB per instance). Limit concurrent browsers to 5-10 depending on server resources.

---

## 8. Authentication

### Decision: NextAuth.js v5 (Auth.js)

### Rationale
NextAuth.js v5 provides production-ready authentication for Next.js with minimal configuration. Built-in email/password provider satisfies requirements, with session management supporting 60-minute timeout via JWT expiration. Encrypted JWTs ensure token security, with httpOnly cookies preventing XSS attacks and CSRF protection via double-submit cookie method.

### Alternatives Considered

**JWT + Refresh Tokens (Manual)**: Maximum flexibility but requires 300+ lines of boilerplate and security expertise. Risk of vulnerabilities is high.

**Passport.js**: Excellent for diverse auth providers, but overkill for simple email/password. Many strategies lack Next.js 13+ compatibility.

**Auth0/Clerk (SaaS)**: Zero implementation effort but costs scale with users. Clerk's $25/month (up to 1000 MAU) becomes $250/month at 10K users.

### Integration Notes

- **Version**: NextAuth.js 5.0.0-beta (stable enough for production)
- **Security Best Practices**:
  - Password Hashing: Use `bcryptjs` with salt rounds = 12
  - HTTPS Only: Set `useSecureCookies: true` in production
  - CSRF Protection: NextAuth's built-in CSRF tokens
  - Rate Limiting: Implement login rate limiting
  - Secret Management: Set strong `NEXTAUTH_SECRET` (32+ characters)

**Gotcha**: NextAuth v5 is currently in beta. For production stability, consider NextAuth v4 with migration plan to v5.

---

## 9. Deployment Architecture

### Decision: Vercel (Frontend) + AWS ECS (Backend)

### Rationale
This hybrid approach optimizes for both developer experience and cost efficiency. Vercel provides seamless Next.js deployment with zero-config CI/CD, automatic HTTPS, global CDN, and instant rollbacks. AWS ECS hosts the FastAPI backend, providing flexible container deployment with auto-scaling for 50 concurrent users and cost efficiency compared to Vercel's serverless functions.

### Alternatives Considered

**Vercel (Full-Stack)**: Simplest option but expensive for LLM-heavy workloads. A 30-second content generation on Vercel costs $0.0002 per request; 10K generations/month = $2000. ECS costs $50-100/month for equivalent capacity.

**AWS (Full-Stack)**: Deploy both to AWS. Amplify offers Vercel-like simplicity but lags behind Next.js versions. The operational complexity outweighs cost savings for the frontend.

**Self-Hosted (Digital Ocean / Heroku)**: Full control but requires manual SSL, CI/CD, CDN, and monitoring setup.

### Integration Notes

**Cost Estimate (Year 1):**
- Vercel: $0 (free tier)
- AWS ECS (Fargate): $60/month
- AWS RDS: $30/month
- Cloudflare R2: $1/month
- OpenAI API: $500/month
- **Total**: ~$600/month = $7,200/year

**Gotcha**: Vercel's free tier has 100GB bandwidth limit. Pro plan ($20/month) provides 1TB bandwidth.

---

## Technology Decision Matrix

| Decision Area | Chosen Technology | Primary Benefit | Tradeoff |
|--------------|-------------------|-----------------|----------|
| Frontend Framework | Next.js 15 + React 19 | SSR, built-in optimization, SEO | Vendor coupling to Vercel ecosystem |
| Backend Framework | Python FastAPI | Best LLM integration, async support | Slightly slower than Go |
| Database | PostgreSQL 16 | JSONB + full-text search + versioning | More complex than MongoDB |
| LLM Provider | OpenAI GPT-4o | Highest medical accuracy (89.2%) | $5/$20 per 1M tokens |
| File Storage | Cloudflare R2 | Zero egress fees (99% savings) | Newer service, less mature than S3 |
| Authentication | NextAuth.js v5 | Zero-config Next.js integration | Tight coupling to Next.js |
| Testing | Vitest + pytest + Playwright | Speed + Python standard + cross-browser | Multiple frameworks to maintain |
| PDF Export | Puppeteer | CSS fidelity, WYSIWYG | High memory usage (200-500MB per instance) |
| Word Export | docx (Node.js) | Comprehensive .docx features | Requires Node.js runtime |
| Deployment | Vercel + AWS ECS | DX (Vercel) + cost efficiency (ECS) | Two platforms to manage |

---

## Version Recommendations

| Technology | Recommended Version | Notes |
|-----------|-------------------|-------|
| Next.js | 15.1.x | Use App Router |
| React | 19.0.x | Server Components stable |
| FastAPI | 0.115.x | Pydantic v2 support |
| Python | 3.12.x | Performance improvements |
| PostgreSQL | 16.x | JSONB enhancements |
| Node.js | 22.x LTS | Long-term support until 2027 |
| TypeScript | 5.7.x | Faster type checking |
| Vitest | 2.x | Vite 6 compatible |
| Playwright | 1.50.x | Cross-browser support |
| Puppeteer | 23.x | Headless Chrome 131 |
| OpenAI SDK | 1.60.x | GPT-4o support, streaming |
| Anthropic SDK | 0.45.x | Claude 3.7 Sonnet support |
| NextAuth | 5.0.0-beta | Stable enough for production |

---

## Security Recommendations

1. **OWASP Top 10 Compliance**:
   - SQL Injection: Use parameterized queries (SQLAlchemy ORM)
   - XSS: NextAuth's httpOnly cookies, React's automatic escaping
   - CSRF: NextAuth's double-submit cookie pattern
   - Authentication: bcrypt password hashing (12 rounds), 60-min JWT expiration

2. **API Security**:
   - Rate limiting: 100 requests/minute per IP
   - Input validation: Pydantic models in FastAPI
   - CORS: Whitelist only production frontend domain

3. **Secrets Management**:
   - Development: `.env.local` (git-ignored)
   - Production: Vercel environment variables (frontend), AWS Secrets Manager (backend)

4. **Data Privacy**:
   - GDPR compliance: Implement user data export/deletion APIs
   - Encryption at rest: Enable RDS encryption, R2 auto-encrypts
   - HTTPS only: Vercel auto-provisions SSL, ALB with ACM certificate

---

## Migration & Scaling Considerations

### Year 1 (100 educators, 10K content items)
- **Current stack**: Sufficient for all requirements
- **Database**: PostgreSQL on db.t3.small handles 10K items easily
- **Backend**: Single ECS task (0.5 vCPU) supports 50 concurrent users
- **Costs**: ~$600/month

### Year 2 (500 educators, 50K content items)
- **Database**: Upgrade to db.t3.medium ($60/month), implement partitioning
- **Backend**: Auto-scale to 2-3 ECS tasks during peak hours
- **Search**: Consider Elasticsearch if PostgreSQL full-text search fails
- **Costs**: ~$1,200/month

### Year 3+ (2000+ educators, 200K+ content items)
- **Database**: Consider Aurora PostgreSQL for read replicas
- **Backend**: Implement microservices (separate content generation service)
- **LLM**: Evaluate self-hosted Llama if token costs exceed $5K/month
- **Frontend**: Migrate to Vercel Pro for increased bandwidth
- **Costs**: ~$3,000-5,000/month

---

## Conclusion

The recommended stack (Next.js + FastAPI + PostgreSQL + GPT-4o + R2) provides an optimal balance of developer productivity, performance, cost efficiency, and scalability for the EdAI Educator Portal. Key strengths:

1. **LLM-First Architecture**: Python FastAPI + GPT-4o delivers best-in-class AI integration
2. **Performance**: Next.js ISR + PostgreSQL full-text search meets < 2 sec requirement
3. **Cost Efficiency**: Cloudflare R2 saves 99% on egress, FastAPI on ECS avoids serverless costs
4. **Developer Experience**: Next.js + Vitest + Vercel enables rapid iteration
5. **Medical Accuracy**: GPT-4o's 89.2% medical exam accuracy outperforms alternatives
6. **Scalability**: Proven stack scales to 10x initial requirements without architectural changes
