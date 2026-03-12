from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, GrupoNoticias, Noticia, Comentario


# ─────────────────────────────────────────
#  ADMIN DE USUARIO
# ─────────────────────────────────────────

@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    """
    Extendemos el UserAdmin de Django para mostrar
    también el campo 'rol' que agregamos.
    """

    # Columnas visibles en la lista de usuarios
    list_display  = ('username', 'email', 'first_name', 'last_name', 'rol', 'is_active')
    list_filter   = ('rol', 'is_active', 'is_staff')
    search_fields = ('username', 'email', 'first_name', 'last_name')

    # Agregar el campo 'rol' al formulario de edición
    fieldsets = UserAdmin.fieldsets + (
        ('Rol del Sistema', {
            'fields': ('rol',)
        }),
    )

    # Agregar el campo 'rol' al formulario de creación
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Rol del Sistema', {
            'fields': ('rol',)
        }),
    )


# ─────────────────────────────────────────
#  ADMIN DE GRUPO DE NOTICIAS
# ─────────────────────────────────────────

@admin.register(GrupoNoticias)
class GrupoNoticiasAdmin(admin.ModelAdmin):

    list_display  = ('nombre', 'descripcion', 'creado_en')
    search_fields = ('nombre',)


# ─────────────────────────────────────────
#  COMENTARIOS INLINE (dentro de Noticia)
# ─────────────────────────────────────────

class ComentarioInline(admin.TabularInline):
    """
    Muestra los comentarios directamente dentro
    del panel de edición de una Noticia.
    """
    model           = Comentario
    extra           = 0         # no mostrar formularios vacíos extra
    readonly_fields = ('autor', 'contenido', 'creado_en')
    fields          = ('autor', 'contenido', 'aprobado', 'creado_en')
    can_delete      = True


# ─────────────────────────────────────────
#  ADMIN DE NOTICIA
# ─────────────────────────────────────────

@admin.register(Noticia)
class NoticiaAdmin(admin.ModelAdmin):

    list_display   = ('titulo', 'grupo', 'autor', 'fecha_publicacion', 'creado_en')
    list_filter    = ('grupo', 'fecha_publicacion', 'autor')
    search_fields  = ('titulo', 'cuerpo_html')
    date_hierarchy = 'fecha_publicacion'    # navegación por fechas arriba de la lista
    inlines        = [ComentarioInline]     # muestra comentarios dentro de la noticia

    # Organizar los campos en secciones dentro del formulario
    fieldsets = (
        ('Información Principal', {
            'fields': ('titulo', 'grupo', 'autor', 'fecha_publicacion')
        }),
        ('Contenido', {
            'fields': ('cuerpo_html',)
        }),
    )

    # Autocompletar el autor con el usuario logueado
    def save_model(self, request, obj, form, change):
        if not obj.pk:          # solo al crear, no al editar
            obj.autor = request.user
        super().save_model(request, obj, form, change)


# ─────────────────────────────────────────
#  ADMIN DE COMENTARIO
# ─────────────────────────────────────────

@admin.register(Comentario)
class ComentarioAdmin(admin.ModelAdmin):

    list_display   = ('autor', 'noticia', 'aprobado', 'creado_en')
    list_filter    = ('aprobado', 'creado_en')
    search_fields  = ('contenido', 'autor__username', 'noticia__titulo')
    readonly_fields = ('autor', 'noticia', 'contenido', 'creado_en')

    # Acciones personalizadas
    actions = ['aprobar_comentarios', 'rechazar_comentarios']

    @admin.action(description='✅ Aprobar comentarios seleccionados')
    def aprobar_comentarios(self, request, queryset):
        actualizados = queryset.update(aprobado=True)
        self.message_user(request, f'{actualizados} comentario(s) aprobado(s).')

    @admin.action(description='❌ Rechazar comentarios seleccionados')
    def rechazar_comentarios(self, request, queryset):
        actualizados = queryset.update(aprobado=False)
        self.message_user(request, f'{actualizados} comentario(s) rechazado(s).')