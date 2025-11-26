from django import forms
from .models import Product


from django import forms
from .models import Product

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["nombre", "descripcion", "precio", "stock", "categoria", "subcategoria", "imagen"]

        widgets = {
            "nombre": forms.TextInput(attrs={"class": "form-control"}),
            "descripcion": forms.Textarea(attrs={
                "class": "form-control", "rows": 3,
                "placeholder": "Ej: Generacion X "
            }),
            "precio": forms.NumberInput(attrs={
                "class": "form-control",
                "step": "100",
                "min": "0",
                "placeholder": "Ej: 12.990"
            }),

            "stock": forms.NumberInput(attrs={"class": "form-control"}),
            "categoria": forms.Select(attrs={"class": "form-control"}),
            "subcategoria": forms.Select(attrs={"class": "form-control"}),
            "imagen": forms.FileInput(attrs={"class": "form-control"}),
        }