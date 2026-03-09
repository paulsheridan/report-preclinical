from django.contrib import admin

from .models import CanonicalField, FieldValue


@admin.register(CanonicalField)
class CanonicalFieldAdmin(admin.ModelAdmin):
    list_display = ("key", "label", "data_type", "required")
    search_fields = ("key", "label")


@admin.register(FieldValue)
class FieldValueAdmin(admin.ModelAdmin):
    list_display = ("study", "canonical_field", "confidence", "updated_at")
    list_filter = ("canonical_field",)
