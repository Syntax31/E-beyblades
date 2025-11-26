from django import forms
from .models import Collection


class CollectionForm(forms.ModelForm):

    class Meta:
        model = Collection
        fields = ["nombre", "descripcion", "tipo_coleccion", "imagen_portada", "privacidad"]

        widgets = {
            "nombre": forms.TextInput(attrs={"class": "form-control"}),
            "descripcion": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "tipo_coleccion": forms.Select(attrs={"class": "form-control"}),
            "privacidad": forms.Select(attrs={"class": "form-control"}),
            "imagen_portada": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }

    # --- VALIDACIÓN EN ESPAÑOL PARA EL NOMBRE DEL ARCHIVO ---
    def clean_imagen_portada(self):
        imagen = self.cleaned_data.get("imagen_portada")

        if imagen:
            filename = imagen.name

            if len(filename) > 100:
                raise forms.ValidationError(
                    "El nombre del archivo es demasiado largo. "
                    "Debe tener menos de 100 caracteres."
                )

        return imagen

from django import forms
from .models import Beyblade

class BeybladeForm(forms.ModelForm):
    class Meta:
        model = Beyblade
        fields = [
            "nombre", "generacion", "tipo",
            "fabricante", "serie",
            "parte1", "parte2", "parte3",
            "rareza", "imagen"
        ]

        widgets = {
            "nombre": forms.TextInput(attrs={"class": "form-control"}),
            "generacion": forms.Select(attrs={"class": "form-control"}),
            "tipo": forms.Select(attrs={"class": "form-control"}),
            "fabricante": forms.TextInput(attrs={"class": "form-control"}),
            "serie": forms.TextInput(attrs={"class": "form-control"}),
            "parte1": forms.TextInput(attrs={"class": "form-control"}),
            "parte2": forms.TextInput(attrs={"class": "form-control"}),
            "parte3": forms.TextInput(attrs={"class": "form-control"}),
            "rareza": forms.Select(attrs={"class": "form-control"}),
            "imagen": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }
