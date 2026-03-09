from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import Membership, Organization, User
from apps.audit.models import AuditEvent
from apps.artifacts.models import Artifact
from apps.generation.models import GenerationRun
from apps.provenance.models import Citation
from apps.reporting.models import ReportPackage, ReportSection
from apps.qa.models import QAFinding
from apps.schema_map.models import FieldValue
from apps.studies.models import Study


class ReportingWorkflowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="tester", password="TestPass!123")
        self.organization = Organization.objects.create(name="Demo CRO", slug="demo-cro")
        Membership.objects.create(
            organization=self.organization,
            user=self.user,
            role=Membership.Role.ADMIN,
            is_active=True,
        )
        self.study = Study.objects.create(
            organization=self.organization,
            external_id="TOX-200",
            title="Generated Report Study",
            study_type="tox",
            sponsor_name="Northstar",
        )
        self.client.login(username="tester", password="TestPass!123")
        payload = SimpleUploadedFile(
            "protocol.txt", b"Protocol text for sprint 2 test.", content_type="text/plain"
        )
        self.client.post(
            reverse("artifact-upload", kwargs={"study_id": self.study.id}),
            {"artifact_type": Artifact.ArtifactType.PROTOCOL, "file": payload},
        )

    def test_create_report_package_creates_sections_and_mapped_fields(self):
        response = self.client.post(
            reverse("report-package-create", kwargs={"study_id": self.study.id})
        )
        self.assertEqual(response.status_code, 302)

        package = ReportPackage.objects.get(study=self.study)
        self.assertEqual(package.sections.count(), 3)
        self.assertGreater(FieldValue.objects.filter(study=self.study).count(), 0)

    def test_generate_section_creates_generation_run_and_citations(self):
        self.client.post(reverse("report-package-create", kwargs={"study_id": self.study.id}))
        section = ReportSection.objects.filter(report_package__study=self.study).first()

        response = self.client.post(
            reverse("report-section-generate", kwargs={"section_id": section.id})
        )
        self.assertEqual(response.status_code, 200)

        section.refresh_from_db()
        self.assertEqual(section.status, ReportSection.Status.GENERATED)
        self.assertIn("Draft interpretation", section.content_markdown)
        self.assertEqual(GenerationRun.objects.filter(target_entity_id=section.id).count(), 1)
        run = GenerationRun.objects.get(target_entity_id=section.id)
        self.assertIn(
            run.input_payload.get("provider"), {"openai", "deterministic", "openai_compatible"}
        )
        self.assertGreater(Citation.objects.filter(report_section=section).count(), 0)

    def test_section_pane_shows_content_and_citations(self):
        self.client.post(reverse("report-package-create", kwargs={"study_id": self.study.id}))
        section = ReportSection.objects.filter(report_package__study=self.study).first()
        self.client.post(reverse("report-section-generate", kwargs={"section_id": section.id}))

        response = self.client.get(
            reverse("report-section-pane", kwargs={"section_id": section.id})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Generated output")
        self.assertContains(response, "Citations")
        self.assertContains(response, "protocol.txt")

    def test_approve_blocked_when_open_high_findings_exist(self):
        self.client.post(reverse("report-package-create", kwargs={"study_id": self.study.id}))
        package = ReportPackage.objects.get(study=self.study)

        self.client.post(reverse("report-package-run-qa", kwargs={"report_package_id": package.id}))
        self.assertGreater(QAFinding.objects.filter(report_package=package).count(), 0)

        approve_response = self.client.post(
            reverse("report-package-approve", kwargs={"report_package_id": package.id})
        )
        self.assertEqual(approve_response.status_code, 400)

    def test_can_approve_and_export_after_sections_generated_and_findings_resolved(self):
        self.client.post(reverse("report-package-create", kwargs={"study_id": self.study.id}))
        package = ReportPackage.objects.get(study=self.study)
        sections = ReportSection.objects.filter(report_package=package)
        for section in sections:
            self.client.post(reverse("report-section-generate", kwargs={"section_id": section.id}))

        self.client.post(reverse("report-package-run-qa", kwargs={"report_package_id": package.id}))
        self.assertEqual(QAFinding.objects.filter(report_package=package).count(), 0)

        approve_response = self.client.post(
            reverse("report-package-approve", kwargs={"report_package_id": package.id})
        )
        self.assertEqual(approve_response.status_code, 302)

        package.refresh_from_db()
        self.assertEqual(package.status, ReportPackage.Status.APPROVED)

        export_response = self.client.post(
            reverse("report-package-export", kwargs={"report_package_id": package.id})
        )
        self.assertEqual(export_response.status_code, 302)

        package.refresh_from_db()
        self.assertEqual(package.status, ReportPackage.Status.EXPORTED)
        self.assertTrue(bool(package.exported_file))
        self.assertTrue(
            AuditEvent.objects.filter(
                action="report.exported", entity_type="ReportPackage", entity_id=str(package.id)
            ).exists()
        )
