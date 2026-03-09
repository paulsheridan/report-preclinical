from celery import shared_task

from apps.artifacts.models import Artifact
from apps.studies.models import Study

from .models import CanonicalField, FieldValue


def _upsert_field(study, field_key: str, label: str, data_type: str, value, confidence=1.0):
    canonical_field, _ = CanonicalField.objects.get_or_create(
        key=field_key,
        defaults={"label": label, "data_type": data_type, "required": False},
    )
    FieldValue.objects.update_or_create(
        organization=study.organization,
        study=study,
        canonical_field=canonical_field,
        defaults={
            "value_json": {"value": value},
            "confidence": confidence,
            "source_locator": "study.metadata",
        },
    )


@shared_task
def map_study_fields(study_id: str) -> None:
    study = Study.objects.select_related("organization").get(id=study_id)
    _upsert_field(study, "study.external_id", "Study External ID", "string", study.external_id)
    _upsert_field(study, "study.title", "Study Title", "string", study.title)
    _upsert_field(study, "study.type", "Study Type", "string", study.study_type)
    _upsert_field(study, "study.sponsor", "Sponsor", "string", study.sponsor_name or "Unknown")

    first_ready_artifact = (
        Artifact.objects.filter(study=study, parse_status=Artifact.ParseStatus.READY)
        .exclude(parsed_text="")
        .order_by("created_at")
        .first()
    )
    if first_ready_artifact:
        summary = first_ready_artifact.parsed_text[:600]
        canonical_field, _ = CanonicalField.objects.get_or_create(
            key="study.source_summary",
            defaults={"label": "Source Summary", "data_type": "string", "required": False},
        )
        FieldValue.objects.update_or_create(
            organization=study.organization,
            study=study,
            canonical_field=canonical_field,
            defaults={
                "value_json": {"value": summary},
                "confidence": 0.7,
                "source_artifact": first_ready_artifact,
                "source_locator": "artifact.parsed_text[0:600]",
            },
        )
