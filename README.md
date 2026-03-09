# ReportForge Preclinical

Modular Django + HTMX + Celery platform for preclinical report operations.

This repository now includes Sprint 1-3 implementation, UI redesign, LLM provider integration,
prompt scaffolding, QA/approval workflow, DOCX export, and regression coverage.

## Included

- Multi-tenant foundations (`Organization`, membership roles)
- Study management (`Study`)
- Artifact upload and asynchronous parsing pipeline (`Artifact` + Celery task)
- Basic server-rendered views and HTMX-friendly endpoints
- Canonical field mapping task (`map_study_fields`)
- Report package and section models (`ReportPackage`, `ReportSection`)
- First-pass draft section generation with provenance citations
- QA finding workflow and approval gate
- DOCX export for approved report packages
- Audit event logging for key actions
- LLM provider abstraction (default ChatGPT with fallback/alternate provider)
- Prompt templates for section-draft workflow
- Professional lab software UI (left navigation, breadcrumbs, status badges, responsive layout)
- Seed data commands and demo workflow helpers

## Sprint status

- Sprint 1: tenancy, auth, studies, artifacts, async parsing, HTMX scaffolding
- Sprint 2: schema mapping, report packages/sections, generated drafts, citations pane
- Sprint 3: QA findings, approval gate, DOCX export, audit log

## Architecture modules

- `apps/accounts`: organizations, users, memberships
- `apps/studies`: study lifecycle and metadata
- `apps/artifacts`: upload, parse state, file metadata
- `apps/schema_map`: canonical fields and normalized study context
- `apps/reporting`: templates, packages, sections, export orchestration
- `apps/generation`: provider abstraction, prompts, generation runs
- `apps/provenance`: section-to-source citations
- `apps/qa`: findings and automated QA checks
- `apps/audit`: immutable event tracking for key workflow actions

## Development (uv)

Install dependencies and create `.venv`:

```bash
uv sync
```

Run migrations:

```bash
uv run python manage.py migrate
```

Create an admin user:

```bash
uv run python manage.py createsuperuser
```

Run the app:

```bash
uv run python manage.py runserver
```

Run all checks/tests:

```bash
make test-regression
```

Run Celery worker (when not using eager mode):

```bash
uv run celery -A reportforge worker -Q ingestion,mapping,generation,qa_checks,exports -l info
```

## Makefile shortcuts

```bash
make sync
make migrate
make runserver
make worker
make test
make test-regression
make seed-demo
make seed-sample
```

Create demo organization for local testing (after creating admin user):

```bash
make seed-demo
```

Create sample studies and artifacts:

```bash
make seed-sample
```

Run regression checks:

```bash
make test-regression
```

## LLM configuration

Default provider is ChatGPT via OpenAI.

```bash
export GENERATION_PROVIDER=openai
export OPENAI_API_KEY=your_key_here
export OPENAI_MODEL=gpt-4o-mini
```

Optional fallback provider (used when OpenAI key/config is missing):

```bash
export GENERATION_FALLBACK_PROVIDER=deterministic
```

Optional alternate provider using an OpenAI-compatible endpoint:

```bash
export GENERATION_PROVIDER=openai_compatible
export ALT_LLM_API_KEY=your_alt_key
export ALT_LLM_MODEL=your_model_name
export ALT_LLM_BASE_URL=https://your-endpoint/v1
```

Prompt template source:

- `apps/generation/prompts.py`
- `docs/prompt_strategy.md`

## Docs index

- `docs/session_changes.md` - full change log from this build session
- `docs/prompt_strategy.md` - prompt keys, design principles, iteration plan
- `docs/pitch_email.md` - long + short + design partner pitch drafts
