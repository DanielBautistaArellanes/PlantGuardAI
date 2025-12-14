# cuentas/permissions.py
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.urls import reverse

class RoleRequiredMixin:
    """
    Mixin para CBV que exige sesión propia (request.session['usuario_id'])
    y opcionalmente restringe por rol (self.roles).
    """
    roles = ()  # e.g. ('administrador',)

    def dispatch(self, request, *args, **kwargs):
        # 1) exigir login con tu sesión
        if not request.session.get("usuario_id"):
            login_url = reverse("cuentas:login")
            next_url = request.get_full_path()
            return redirect(f"{login_url}?next={next_url}")

        # 2) restringir por rol si se definió
        tipo = request.session.get("tipo")
        if self.roles and tipo not in self.roles:
            messages.error(request, "No tienes permisos para acceder.")
            return redirect("cuentas:login")

        return super().dispatch(request, *args, **kwargs)


def login_required(view):
   
    @wraps(view)
    def _wrap(request, *a, **kw):
        if request.session.get("usuario_id"):
            return view(request, *a, **kw)
        login_url = reverse("cuentas:login")
        next_url = request.get_full_path()
        return redirect(f"{login_url}?next={next_url}")
    return _wrap


def role_required(*roles):
    
    def deco(view):
        @wraps(view)
        def _wrap(request, *a, **kw):
            if not request.session.get("usuario_id"):
                login_url = reverse("cuentas:login")
                next_url = request.get_full_path()
                return redirect(f"{login_url}?next={next_url}")

            tipo = request.session.get("tipo")
            if tipo in roles:
                return view(request, *a, **kw)

            messages.error(request, "No tienes permisos.")
            return redirect("cuentas:login")
        return _wrap
    return deco
