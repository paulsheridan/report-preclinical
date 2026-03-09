from django.urls import path

from . import views

urlpatterns = [
    path("", views.study_list, name="study-list"),
    path("studies/new/", views.study_create, name="study-create"),
    path("studies/<uuid:study_id>/", views.study_detail, name="study-detail"),
]
