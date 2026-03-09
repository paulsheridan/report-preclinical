from django.urls import path

from . import views

urlpatterns = [
    path(
        "studies/<uuid:study_id>/artifacts/upload/", views.artifact_upload, name="artifact-upload"
    ),
    path(
        "studies/<uuid:study_id>/artifacts/status-fragment/",
        views.artifact_status_fragment,
        name="artifact-status-fragment",
    ),
]
