"""Forms for ticket creation, comments and attachments (with validation)."""

import os

from django import forms
from django.conf import settings

from accounts.forms import INPUT, StyledFormMixin

from .models import Comment, Priority, Ticket


def validate_upload(uploaded):
    """Server-side validation of attachment size and extension (security)."""
    if uploaded is None:
        return uploaded
    ext = os.path.splitext(uploaded.name)[1].lower()
    if ext not in settings.ALLOWED_UPLOAD_EXTENSIONS:
        raise forms.ValidationError(
            f"Type de fichier non autorisé ({ext}). "
            f"Autorisés : {', '.join(settings.ALLOWED_UPLOAD_EXTENSIONS)}"
        )
    if uploaded.size > settings.MAX_UPLOAD_SIZE:
        mb = settings.MAX_UPLOAD_SIZE // (1024 * 1024)
        raise forms.ValidationError(f"Fichier trop volumineux (max {mb} Mo).")
    return uploaded


class TicketForm(StyledFormMixin, forms.ModelForm):
    """Used by end-users to declare an incident."""

    attachment = forms.FileField(required=False, label="Pièce jointe")

    class Meta:
        model = Ticket
        fields = ("title", "description", "category", "priority", "location")
        widgets = {
            "description": forms.Textarea(attrs={"rows": 6}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style()
        self.fields["category"].required = False
        self.fields["category"].empty_label = "— Laisser l'IA proposer —"
        # Priority is optional: the AI engine fills it in when left blank.
        self.fields["priority"].required = False
        self.fields["priority"].choices = (
            [("", "— Laisser l'IA proposer —")] + list(Priority.choices)
        )

    def clean_attachment(self):
        return validate_upload(self.cleaned_data.get("attachment"))


class TicketAssignForm(forms.Form):
    technician = forms.ModelChoiceField(
        queryset=None, label="Technicien", widget=forms.Select(attrs={"class": INPUT})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from accounts.models import Role, User

        self.fields["technician"].queryset = User.objects.filter(
            role=Role.TECHNICIAN, is_active=True
        )


class CommentForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Comment
        fields = ("body", "is_internal")
        widgets = {
            "body": forms.Textarea(
                attrs={"rows": 3, "placeholder": "Ajouter un commentaire…"}
            ),
        }

    def __init__(self, *args, allow_internal=False, **kwargs):
        super().__init__(*args, **kwargs)
        self._style()
        if not allow_internal:
            self.fields.pop("is_internal")
