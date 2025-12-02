from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from User.models import UserProfile
from django import forms
from django.contrib.auth import password_validation


from django import forms
from .models import UserProfile

from django import forms
from .models import UserProfile
import re
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError


import re
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError


class RegisterUserForm(UserCreationForm):

    email = forms.EmailField(
        required=True,
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "placeholder": "ejemplo@correo.com"
        })
    )

    estilo_beyblade = forms.ChoiceField(
        label="Estilo Beyblade",
        choices=[
            ("ataque", "Ataque ⚔️"),
            ("defensa", "Defensa 🛡️"),
            ("resistencia", "Resistencia 🔋"),
            ("equilibrio", "Equilibrio ⚖️")
        ],
        widget=forms.Select(attrs={"class": "form-control"})
    )

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

        widgets = {
            "username": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Nombre de usuario"
            }),
            "password1": forms.PasswordInput(attrs={
                "class": "form-control",
                "placeholder": "Contraseña (mín. 8 caracteres + símbolo)"
            }),
            "password2": forms.PasswordInput(attrs={
                "class": "form-control",
                "placeholder": "Repite tu contraseña"
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # QUITAR textos automáticos de Django
        for fieldname in ["username", "password1", "password2"]:
            self.fields[fieldname].help_text = None

        # Cambiar labels a español
        self.fields["username"].label = "Nombre de usuario"
        self.fields["password1"].label = "Elige tu Contraseña"
        self.fields["password2"].label = "Confirma tu contraseña"

    # VALIDACIÓN DE CONTRASEÑA PERSONALIZADA
    def clean_password1(self):
        pwd = self.cleaned_data.get("password1")

        if not pwd:
            return pwd

        # Longitud mínima
        if len(pwd) < 8:
            raise ValidationError("La contraseña debe tener al menos 8 caracteres.")

        # Carácter especial obligatorio
        if not re.search(r'[!@#$%^&*()_\-+=\[\]{};:"\'\\|,<.>/?`~]', pwd):
            raise ValidationError(
                "La contraseña debe incluir al menos un carácter especial (como !, @, #, %, &, *, etc.)."
            )

        return pwd


import re
from django import forms
from django.core.exceptions import ValidationError
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class RegisterStoreForm(UserCreationForm):
    
    email = forms.EmailField(
        required=True,
        label="Correo de contacto",
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "placeholder": "correo@tienda.com"
        })
    )

    nombre_tienda = forms.CharField(
        label="Nombre de la tienda",
        max_length=120,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Ej: BeyStore Chile"
        })
    )

    descripcion = forms.CharField(
        label="Descripción",
        required=False,
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "rows": 3,
            "placeholder": "Describe brevemente tu tienda..."
        })
    )

    direccion = forms.CharField(
        label="Dirección",
        required=False,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Dirección física (opcional)"
        })
    )

    telefono = forms.CharField(
        label="Teléfono",
        required=False,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "+56 9 1234 5678"
        })
    )

    sitio_web = forms.URLField(
        label="Sitio web o redes sociales",
        required=False,
        widget=forms.URLInput(attrs={
            "class": "form-control",
            "placeholder": "https://instagram.com/tuTienda"
        })
    )

    # 🌟 NUEVO — FOTO DE LA TIENDA
    foto_tienda = forms.ImageField(
        required=False,
        label="Foto de la tienda",
        widget=forms.FileInput(attrs={
            "class": "form-control",
            "accept": "image/*"
        })
    )

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

        widgets = {
            "username": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Usuario administrador"
            }),
            "password1": forms.PasswordInput(attrs={
                "class": "form-control",
                "placeholder": "Contraseña (mín. 8 caracteres + símbolo)"
            }),
            "password2": forms.PasswordInput(attrs={
                "class": "form-control",
                "placeholder": "Repite tu contraseña"
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Quitar helptext automático
        for fieldname in ["username", "password1", "password2"]:
            self.fields[fieldname].help_text = None

        self.fields["username"].label = "Usuario administrador"
        self.fields["password1"].label = "Elige tu Contraseña"
        self.fields["password2"].label = "Confirmar contraseña"

    # -----------------------------------------------------
    # 🔒 VALIDACIÓN DE CONTRASEÑA
    # -----------------------------------------------------
    def clean_password1(self):
        pwd = self.cleaned_data.get("password1")

        if not pwd:
            return pwd

        if len(pwd) < 8:
            raise ValidationError("La contraseña debe tener al menos 8 caracteres.")

        if not re.search(r'[!@#$%^&*()_\-+=\[\]{};:"\'\\|,<.>/?`~]', pwd):
            raise ValidationError(
                "La contraseña debe incluir al menos un carácter especial (como !, @, #, %, &, *, etc.)."
            )

        return pwd

    # -----------------------------------------------------
    # 📱 VALIDACIÓN DE TELÉFONO CHILENO
    # -----------------------------------------------------
    def clean_telefono(self):
        telefono = self.cleaned_data.get("telefono")

        if not telefono:
            return telefono  # opcional

        # Normalizamos espacios
        tel = telefono.replace(" ", "")

        # EXPRESIÓN REGULAR PARA TELÉFONO CHILENO
        patron = r'^(?:\+?56)?9\d{8}$'

        if not re.match(patron, tel):
            raise ValidationError(
                "Número de teléfono inválido. Usa formato chileno como: +56998765432 o 9 8765 4321"
            )

        return telefono

from django import forms
from .models import UserProfile


class EditUserProfileForm(forms.ModelForm):

    TIPOS_FAVORITOS_CHOICES = [
        ("Ataque", "Ataque"),
        ("Defensa", "Defensa"),
        ("Resistencia", "Resistencia"),
        ("Equilibrio", "Equilibrio"),
    ]

    GENERACIONES_CHOICES = [
        ("Burst", "Burst"),
        ("X", "X"),
        ("Metal Fight", "Metal Fight"),
        ("Plastic Gen", "Plastic Generation"),
    ]

    tipos_favoritos = forms.MultipleChoiceField(
        choices=TIPOS_FAVORITOS_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Tipos Favoritos"
    )

    generaciones_favoritas = forms.MultipleChoiceField(
        choices=GENERACIONES_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label="Generaciones Favoritas"
    )

    class Meta:
        model = UserProfile
        fields = [
            "avatar",
            "bio",
            "localidad",
            "tipo_blader",
            "estilo_beyblade",
            "tipos_favoritos",
            "generaciones_favoritas",
            "instagram",
            "tiktok",
        ]

        widgets = {
            "bio": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "localidad": forms.TextInput(attrs={"class": "form-control"}),
            "tipo_blader": forms.Select(attrs={"class": "form-control"}),
            "estilo_beyblade": forms.Select(attrs={"class": "form-control"}),
            "instagram": forms.TextInput(attrs={"class": "form-control"}),
            "tiktok": forms.TextInput(attrs={"class": "form-control"}),
        }


from django import forms
from .models import Trade
from Coleccion.models import CollectionItem

class TradeForm(forms.ModelForm):
    class Meta:
        model = Trade
        fields = ["item_ofrecido", "descripcion", "busco_generacion", "busco_tipo", "foto_extra"]

        widgets = {
            "descripcion": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Describe detalles del intercambio"
            }),
            "busco_generacion": forms.Select(attrs={"class": "form-control"}),
            "busco_tipo": forms.Select(attrs={"class": "form-control"}),
            "item_ofrecido": forms.Select(attrs={"class": "form-control"}),
            "foto_extra": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }

from django import forms
from .models import TradeOffer

class TradeOfferForm(forms.ModelForm):
    class Meta:
        model = TradeOffer
        fields = ['mensaje', 'contacto_info']
        widgets = {
            'mensaje': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 3, 
                'placeholder': 'Ej: Te ofrezco mi Storm Pegasis nuevo...'
            }),
            'contacto_info': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': '+56 9 1234 5678 o tu@email.com'
            }),
        }
        
import re


from django import forms
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError
from django import forms

class InterestDominionForm(forms.Form):
    interest = forms.CharField(widget=forms.TextInput(attrs={'readonly': 'readonly' }))
    dominion = forms.IntegerField()
    is_checked = forms.BooleanField(required=False)

class CustomUserCreationForm(forms.Form):
    username = forms.CharField(
        label="Nombre de usuario único",
        strip=False,
        help_text="",
        validators=[
            RegexValidator(
                regex='^[a-zA-Z0-9 ]*',
                message="Ingrese un nombre de usuario válido.",
                code="invalid_username"
            )
        ],
        error_messages={
            'required': 'Este campo es obligatorio.',
        }
    )

    email = forms.EmailField(
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={'class': 'form-control'}),
        error_messages={
            'required': 'Este campo es obligatorio.',
            'invalid': 'Ingrese una dirección de correo electrónico válida.',
        }
    )

    password1 = forms.CharField(
        label="Contraseña",
        strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        help_text="",
        error_messages={
            'required': 'Este campo es obligatorio.',
        }
    )

    password2 = forms.CharField(
        label="Confirmar Contraseña",
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
        strip=False,
        help_text="",
        error_messages={
            'required': 'Este campo es obligatorio.',
        }
    )

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise ValidationError("Este nombre de usuario ya está registrado.")
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError("Este correo electrónico ya está registrado.")
        return email

    def clean_password1(self):
        password1 = self.cleaned_data.get('password1')
        username = self.cleaned_data.get('username')
        email = self.cleaned_data.get('email')

        if password1 and username and email and (username in password1 or email in password1):
            raise ValidationError("La contraseña es demasiado similar al nombre de usuario o al correo electrónico.")

        # Validación personalizada para la contraseña
        if not re.match(r'^(?=.*[A-Z])(?=.*\d)(?=.*[@#$%^&+=!]).{8,}$', password1):
            raise ValidationError(
                "La contraseña debe tener al menos 8 caracteres y contener al menos una mayúscula, un número y un carácter especial (@, #, $, %, ^, &, +, =, !)."
            )

        return password1


    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')

        if password1 != password2:
            raise ValidationError("Las contraseñas no coinciden. Por favor, ingrese las mismas contraseñas en ambos campos.")
        
        

    def save(self):
        username = self.cleaned_data['username']
        email = self.cleaned_data['email']
        password = self.cleaned_data['password1']

        user = User.objects.create_user(username=username, email=email, password=password)
        return user
class BuscarGrupoForm(forms.Form):
    buscar_grupo = forms.CharField(label='Buscar Grupo', required=False, max_length=255)
