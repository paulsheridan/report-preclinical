from io import BytesIO

from celery import shared_task
from django.core.files.base import ContentFile
from django.utils import timezone
from docx import Document

from apps.audit.services import record_event

from .models import ReportPackage


@shared_task
def export_report_package(report_package_id: str) -> None:
    report_package = ReportPackage.objects.select_related("study").get(id=report_package_id)
    if report_package.status != ReportPackage.Status.APPROVED:
        return

    document = Document()
    document.add_heading(
        f"{report_package.study.external_id} - {report_package.study.title}",
        level=1,
    )
    document.add_paragraph(f"Template: {report_package.template_version.name}")
    document.add_paragraph(f"Exported at: {timezone.now().isoformat()}")

    for section in report_package.sections.order_by("order_index"):
        document.add_heading(section.title, level=2)
        for line in section.content_markdown.splitlines() or [""]:
            if line.strip():
                document.add_paragraph(line)

    output = BytesIO()
    document.save(output)
    filename = f"{report_package.study.external_id.lower()}_report_package.docx"
    report_package.exported_file.save(filename, ContentFile(output.getvalue()), save=False)
    report_package.exported_at = timezone.now()
    report_package.status = ReportPackage.Status.EXPORTED
    report_package.save(update_fields=["exported_file", "exported_at", "status"])

    record_event(
        organization=report_package.organization,
        actor_user=report_package.approved_by,
        action="report.exported",
        entity_type="ReportPackage",
        entity_id=str(report_package.id),
        metadata={"filename": report_package.exported_file.name},
    )
