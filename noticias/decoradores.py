from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from functools import wraps


def rol_requerido(*roles):
    """
    Decorador que verifica que el usuario tenga
    uno de los roles permitidos.
    Uso: @rol_requerido('admin', 'creador')
    """
    def decorador(vista):
        @wraps(vista)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            if request.user.rol not in roles:
                raise PermissionDenied
            return vista(request, *args, **kwargs)
        return wrapper
    return decorador


def login_requerido(vista):
    """
    Decorador simple que verifica que el usuario
    esté autenticado.
    """
    @wraps(vista)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        return vista(request, *args, **kwargs)
    return wrapper