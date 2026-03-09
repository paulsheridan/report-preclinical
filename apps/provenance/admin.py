from django.contrib import admin

from .models import Citation


@admin.register(Citation)
class CitationAdmin(admin.ModelAdmin):
    list_display = ("report_section", "artifact", "source_locator")
