from django import forms

from .models import Artifact


class ArtifactUploadForm(forms.ModelForm):
    class Meta:
        model = Artifact
        fields = ["artifact_type", "file"]
