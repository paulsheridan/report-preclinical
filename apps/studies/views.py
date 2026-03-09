from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.services import get_active_organization_for_user

from .forms import StudyCreateForm
from .models import Study


@login_required
def study_list(request):
    organization = get_active_organization_for_user(request.user)
    studies = Study.objects.filter(organization=organization).order_by("-created_at")
    return render(request, "studies/study_list.html", {"studies": studies})


@login_required
def study_create(request):
    organization = get_active_organization_for_user(request.user)
    if request.method == "POST":
        form = StudyCreateForm(request.POST)
        if form.is_valid():
            study = form.save(commit=False)
            study.organization = organization
            study.save()
            return redirect("study-detail", study_id=study.id)
    else:
        form = StudyCreateForm()
    return render(request, "studies/study_create.html", {"form": form})


@login_required
def study_detail(request, study_id):
    organization = get_active_organization_for_user(request.user)
    study = get_object_or_404(Study, id=study_id, organization=organization)
    report_packages = study.report_packages.order_by("-created_at")
    return render(
        request,
        "studies/study_detail.html",
        {"study": study, "report_packages": report_packages},
    )
