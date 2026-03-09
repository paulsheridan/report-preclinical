from django.urls import path

from . import views

urlpatterns = [
    path(
        "studies/<uuid:study_id>/report-packages/new/",
        views.report_package_create,
        name="report-package-create",
    ),
    path(
        "report-packages/<uuid:report_package_id>/",
        views.report_package_detail,
        name="report-package-detail",
    ),
    path(
        "report-sections/<uuid:section_id>/generate/",
        views.report_section_generate,
        name="report-section-generate",
    ),
    path(
        "report-sections/<uuid:section_id>/fragment/",
        views.report_section_fragment,
        name="report-section-fragment",
    ),
    path(
        "report-sections/<uuid:section_id>/pane/",
        views.report_section_pane,
        name="report-section-pane",
    ),
    path(
        "report-packages/<uuid:report_package_id>/qa/run/",
        views.report_package_run_qa,
        name="report-package-run-qa",
    ),
    path(
        "qa-findings/<uuid:finding_id>/resolve/",
        views.qa_finding_resolve,
        name="qa-finding-resolve",
    ),
    path(
        "report-packages/<uuid:report_package_id>/approve/",
        views.report_package_approve,
        name="report-package-approve",
    ),
    path(
        "report-packages/<uuid:report_package_id>/export/",
        views.report_package_export,
        name="report-package-export",
    ),
]
