from datetime import date, timedelta

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError

from apps.accounts.models import Membership, Organization, User
from apps.artifacts.models import Artifact
from apps.studies.models import Study


class Command(BaseCommand):
    help = "Seed sample studies and artifacts for local demo use."

    def add_arguments(self, parser):
        parser.add_argument("--username", default="admin", help="User to attach membership to")
        parser.add_argument("--org-slug", default="demo-cro", help="Organization slug to seed")

    def handle(self, *args, **options):
        username = options["username"]
        org_slug = options["org_slug"]

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist as exc:
            raise CommandError(
                f"User '{username}' not found. Create one with `make superuser` first."
            ) from exc

        org, _ = Organization.objects.get_or_create(slug=org_slug, defaults={"name": "Demo CRO"})
        Membership.objects.get_or_create(
            organization=org,
            user=user,
            defaults={"role": Membership.Role.ADMIN, "is_active": True},
        )

        studies = [
            {
                "external_id": "TOX-001",
                "title": "28-day repeat-dose toxicity in rodent model",
                "study_type": "tox",
                "sponsor_name": "Northstar Biotech",
                "protocol_version": "v1.2",
                "due_date": date.today() + timedelta(days=14),
            },
            {
                "external_id": "PK-042",
                "title": "Single-dose pharmacokinetic profile",
                "study_type": "pk",
                "sponsor_name": "Helix Therapeutics",
                "protocol_version": "v2.0",
                "due_date": date.today() + timedelta(days=21),
            },
        ]

        for payload in studies:
            study, created = Study.objects.get_or_create(
                organization=org,
                external_id=payload["external_id"],
                defaults=payload,
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Created study {study.external_id}"))
            else:
                self.stdout.write(f"Study {study.external_id} already exists")

            self._seed_artifact(
                org=org,
                study=study,
                user=user,
                artifact_type=Artifact.ArtifactType.PROTOCOL,
                filename=f"{study.external_id.lower()}_protocol.txt",
                content=(
                    f"Protocol for {study.external_id}\n"
                    f"Study title: {study.title}\n"
                    f"Primary endpoint summary placeholder.\n"
                ),
            )
            self._seed_artifact(
                org=org,
                study=study,
                user=user,
                artifact_type=Artifact.ArtifactType.DATA_EXPORT,
                filename=f"{study.external_id.lower()}_results.csv",
                content="subject_id,group,value\n101,control,12.4\n102,test,15.1\n",
            )

        self.stdout.write(self.style.SUCCESS("Sample data ready."))

    def _seed_artifact(self, org, study, user, artifact_type, filename, content):
        if Artifact.objects.filter(organization=org, study=study, filename=filename).exists():
            self.stdout.write(f"Artifact {filename} already exists")
            return

        artifact = Artifact(
            organization=org,
            study=study,
            artifact_type=artifact_type,
            uploaded_by=user,
            mime_type="text/plain" if filename.endswith(".txt") else "text/csv",
            parse_status=Artifact.ParseStatus.READY,
            parsed_text=content,
        )
        artifact.file.save(filename, ContentFile(content.encode("utf-8")), save=True)
        self.stdout.write(self.style.SUCCESS(f"Created artifact {filename}"))
