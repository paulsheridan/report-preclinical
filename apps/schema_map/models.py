import uuid

from django.db import models


class CanonicalField(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    key = models.CharField(max_length=128, unique=True)
    label = models.CharField(max_length=255)
    data_type = models.CharField(max_length=32)
    required = models.BooleanField(default=False)

    def __str__(self) -> str:
        return self.key


class FieldValue(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey("accounts.Organization", on_delete=models.CASCADE)
    study = models.ForeignKey("studies.Study", on_delete=models.CASCADE)
    canonical_field = models.ForeignKey(CanonicalField, on_delete=models.PROTECT)
    value_json = models.JSONField()
    confidence = models.DecimalField(max_digits=5, decimal_places=4, default=0)
    source_artifact = models.ForeignKey("artifacts.Artifact", on_delete=models.SET_NULL, null=True)
    source_locator = models.CharField(max_length=255, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "study", "canonical_field"],
                name="uniq_field_value_per_study",
            ),
        ]
        indexes = [
            models.Index(fields=["organization", "study"]),
            models.Index(fields=["canonical_field"]),
        ]
