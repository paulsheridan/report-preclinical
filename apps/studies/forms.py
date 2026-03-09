from django import forms

from .models import Study


class StudyCreateForm(forms.ModelForm):
    class Meta:
        model = Study
        fields = [
            "external_id",
            "title",
            "study_type",
            "sponsor_name",
            "protocol_version",
            "due_date",
        ]
