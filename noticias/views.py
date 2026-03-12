from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.core.exceptions import PermissionDenied

from .models import Usuario, GrupoNoticias, Noticia, Comentario
from .forms import RegistroForm, NoticiaForm, ComentarioForm
from .decoradores import rol_requerido, login_requerido


# ─────────────────────────────────────────
#  VISTAS PÚBLICAS
# ─────────────────────────────────────────

def lista_noticias(request):
    """Página principal: muestra todas las noticias."""
    noticias = Noticia.objects.select_related('grupo', 'autor').order_by('-fecha_publicacion')
    grupos   = GrupoNoticias.objects.all()
    return render(request, 'noticias/lista_noticias.html', {
        'noticias': noticias,
        'grupos':   grupos,
    })


def detalle_noticia(request, pk):
    """Detalle de una noticia con sus comentarios aprobados."""
    noticia     = get_object_or_404(Noticia, pk=pk)
    comentarios = noticia.comentarios.filter(aprobado=True).order_by('creado_en')
    form        = None

    # Solo los lectores autenticados pueden comentar
    if request.user.is_authenticated and request.user.es_lector():
        if request.method == 'POST':
            form = ComentarioForm(request.POST)
            if form.is_valid():
                comentario         = form.save(commit=False)
                comentario.noticia = noticia
                comentario.autor   = request.user
                comentario.aprobado = False     # pendiente de moderación
                comentario.save()
                messages.success(request, 'Tu comentario fue enviado y está pendiente de aprobación.')
                return redirect('detalle_noticia', pk=pk)
        else:
            form = ComentarioForm()

    return render(request, 'noticias/detalle_noticia.html', {
        'noticia':     noticia,
        'comentarios': comentarios,
        'form':        form,
    })


def noticias_por_grupo(request, pk):
    """Muestra noticias filtradas por grupo."""
    grupo    = get_object_or_404(GrupoNoticias, pk=pk)
    noticias = grupo.noticias.select_related('autor').order_by('-fecha_publicacion')
    grupos   = GrupoNoticias.objects.all()
    return render(request, 'noticias/lista_noticias.html', {
        'noticias':      noticias,
        'grupos':        grupos,
        'grupo_activo':  grupo,
    })


# ─────────────────────────────────────────
#  AUTENTICACIÓN
# ─────────────────────────────────────────

def vista_login(request):
    if request.user.is_authenticated:
        return redirect('lista_noticias')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            usuario = form.get_user()
            login(request, usuario)
            messages.success(request, f'Bienvenido, {usuario.username}.')
            return redirect('lista_noticias')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos.')
    else:
        form = AuthenticationForm()

    return render(request, 'noticias/login.html', {'form': form})


def vista_logout(request):
    logout(request)
    messages.info(request, 'Sesión cerrada correctamente.')
    return redirect('lista_noticias')


def vista_registro(request):
    if request.user.is_authenticated:
        return redirect('lista_noticias')

    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            messages.success(request, f'Cuenta creada. Bienvenido, {usuario.username}.')
            return redirect('lista_noticias')
    else:
        form = RegistroForm()

    return render(request, 'noticias/registro.html', {'form': form})


# ─────────────────────────────────────────
#  GESTIÓN DE NOTICIAS (Creador / Admin)
# ─────────────────────────────────────────

@rol_requerido('admin', 'creador')
def crear_noticia(request):
    if request.method == 'POST':
        form = NoticiaForm(request.POST, request.FILES)  # ← agregar request.FILES
        if form.is_valid():
            noticia       = form.save(commit=False)
            noticia.autor = request.user
            noticia.save()
            messages.success(request, 'Noticia creada correctamente.')
            return redirect('detalle_noticia', pk=noticia.pk)
    else:
        form = NoticiaForm()

    return render(request, 'noticias/form_noticia.html', {
        'form':   form,
        'titulo': 'Crear Noticia',
    })


@rol_requerido('admin', 'creador')
def editar_noticia(request, pk):
    noticia = get_object_or_404(Noticia, pk=pk)

    if request.user.es_creador() and noticia.autor != request.user:
        raise PermissionDenied

    if request.method == 'POST':
        form = NoticiaForm(request.POST, request.FILES, instance=noticia)  # ← agregar request.FILES
        if form.is_valid():
            form.save()
            messages.success(request, 'Noticia actualizada correctamente.')
            return redirect('detalle_noticia', pk=noticia.pk)
    else:
        form = NoticiaForm(instance=noticia)

    return render(request, 'noticias/form_noticia.html', {
        'form':    form,
        'titulo':  'Editar Noticia',
        'noticia': noticia,
    })


@rol_requerido('admin', 'creador')
def eliminar_noticia(request, pk):
    noticia = get_object_or_404(Noticia, pk=pk)

    # El creador solo puede eliminar sus propias noticias
    if request.user.es_creador() and noticia.autor != request.user:
        raise PermissionDenied

    if request.method == 'POST':
        noticia.delete()
        messages.success(request, 'Noticia eliminada correctamente.')
        return redirect('lista_noticias')

    return render(request, 'noticias/confirmar_eliminar.html', {'noticia': noticia})


# ─────────────────────────────────────────
#  MODERACIÓN DE COMENTARIOS
# ─────────────────────────────────────────

@rol_requerido('admin', 'creador')
def moderacion_comentarios(request):
    """Lista de comentarios pendientes de aprobación."""
    pendientes = Comentario.objects.filter(aprobado=False).select_related('noticia', 'autor')
    return render(request, 'noticias/moderacion.html', {'pendientes': pendientes})


@rol_requerido('admin', 'creador')
def aprobar_comentario(request, pk):
    comentario = get_object_or_404(Comentario, pk=pk)
    comentario.aprobado = True
    comentario.save()
    messages.success(request, 'Comentario aprobado.')
    return redirect('moderacion_comentarios')


@rol_requerido('admin', 'creador')
def rechazar_comentario(request, pk):
    comentario = get_object_or_404(Comentario, pk=pk)
    comentario.delete()
    messages.success(request, 'Comentario rechazado y eliminado.')
    return redirect('moderacion_comentarios')
