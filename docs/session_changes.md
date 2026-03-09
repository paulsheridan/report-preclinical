# Session Change Log

This file summarizes all major work completed during this build session.

## 1) Project bootstrap and foundations

- Created project directory: `reportforge-preclinical`
- Built Django project scaffold manually (initial environment had no Django preinstalled)
- Added split settings (`base/local/prod`) and Celery bootstrap
- Established app layout for modular monolith architecture

## 2) Sprint 1 implementation

- Added tenancy and identity models:
  - `Organization`, `User` (UUID), `Membership`
- Added study workflow:
  - `Study` model, list/create/detail pages
- Added artifact ingestion:
  - `Artifact` model with hashing + parse status lifecycle
  - Upload endpoint + HTMX partial updates
  - Celery parsing task (`process_artifact`)
- Added seed command for studies/artifacts:
  - `seed_sample_data`
- Added initial Makefile targets and local developer workflow

## 3) Tooling migration to uv

- Switched install/run workflow from pip to uv
- Added/used `uv.lock`
- Updated docs and Makefile to standardize on `uv run ...`

## 4) Regression and automation

- Added automated regression script:
  - `scripts/regression_test.sh`
- Added Make targets:
  - `make test`, `make test-regression`
- Added test coverage for studies, artifacts, and reporting workflows

## 5) Sprint 2 implementation

- Added canonical mapping layer:
  - `CanonicalField`, `FieldValue`
  - `map_study_fields` task
- Added report generation domain:
  - `ReportTemplateVersion`, `ReportPackage`, `ReportSection`
- Added generation tracking:
  - `GenerationRun`
- Added provenance tracking:
  - `Citation`
- Added report package UI and section generation actions
- Added read-only section content + citations pane (HTMX)
- Added markdown rendering for generated section content

## 6) Sprint 3 implementation

- Added QA workflow:
  - `QAFinding` model
  - `run_qa_checks` task
- Added approval gate:
  - blocks approval with open high/blocker findings
- Added export workflow:
  - DOCX export task for approved packages
  - package export fields (`exported_file`, `exported_at`)
- Added audit log:
  - `AuditEvent` model
  - service utility and action hooks in workflow views
- Expanded regression tests to cover approve/export and QA gating behavior

## 7) UI redesign to professional lab software style

- Reworked visual system and typography in base template
- Added polished topbar and professional color palette
- Added persistent left-side navigation
- Added breadcrumb framework and page-specific breadcrumbs
- Improved status readability with badges and action group styling
- Updated studies, artifacts, reporting, and login views for cleaner layout

## 8) LLM integration and prompt scaffolding

- Added provider abstraction in generation module
- Default provider set to ChatGPT via OpenAI (`GENERATION_PROVIDER=openai`)
- Added alternate OpenAI-compatible provider path
- Added deterministic fallback provider for missing/incomplete config
- Added prompt package and v1 section prompt template:
  - `section.draft.default` in `apps/generation/prompts.py`
- Updated generation task to:
  - build prompt from study context and source highlights
  - call configured provider
  - persist provider/model metadata in `GenerationRun`

## 9) Documentation deliverables

- Updated `README.md` with current architecture, sprint status, uv usage, LLM config, docs index
- Added pitch drafts:
  - `docs/pitch_email.md`
- Added prompt strategy and next prompt roadmap:
  - `docs/prompt_strategy.md`

## 10) Current known constraints

- Parser adapters for PDF/DOCX scientific extraction are still placeholder-level for production depth
- LLM output is human-reviewed; no autonomous finalization path
- Multi-organization switcher UI is still minimal (active membership model is in place)
