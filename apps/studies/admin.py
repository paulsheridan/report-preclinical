from django.contrib import admin

from .models import Study


@admin.register(Study)
class StudyAdmin(admin.ModelAdmin):
    list_display = (
        "external_id",
        "title",
        "study_type",
        "status",
        "due_date",
        "created_at",
    )
    list_filter = ("study_type", "status")
    search_fields = ("external_id", "title", "sponsor_name")
