from apps.reporting.models import ReportPackage, ReportSection, ReportTemplateVersion


DEFAULT_TEMPLATE_NAME = "preclinical-v1"
DEFAULT_TEMPLATE_DEFINITION = {
    "sections": [
        {"key": "executive_summary", "title": "Executive Summary"},
        {"key": "study_design", "title": "Study Design"},
        {"key": "results_overview", "title": "Results Overview"},
    ]
}


def get_or_create_default_template(organization):
    template, _ = ReportTemplateVersion.objects.get_or_create(
        organization=organization,
        name=DEFAULT_TEMPLATE_NAME,
        version=1,
        defaults={"definition_json": DEFAULT_TEMPLATE_DEFINITION, "is_active": True},
    )
    return template


def create_report_package(study, created_by):
    template = get_or_create_default_template(study.organization)
    report_package = ReportPackage.objects.create(
        organization=study.organization,
        study=study,
        template_version=template,
        created_by=created_by,
    )

    for idx, section in enumerate(template.definition_json.get("sections", []), start=1):
        ReportSection.objects.create(
            organization=study.organization,
            report_package=report_package,
            section_key=section["key"],
            title=section["title"],
            order_index=idx,
        )

    return report_package
