from celery import shared_task

from .models import Artifact
from .services import UnsupportedArtifactTypeError, extract_text_from_uploaded_file


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=True, max_retries=3)
def process_artifact(self, artifact_id: str) -> None:
    artifact = Artifact.objects.get(id=artifact_id)
    artifact.parse_status = Artifact.ParseStatus.PROCESSING
    artifact.parse_error = ""
    artifact.save(update_fields=["parse_status", "parse_error"])

    try:
        artifact.file.open("rb")
        text = extract_text_from_uploaded_file(artifact.file, artifact.mime_type)
        artifact.parsed_text = text
        artifact.parse_status = Artifact.ParseStatus.READY
        artifact.save(update_fields=["parsed_text", "parse_status"])
    except UnsupportedArtifactTypeError as exc:
        artifact.parse_status = Artifact.ParseStatus.FAILED
        artifact.parse_error = str(exc)
        artifact.save(update_fields=["parse_status", "parse_error"])
    finally:
        artifact.file.close()
