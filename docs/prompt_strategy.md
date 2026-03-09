# Prompt Strategy (v1)

This document captures the first prompt set for ReportForge Preclinical and how to iterate it with design partners.

## Implemented prompt

- `section.draft.default` (v1)
- Source: `apps/generation/prompts.py`
- Goal: create conservative, review-ready markdown for a report section using mapped study fields and artifact highlights.

## Prompt design principles

- Use compliance-friendly, neutral scientific tone.
- Avoid unsupported claims.
- Explicitly mention uncertainty when evidence is incomplete.
- Keep output structured for downstream QA and export.
- Include lightweight source tags (`[source: filename]`) to aid review.

## Next prompt set (planned)

1. `section.rewrite.qa_feedback` (v1)
   - Input: section draft + unresolved QA findings
   - Output: revised section draft with issue coverage summary

2. `deviation.summary` (v1)
   - Input: deviation logs + context
   - Output: concise deviation narrative + potential impact language

3. `executive.summary.package` (v1)
   - Input: all section drafts + key findings
   - Output: high-level executive summary for sponsor-facing package

4. `qa.precheck.traceability` (v1)
   - Input: section content + citation map
   - Output: potential traceability gaps to seed QA findings

## Iteration loop with design partners

For each prompt key/version:

- collect 10-20 real examples per study type
- score on factuality, tone, format fit, and edit distance from final
- revise instructions and context formatting
- release next prompt version
- compare first-pass acceptance and QA rework metrics
