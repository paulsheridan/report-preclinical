import hashlib
import mimetypes
import uuid

from django.conf import settings
from django.db import models


class Artifact(models.Model):
    class ArtifactType(models.TextChoices):
        PROTOCOL = "protocol", "Protocol"
        AMENDMENT = "amendment", "Amendment"
        DATA_EXPORT = "data_export", "Data export"
        DEVIATION_LOG = "deviation_log", "Deviation log"
        TEMPLATE = "template", "Template"
        OTHER = "other", "Other"

    class ParseStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        READY = "ready", "Ready"
        FAILED = "failed", "Failed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey("accounts.Organization", on_delete=models.CASCADE)
    study = models.ForeignKey("studies.Study", on_delete=models.CASCADE, related_name="artifacts")
    artifact_type = models.CharField(max_length=32, choices=ArtifactType.choices)
    version = models.PositiveIntegerField(default=1)
    file = models.FileField(upload_to="artifacts/%Y/%m/")
    filename = models.CharField(max_length=255)
    content_hash = models.CharField(max_length=64)
    mime_type = models.CharField(max_length=120, blank=True)
    parse_status = models.CharField(
        max_length=32, choices=ParseStatus.choices, default=ParseStatus.PENDING
    )
    parsed_text = models.TextField(blank=True)
    parse_error = models.TextField(blank=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "study", "content_hash"],
                name="uniq_artifact_hash_per_study",
            )
        ]
        indexes = [
            models.Index(fields=["organization", "study", "artifact_type"]),
            models.Index(fields=["organization", "parse_status"]),
            models.Index(fields=["created_at"]),
        ]

    def set_file_metadata(self) -> None:
        self.filename = self.file.name.split("/")[-1]
        mime = getattr(self.file.file, "content_type", "")
        guessed = mimetypes.guess_type(self.filename)[0] or ""
        self.mime_type = mime or guessed or self.mime_type

    def compute_content_hash(self) -> None:
        hasher = hashlib.sha256()
        self.file.seek(0)
        for chunk in self.file.chunks():
            hasher.update(chunk)
        self.file.seek(0)
        self.content_hash = hasher.hexdigest()

    def save(self, *args, **kwargs):
        if self.file and not self.content_hash:
            self.compute_content_hash()
        if self.file and not self.filename:
            self.set_file_metadata()
        return super().save(*args, **kwargs)
