import uuid

from django.db import models


class GenerationRun(models.Model):
    class RunType(models.TextChoices):
        SECTION = "section", "Section"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey("accounts.Organization", on_delete=models.CASCADE)
    run_type = models.CharField(max_length=32, choices=RunType.choices)
    target_entity_type = models.CharField(max_length=64)
    target_entity_id = models.UUIDField()
    prompt_key = models.CharField(max_length=128)
    prompt_version = models.PositiveIntegerField(default=1)
    model_name = models.CharField(max_length=128, default="deterministic-v1")
    input_payload = models.JSONField(default=dict)
    output_payload = models.JSONField(default=dict)
    confidence = models.DecimalField(max_digits=5, decimal_places=4, default=0)
    latency_ms = models.IntegerField(default=0)
    token_usage_json = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["organization", "run_type"]),
            models.Index(fields=["target_entity_type", "target_entity_id"]),
            models.Index(fields=["created_at"]),
        ]
