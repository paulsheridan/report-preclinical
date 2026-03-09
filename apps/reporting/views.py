import markdown
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.html import escape
from django.utils.safestring import mark_safe

from apps.accounts.services import get_active_organization_for_user
from apps.audit.services import record_event
from apps.generation.tasks import generate_section
from apps.provenance.models import Citation
from apps.qa.models import QAFinding
from apps.qa.tasks import run_qa_checks
from apps.schema_map.tasks import map_study_fields
from apps.studies.models import Study

from .models import ReportPackage, ReportSection
from .services import create_report_package
from .tasks import export_report_package


@login_required
def report_package_create(request, study_id):
    if request.method != "POST":
        return HttpResponseBadRequest("Only POST is supported.")
    organization = get_active_organization_for_user(request.user)
    study = get_object_or_404(Study, id=study_id, organization=organization)
    package = create_report_package(study, request.user)
    map_study_fields.delay(str(study.id))
    record_event(
        organization=organization,
        actor_user=request.user,
        action="report.package.created",
        entity_type="ReportPackage",
        entity_id=str(package.id),
        metadata={"study_id": str(study.id)},
    )
    return redirect("report-package-detail", report_package_id=package.id)


@login_required
def report_package_detail(request, report_package_id):
    organization = get_active_organization_for_user(request.user)
    report_package = get_object_or_404(
        ReportPackage.objects.select_related("study", "template_version"),
        id=report_package_id,
        organization=organization,
    )
    sections = report_package.sections.order_by("order_index")
    findings = report_package.qa_findings.select_related("report_section", "owner").order_by(
        "-created_at"
    )
    open_blockers = findings.filter(
        status__in=[QAFinding.Status.OPEN, QAFinding.Status.IN_PROGRESS],
        severity__in=[QAFinding.Severity.HIGH, QAFinding.Severity.BLOCKER],
    ).count()
    default_section = sections.first()
    return render(
        request,
        "reporting/report_package_detail.html",
        {
            "report_package": report_package,
            "sections": sections,
            "findings": findings,
            "open_blockers": open_blockers,
            "default_section": default_section,
        },
    )


@login_required
def report_section_generate(request, section_id):
    if request.method != "POST":
        return HttpResponseBadRequest("Only POST is supported.")
    organization = get_active_organization_for_user(request.user)
    section = get_object_or_404(
        ReportSection.objects.select_related("report_package"),
        id=section_id,
        organization=organization,
    )
    generate_section.delay(str(section.id))
    section.refresh_from_db()
    record_event(
        organization=organization,
        actor_user=request.user,
        action="report.section.generated",
        entity_type="ReportSection",
        entity_id=str(section.id),
        metadata={"report_package_id": str(section.report_package_id)},
    )
    return render(request, "reporting/partials/section_row.html", {"section": section})


@login_required
def report_section_fragment(request, section_id):
    organization = get_active_organization_for_user(request.user)
    section = get_object_or_404(ReportSection, id=section_id, organization=organization)
    return render(request, "reporting/partials/section_row.html", {"section": section})


@login_required
def report_section_pane(request, section_id):
    organization = get_active_organization_for_user(request.user)
    section = get_object_or_404(
        ReportSection.objects.select_related("report_package", "report_package__study"),
        id=section_id,
        organization=organization,
    )
    citations = (
        Citation.objects.filter(report_section=section).select_related("artifact").order_by("id")
    )
    rendered_content = mark_safe(
        markdown.markdown(escape(section.content_markdown), extensions=["extra"])
    )
    return render(
        request,
        "reporting/partials/section_pane.html",
        {
            "section": section,
            "citations": citations,
            "rendered_content": rendered_content,
        },
    )


@login_required
def report_package_run_qa(request, report_package_id):
    if request.method != "POST":
        return HttpResponseBadRequest("Only POST is supported.")
    organization = get_active_organization_for_user(request.user)
    report_package = get_object_or_404(
        ReportPackage, id=report_package_id, organization=organization
    )
    run_qa_checks.delay(str(report_package.id))
    record_event(
        organization=organization,
        actor_user=request.user,
        action="qa.checks.run",
        entity_type="ReportPackage",
        entity_id=str(report_package.id),
    )
    return redirect("report-package-detail", report_package_id=report_package.id)


@login_required
def qa_finding_resolve(request, finding_id):
    if request.method != "POST":
        return HttpResponseBadRequest("Only POST is supported.")
    organization = get_active_organization_for_user(request.user)
    finding = get_object_or_404(QAFinding, id=finding_id, organization=organization)
    finding.status = QAFinding.Status.RESOLVED
    finding.owner = request.user
    finding.resolved_at = timezone.now()
    finding.save(update_fields=["status", "owner", "resolved_at"])
    record_event(
        organization=organization,
        actor_user=request.user,
        action="qa.finding.resolved",
        entity_type="QAFinding",
        entity_id=str(finding.id),
        metadata={"report_package_id": str(finding.report_package_id)},
    )
    return redirect("report-package-detail", report_package_id=finding.report_package_id)


@login_required
def report_package_approve(request, report_package_id):
    if request.method != "POST":
        return HttpResponseBadRequest("Only POST is supported.")
    organization = get_active_organization_for_user(request.user)
    report_package = get_object_or_404(
        ReportPackage, id=report_package_id, organization=organization
    )
    blockers = QAFinding.objects.filter(
        report_package=report_package,
        status__in=[QAFinding.Status.OPEN, QAFinding.Status.IN_PROGRESS],
        severity__in=[QAFinding.Severity.HIGH, QAFinding.Severity.BLOCKER],
    ).exists()
    if blockers:
        return HttpResponseBadRequest("Resolve high/blocker QA findings before approval.")

    report_package.status = ReportPackage.Status.APPROVED
    report_package.approved_by = request.user
    report_package.approved_at = timezone.now()
    report_package.save(update_fields=["status", "approved_by", "approved_at"])
    record_event(
        organization=organization,
        actor_user=request.user,
        action="report.package.approved",
        entity_type="ReportPackage",
        entity_id=str(report_package.id),
    )
    return redirect("report-package-detail", report_package_id=report_package.id)


@login_required
def report_package_export(request, report_package_id):
    if request.method != "POST":
        return HttpResponseBadRequest("Only POST is supported.")
    organization = get_active_organization_for_user(request.user)
    report_package = get_object_or_404(
        ReportPackage, id=report_package_id, organization=organization
    )
    if report_package.status != ReportPackage.Status.APPROVED:
        return HttpResponseBadRequest("Report package must be approved before export.")

    export_report_package.delay(str(report_package.id))
    return redirect("report-package-detail", report_package_id=report_package.id)
