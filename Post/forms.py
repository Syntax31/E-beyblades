from django import forms
from .models import Post

class PostForm(forms.ModelForm):
    contenido = forms.CharField(
        label='Contenido de la publicación',  # Cambia el texto de la etiqueta aquí
        widget=forms.Textarea(attrs={'rows': 10})


        
    )

    class Meta:
        model = Post
        fields = ['titulo','contenido', 'archivo_adjunto']  # Elimina 'archivo_adjunto' si no lo necesitas
    titulo = forms.CharField(
            label='Título',
     widget=forms.TextInput(attrs={'class': 'titulo', 'placeholder': '"Ejemplo de título"'}),        )
    
    contenido = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'contenido', 'placeholder': 'Contenido de la publicación'}),
    )

    archivo_adjunto = forms.FileField(
        label="Adjuntar archivo",
        widget=forms.ClearableFileInput(attrs={'class': 'archivo-adjunto', 'id': 'id_archivo_adjunto'}),
    )
