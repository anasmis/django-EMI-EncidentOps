from django import forms

from accounts.forms import StyledFormMixin

from .models import TechnicianProfile


class TechnicianProfileForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = TechnicianProfile
        fields = (
            "specialties", "department", "max_active_tickets", "is_available",
        )
        widgets = {
            "specialties": forms.CheckboxSelectMultiple,
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style()
        self.fields["specialties"].widget.attrs.pop("class", None)
