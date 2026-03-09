from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import Membership, Organization, User
from apps.studies.models import Study


class StudyViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="tester", password="TestPass!123")
        self.organization = Organization.objects.create(name="Demo CRO", slug="demo-cro")
        Membership.objects.create(
            organization=self.organization,
            user=self.user,
            role=Membership.Role.ADMIN,
            is_active=True,
        )

    def test_study_list_requires_login(self):
        response = self.client.get(reverse("study-list"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response.url)

    def test_create_study(self):
        self.client.login(username="tester", password="TestPass!123")
        response = self.client.post(
            reverse("study-create"),
            {
                "external_id": "PK-500",
                "title": "PK Trial",
                "study_type": "pk",
                "sponsor_name": "Example Sponsor",
                "protocol_version": "v1",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Study.objects.filter(external_id="PK-500", organization=self.organization).exists()
        )
