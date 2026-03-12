from django.db import models
from django.contrib.auth.models import AbstractUser


# ─────────────────────────────────────────
#  USUARIO PERSONALIZADO
# ─────────────────────────────────────────

class Usuario(AbstractUser):
    """
    Extendemos el usuario de Django para agregarle un ROL.
    AbstractUser ya nos da: username, password, email, 
    first_name, last_name, is_active, is_staff, etc.
    Nosotros solo agregamos el campo 'rol'.
    """

    ROL_ADMINISTRADOR     = 'admin'
    ROL_CREADOR           = 'creador'
    ROL_LECTOR            = 'lector'

    ROLES = [
        (ROL_ADMINISTRADOR, 'Administrador'),
        (ROL_CREADOR,       'Creador de Contenido'),
        (ROL_LECTOR,        'Lector'),
    ]

    rol = models.CharField(
        max_length=10,
        choices=ROLES,
        default=ROL_LECTOR,
    )

    def es_administrador(self):
        return self.rol == self.ROL_ADMINISTRADOR

    def es_creador(self):
        return self.rol == self.ROL_CREADOR

    def es_lector(self):
        return self.rol == self.ROL_LECTOR

    def __str__(self):
        return f"{self.username} ({self.get_rol_display()})"

    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
        
        
        
class GrupoNoticias(models.Model):
    """
    Categoría o sección a la que pertenece una noticia.
    Ejemplo: Deportes, Política, Tecnología, etc.
    """

    nombre      = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    creado_en   = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name        = 'Grupo de Noticias'
        verbose_name_plural = 'Grupos de Noticias'
        ordering            = ['nombre']
        
        
        
class Noticia(models.Model):
    """
    Noticia creada por un Administrador o Creador de Contenido.
    El cuerpo es HTML para permitir formato enriquecido.
    """

    titulo              = models.CharField(max_length=200)
    fecha_publicacion   = models.DateTimeField()
    grupo               = models.ForeignKey(
                            GrupoNoticias,
                            on_delete=models.PROTECT,       # no borrar grupo si tiene noticias
                            related_name='noticias'
                          )
    cuerpo_html         = models.TextField()
    autor               = models.ForeignKey(
                            Usuario,
                            on_delete=models.SET_NULL,
                            null=True,
                            related_name='noticias_creadas'
                          )
    imagen              = models.CharField(
                            max_length=255,
                            blank=True,
                            null=True,
                            help_text='Ruta relativa desde static/. Ej: imagenes/noticias/foto.jpg'
                          )
    creado_en           = models.DateTimeField(auto_now_add=True)
    actualizado_en      = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.titulo

    class Meta:
        verbose_name        = 'Noticia'
        verbose_name_plural = 'Noticias'
        ordering            = ['-fecha_publicacion']    # más recientes primero
        
        
class Comentario(models.Model):
    """
    Comentario dejado por un Lector en una Noticia.
    Requiere moderación antes de ser visible.
    """

    noticia     = models.ForeignKey(
                    Noticia,
                    on_delete=models.CASCADE,       # si se borra la noticia, se borran sus comentarios
                    related_name='comentarios'
                  )
    autor       = models.ForeignKey(
                    Usuario,
                    on_delete=models.CASCADE,
                    related_name='comentarios_escritos'
                  )
    contenido   = models.TextField()
    aprobado    = models.BooleanField(default=False)    # moderación
    creado_en   = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comentario de {self.autor} en '{self.noticia}'"

    class Meta:
        verbose_name        = 'Comentario'
        verbose_name_plural = 'Comentarios'
        ordering            = ['creado_en']