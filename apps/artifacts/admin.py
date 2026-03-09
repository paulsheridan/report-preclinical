from django.contrib import admin

from .models import Artifact


@admin.register(Artifact)
class ArtifactAdmin(admin.ModelAdmin):
    list_display = (
        "filename",
        "study",
        "artifact_type",
        "parse_status",
        "created_at",
    )
    list_filter = ("artifact_type", "parse_status")
    search_fields = ("filename", "content_hash", "study__external_id")
