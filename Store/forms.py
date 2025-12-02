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
        
        
from django import forms
from django.utils import timezone
from .models import Competencia

class CompetenciaForm(forms.ModelForm):
    class Meta:
        model = Competencia
        fields = [
            "nombre",
            "descripcion",
            "fecha_inicio",
            "fecha_fin",
            "cupo_maximo",
            "precio_inscripcion",
            "estado"
        ]

        widgets = {
            "nombre": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Ej: Torneo de Verano 2024"
            }),
            "descripcion": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Descripción o reglas..."
            }),
            "fecha_inicio": forms.DateInput(attrs={
                "class": "form-control",
                "type": "date"
            }),
            "fecha_fin": forms.DateInput(attrs={
                "class": "form-control",
                "type": "date"
            }),
            "cupo_maximo": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "1"
            }),
            "precio_inscripcion": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "0",
                "step": "0.01"
            }),
            "estado": forms.Select(attrs={"class": "form-select"}),
        }

    # VALIDACIONES
    def clean(self):
        cleaned = super().clean()
        fecha_inicio = cleaned.get("fecha_inicio")
        fecha_fin = cleaned.get("fecha_fin")
        cupo = cleaned.get("cupo_maximo")

        # Validar que fechas existan antes de comparar
        if fecha_inicio and fecha_inicio < timezone.now().date():
            self.add_error("fecha_inicio", "La fecha de inicio no puede ser en el pasado.")

        if fecha_inicio and fecha_fin:
            if fecha_fin < fecha_inicio:
                self.add_error("fecha_fin", "La fecha de fin no puede ser menor a la fecha de inicio.")

        if cupo is not None and cupo < 1:
            self.add_error("cupo_maximo", "El cupo debe ser mínimo 1.")

        return cleaned
