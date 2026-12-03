from django import forms

from .models import Order


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = (
            "title", "service_type", "quantity", "target_height_mm",
            "model_file", "reference_image", "print_material", "paint_scheme",
            "customer_notes",
        )
        labels = {"model_file": "STL file", "target_height_mm": "Target height (mm)"}
        help_texts = {
            "model_file": "Required for printing. Maximum 25 MB.",
            "reference_image": "Required for painting only. Maximum 5 MB.",
        }
        widgets = {"customer_notes": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        materials = self.fields["print_material"]
        materials.queryset = materials.queryset.filter(is_available=True)
        schemes = self.fields["paint_scheme"]
        schemes.queryset = schemes.queryset.filter(is_public=True)


class OrderUpdateForm(OrderForm):
    status = forms.CharField(label="Current status", disabled=True)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.initial["status"] = self.instance.get_status_display()


class OrderDeleteForm(forms.Form):
    confirm = forms.BooleanField(label="I want to delete this item.")


class OrderSubmitForm(forms.Form):
    confirm = forms.BooleanField(label="I want to submit this order to the studio.")
