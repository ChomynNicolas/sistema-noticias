from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Usuario, Noticia, Comentario

import os
import shutil

# ─────────────────────────────────────────
#  FORMULARIO DE REGISTRO
# ─────────────────────────────────────────

class RegistroForm(UserCreationForm):
    """
    Formulario para que nuevos usuarios se registren.
    El rol siempre será Lector por defecto.
    """
    email = forms.EmailField(required=True)

    class Meta:
        model  = Usuario
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2')

    def save(self, commit=True):
        usuario = super().save(commit=False)
        usuario.email = self.cleaned_data['email']
        usuario.rol   = Usuario.ROL_LECTOR      # siempre lector al registrarse
        if commit:
            usuario.save()
        return usuario


# ─────────────────────────────────────────
#  FORMULARIO DE NOTICIA
# ─────────────────────────────────────────

class NoticiaForm(forms.ModelForm):

    # Campo extra para subir el archivo de imagen
    imagen_archivo = forms.ImageField(
        required=False,
        label='Imagen de portada',
        help_text='Formatos permitidos: JPG, PNG, GIF, WEBP'
    )

    class Meta:
        model  = Noticia
        fields = ('titulo', 'grupo', 'fecha_publicacion', 'cuerpo_html', 'imagen')
        widgets = {
            'fecha_publicacion': forms.DateTimeInput(
                attrs={'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M'
            ),
            'cuerpo_html': forms.Textarea(attrs={'rows': 10}),
            'imagen': forms.TextInput(attrs={
                'placeholder': 'imagenes/noticias/archivo.jpg',
                'readonly': 'readonly'     # se llena automáticamente al subir
            }),
        }
        labels = {
            'imagen': 'Ruta de imagen (se completa automáticamente)'
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            if self.instance.fecha_publicacion:
                self.initial['fecha_publicacion'] = self.instance.fecha_publicacion.strftime('%Y-%m-%dT%H:%M')

    def save(self, commit=True):
        noticia = super().save(commit=False)
        archivo = self.cleaned_data.get('imagen_archivo')

        if archivo:
            # Definir destino dentro de static/
            carpeta_destino = 'static/imagenes/noticias'
            os.makedirs(carpeta_destino, exist_ok=True)

            # Limpiar el nombre del archivo (sin espacios)
            nombre_archivo = archivo.name.replace(' ', '_')
            ruta_completa  = os.path.join(carpeta_destino, nombre_archivo)

            # Guardar el archivo en disco
            with open(ruta_completa, 'wb+') as destino:
                for chunk in archivo.chunks():
                    destino.write(chunk)

            # Guardar solo la ruta relativa en la base de datos
            noticia.imagen = f'imagenes/noticias/{nombre_archivo}'

        if commit:
            noticia.save()
        return noticia


# ─────────────────────────────────────────
#  FORMULARIO DE COMENTARIO
# ─────────────────────────────────────────

class ComentarioForm(forms.ModelForm):

    class Meta:
        model  = Comentario
        fields = ('contenido',)
        widgets = {
            'contenido': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Escribe tu comentario aquí...'
            }),
        }
        labels = {
            'contenido': 'Tu comentario'
        }