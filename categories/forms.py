from django import forms

from accounts.forms import INPUT, StyledFormMixin

from .models import Category


class CategoryForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Category
        fields = (
            "name", "description", "icon", "color",
            "keywords", "default_department", "is_active",
        )
        widgets = {
            "description": forms.Textarea(attrs={"rows": 2}),
            "keywords": forms.Textarea(attrs={"rows": 2}),
            "color": forms.TextInput(attrs={"type": "color"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style()
        self.fields["color"].widget.attrs["class"] = (
            "h-10 w-20 rounded-lg border border-slate-300"
        )
