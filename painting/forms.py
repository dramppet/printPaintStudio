from django import forms

from .models import Paint, PaintScheme


class PaintForm(forms.ModelForm):
    class Meta:
        model = Paint
        fields = ("name", "brand", "paint_type", "hex_color", "finish", "is_available")
        widgets = {"hex_color": forms.TextInput(attrs={"placeholder": "#A84F31"})}


class SchemeForm(forms.ModelForm):
    def __init__(self, *args, owner, **kwargs):
        super().__init__(*args, **kwargs)
        paints = self.fields["paints"]
        paints.queryset = paints.queryset.filter(created_by=owner)

    class Meta:
        model = PaintScheme
        fields = ("name", "description", "paints", "is_public")
        help_texts = {"is_public": "Allow customers to select this scheme in their orders."}
