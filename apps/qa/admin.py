from django.contrib import admin

from .models import QAFinding


@admin.register(QAFinding)
class QAFindingAdmin(admin.ModelAdmin):
    list_display = ("title", "severity", "status", "report_package", "created_at")
    list_filter = ("severity", "status")
