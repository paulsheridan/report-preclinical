import time

from celery import shared_task
from django.conf import settings

from apps.artifacts.models import Artifact
from apps.provenance.models import Citation
from apps.reporting.models import ReportSection
from apps.schema_map.models import FieldValue

from .models import GenerationRun
from .prompts import build_section_draft_prompt
from .providers.base import ProviderConfigurationError
from .providers.factory import get_provider


@shared_task
def generate_section(section_id: str) -> None:
    start = time.perf_counter()
    section = ReportSection.objects.select_related(
        "organization", "report_package", "report_package__study"
    ).get(id=section_id)
    study = section.report_package.study

    fields = FieldValue.objects.filter(study=study).select_related("canonical_field")
    artifacts = Artifact.objects.filter(
        study=study, parse_status=Artifact.ParseStatus.READY
    ).order_by("created_at")[:3]

    study_context = []
    for field in fields:
        value = field.value_json.get("value")
        study_context.append(f"- {field.canonical_field.label}: {value}")

    source_highlights = []
    for artifact in artifacts:
        snippet = (artifact.parsed_text or "").strip().replace("\n", " ")[:220]
        if snippet:
            source_highlights.append(f"- {artifact.filename}: {snippet}")

    prompt = build_section_draft_prompt(
        section_title=section.title,
        study_context=study_context,
        source_highlights=source_highlights,
    )

    provider_name = settings.GENERATION_PROVIDER
    try:
        provider = get_provider(provider_name)
        output = provider.generate_section(prompt)
    except ProviderConfigurationError:
        fallback_name = settings.GENERATION_FALLBACK_PROVIDER
        provider = get_provider(fallback_name)
        output = provider.generate_section(prompt)
        provider_name = fallback_name

    section.content_markdown = output.content
    section.status = ReportSection.Status.GENERATED
    section.content_version += 1
    section.save(update_fields=["content_markdown", "status", "content_version", "updated_at"])

    duration_ms = int((time.perf_counter() - start) * 1000)
    run = GenerationRun.objects.create(
        organization=section.organization,
        run_type=GenerationRun.RunType.SECTION,
        target_entity_type="ReportSection",
        target_entity_id=section.id,
        prompt_key=prompt.prompt_key,
        prompt_version=prompt.prompt_version,
        model_name=output.model_name,
        input_payload={
            "provider": provider_name,
            "section_key": section.section_key,
            "study_id": str(study.id),
            "study_context": study_context,
            "source_highlights": source_highlights,
        },
        output_payload={"content_preview": output.content[:500]},
        confidence=output.confidence,
        latency_ms=duration_ms,
        token_usage_json=output.token_usage,
    )

    Citation.objects.filter(report_section=section).delete()
    for artifact in artifacts:
        Citation.objects.create(
            organization=section.organization,
            report_section=section,
            generation_run=run,
            output_anchor=f"section:{section.section_key}",
            artifact=artifact,
            source_locator="parsed_text",
            excerpt=(artifact.parsed_text or "")[:300],
        )
