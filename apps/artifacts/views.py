from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.services import get_active_organization_for_user
from apps.studies.models import Study

from .forms import ArtifactUploadForm
from .models import Artifact
from .tasks import process_artifact


@login_required
def artifact_upload(request, study_id):
    organization = get_active_organization_for_user(request.user)
    study = get_object_or_404(Study, id=study_id, organization=organization)

    if request.method != "POST":
        return HttpResponseBadRequest("Only POST is supported.")

    form = ArtifactUploadForm(request.POST, request.FILES)
    if not form.is_valid():
        if request.headers.get("HX-Request") == "true":
            artifacts = Artifact.objects.filter(study=study).order_by("-created_at")
            return render(
                request,
                "artifacts/partials/artifact_list.html",
                {"study": study, "artifacts": artifacts, "form": form},
                status=422,
            )
        return redirect("study-detail", study_id=study.id)

    artifact = form.save(commit=False)
    artifact.organization = organization
    artifact.study = study
    artifact.uploaded_by = request.user
    if not artifact.mime_type:
        artifact.mime_type = request.FILES["file"].content_type or ""
    artifact.save()

    process_artifact.delay(str(artifact.id))

    artifacts = Artifact.objects.filter(study=study).order_by("-created_at")
    if request.headers.get("HX-Request") == "true":
        return render(
            request,
            "artifacts/partials/artifact_list.html",
            {"study": study, "artifacts": artifacts, "form": ArtifactUploadForm()},
        )
    return redirect("study-detail", study_id=study.id)


@login_required
def artifact_status_fragment(request, study_id):
    organization = get_active_organization_for_user(request.user)
    study = get_object_or_404(Study, id=study_id, organization=organization)
    artifacts = Artifact.objects.filter(study=study).order_by("-created_at")
    return render(
        request,
        "artifacts/partials/artifact_list.html",
        {"study": study, "artifacts": artifacts, "form": ArtifactUploadForm()},
    )
