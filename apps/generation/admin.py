from django.contrib import admin

from .models import GenerationRun


@admin.register(GenerationRun)
class GenerationRunAdmin(admin.ModelAdmin):
    list_display = ("run_type", "target_entity_type", "model_name", "confidence", "created_at")
    list_filter = ("run_type", "model_name")
