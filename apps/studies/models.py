import uuid

from django.db import models


class Study(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        READY_FOR_REPORT = "ready_for_report", "Ready for report"
        IN_REVIEW = "in_review", "In review"
        CLOSED = "closed", "Closed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey("accounts.Organization", on_delete=models.CASCADE)
    external_id = models.CharField(max_length=128)
    title = models.CharField(max_length=500)
    study_type = models.CharField(max_length=64)
    sponsor_name = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=32, choices=Status.choices, default=Status.ACTIVE)
    protocol_version = models.CharField(max_length=64, blank=True)
    due_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "external_id"], name="uniq_study_org_external"
            )
        ]
        indexes = [
            models.Index(fields=["organization", "status"]),
            models.Index(fields=["organization", "study_type"]),
            models.Index(fields=["organization", "due_date"]),
        ]

    def __str__(self) -> str:
        return f"{self.external_id} - {self.title}"
