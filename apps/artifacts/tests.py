from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import Membership, Organization, User
from apps.artifacts.models import Artifact
from apps.studies.models import Study


class ArtifactWorkflowTests(TestCase):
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
            external_id="TOX-100",
            title="Test Study",
            study_type="tox",
        )
        self.client.login(username="tester", password="TestPass!123")

    def test_upload_txt_artifact_transitions_to_ready(self):
        payload = SimpleUploadedFile("protocol.txt", b"Line 1\nLine 2\n", content_type="text/plain")
        response = self.client.post(
            reverse("artifact-upload", kwargs={"study_id": self.study.id}),
            {"artifact_type": Artifact.ArtifactType.PROTOCOL, "file": payload},
        )
        self.assertEqual(response.status_code, 302)

        artifact = Artifact.objects.get(study=self.study)
        self.assertEqual(artifact.parse_status, Artifact.ParseStatus.READY)
        self.assertIn("Line 1", artifact.parsed_text)
