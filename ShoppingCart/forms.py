from django import forms
from .models import StoreProfile

class StoreMPConfigForm(forms.ModelForm):
    class Meta:
        model = StoreProfile
        fields = ['mp_collector_id']
        labels = {
            'mp_collector_id': 'Collector ID de Mercado Pago',
        }
        widgets = {
            'mp_collector_id': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: 123456789',
            })
        }
