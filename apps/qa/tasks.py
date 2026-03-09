from celery import shared_task

from apps.provenance.models import Citation
from apps.reporting.models import ReportPackage, ReportSection

from .models import QAFinding


@shared_task
def run_qa_checks(report_package_id: str) -> None:
    report_package = ReportPackage.objects.get(id=report_package_id)

    QAFinding.objects.filter(
        report_package=report_package,
        status=QAFinding.Status.OPEN,
        rule_key__startswith="auto.",
    ).delete()

    sections = report_package.sections.all().order_by("order_index")
    if not sections.exists():
        QAFinding.objects.create(
            organization=report_package.organization,
            report_package=report_package,
            rule_key="auto.package.no_sections",
            severity=QAFinding.Severity.BLOCKER,
            title="Report package has no sections",
            detail="Create report sections before QA review.",
        )
        return

    for section in sections:
        if section.status == ReportSection.Status.PENDING:
            QAFinding.objects.create(
                organization=report_package.organization,
                report_package=report_package,
                report_section=section,
                rule_key="auto.section.pending",
                severity=QAFinding.Severity.HIGH,
                title=f"Section '{section.title}' is still pending",
                detail="Generate and review this section before approval.",
            )
            continue

        if not section.content_markdown.strip():
            QAFinding.objects.create(
                organization=report_package.organization,
                report_package=report_package,
                report_section=section,
                rule_key="auto.section.empty_content",
                severity=QAFinding.Severity.BLOCKER,
                title=f"Section '{section.title}' has no content",
                detail="Generated output is empty.",
            )

        citations_count = Citation.objects.filter(report_section=section).count()
        if citations_count == 0:
            QAFinding.objects.create(
                organization=report_package.organization,
                report_package=report_package,
                report_section=section,
                rule_key="auto.section.no_citations",
                severity=QAFinding.Severity.HIGH,
                title=f"Section '{section.title}' has no citations",
                detail="At least one citation is required for traceability.",
            )
