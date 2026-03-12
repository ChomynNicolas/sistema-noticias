from django.urls import path
from . import views

urlpatterns = [
    # Públicas
    path('',                            views.lista_noticias,         name='lista_noticias'),
    path('noticias/<int:pk>/',          views.detalle_noticia,        name='detalle_noticia'),
    path('grupo/<int:pk>/',             views.noticias_por_grupo,     name='noticias_por_grupo'),

    # Autenticación
    path('login/',                      views.vista_login,            name='login'),
    path('logout/',                     views.vista_logout,           name='logout'),
    path('registro/',                   views.vista_registro,         name='registro'),

    # Gestión de noticias
    path('crear-noticia/',              views.crear_noticia,          name='crear_noticia'),
    path('editar-noticia/<int:pk>/',    views.editar_noticia,         name='editar_noticia'),
    path('eliminar-noticia/<int:pk>/',  views.eliminar_noticia,       name='eliminar_noticia'),

    # Moderación
    path('moderacion/',                 views.moderacion_comentarios, name='moderacion_comentarios'),
    path('aprobar/<int:pk>/',           views.aprobar_comentario,     name='aprobar_comentario'),
    path('rechazar/<int:pk>/',          views.rechazar_comentario,    name='rechazar_comentario'),
]