import uuid

from django.conf import settings
from django.db import models


class QAFinding(models.Model):
    class Severity(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        BLOCKER = "blocker", "Blocker"

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        IN_PROGRESS = "in_progress", "In progress"
        RESOLVED = "resolved", "Resolved"
        WAIVED = "waived", "Waived"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey("accounts.Organization", on_delete=models.CASCADE)
    report_package = models.ForeignKey(
        "reporting.ReportPackage",
        on_delete=models.CASCADE,
        related_name="qa_findings",
    )
    report_section = models.ForeignKey(
        "reporting.ReportSection",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    rule_key = models.CharField(max_length=128)
    severity = models.CharField(max_length=16, choices=Severity.choices)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.OPEN)
    title = models.CharField(max_length=255)
    detail = models.TextField(blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    resolved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["organization", "report_package", "status"]),
            models.Index(fields=["organization", "severity", "status"]),
        ]
