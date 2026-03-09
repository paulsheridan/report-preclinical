import uuid

from django.db import models


class Citation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey("accounts.Organization", on_delete=models.CASCADE)
    report_section = models.ForeignKey("reporting.ReportSection", on_delete=models.CASCADE)
    generation_run = models.ForeignKey("generation.GenerationRun", on_delete=models.CASCADE)
    output_anchor = models.CharField(max_length=255)
    artifact = models.ForeignKey("artifacts.Artifact", on_delete=models.PROTECT)
    source_locator = models.CharField(max_length=255)
    excerpt = models.TextField(blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["organization", "report_section"]),
            models.Index(fields=["artifact"]),
        ]
