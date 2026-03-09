import uuid

from django.conf import settings
from django.db import models


class ReportTemplateVersion(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey("accounts.Organization", on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    version = models.PositiveIntegerField(default=1)
    definition_json = models.JSONField(default=dict)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "name", "version"], name="uniq_template_version"
            )
        ]
        indexes = [models.Index(fields=["organization", "is_active"])]


class ReportPackage(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        IN_REVIEW = "in_review", "In review"
        APPROVED = "approved", "Approved"
        EXPORTED = "exported", "Exported"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey("accounts.Organization", on_delete=models.CASCADE)
    study = models.ForeignKey(
        "studies.Study", on_delete=models.CASCADE, related_name="report_packages"
    )
    template_version = models.ForeignKey(ReportTemplateVersion, on_delete=models.PROTECT)
    status = models.CharField(max_length=32, choices=Status.choices, default=Status.DRAFT)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    exported_file = models.FileField(upload_to="exports/%Y/%m/", blank=True)
    exported_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["organization", "study"]),
            models.Index(fields=["organization", "status"]),
        ]


class ReportSection(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        GENERATED = "generated", "Generated"
        NEEDS_REVIEW = "needs_review", "Needs review"
        APPROVED = "approved", "Approved"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey("accounts.Organization", on_delete=models.CASCADE)
    report_package = models.ForeignKey(
        ReportPackage, on_delete=models.CASCADE, related_name="sections"
    )
    section_key = models.CharField(max_length=128)
    title = models.CharField(max_length=255)
    order_index = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=32, choices=Status.choices, default=Status.PENDING)
    content_markdown = models.TextField(blank=True)
    content_version = models.PositiveIntegerField(default=1)
    locked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    locked_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "report_package", "section_key"],
                name="uniq_section_in_package",
            ),
        ]
        indexes = [
            models.Index(fields=["organization", "report_package", "order_index"]),
            models.Index(fields=["organization", "status"]),
        ]
