from django.contrib import admin

from .models import ReportPackage, ReportSection, ReportTemplateVersion


@admin.register(ReportTemplateVersion)
class ReportTemplateVersionAdmin(admin.ModelAdmin):
    list_display = ("name", "version", "is_active", "created_at")


@admin.register(ReportPackage)
class ReportPackageAdmin(admin.ModelAdmin):
    list_display = ("study", "status", "created_at")
    list_filter = ("status",)


@admin.register(ReportSection)
class ReportSectionAdmin(admin.ModelAdmin):
    list_display = ("report_package", "section_key", "status", "updated_at")
    list_filter = ("status",)
