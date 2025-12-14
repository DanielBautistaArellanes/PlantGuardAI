import secrets
from django.core.mail import send_mail
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.shortcuts import get_object_or_404, redirect

from cuentas.models import Usuario
from cuentas.permissions import RoleRequiredMixin
from .forms import UsuarioCreateForm, UsuarioUpdateForm



class AdminOnlyMixin(RoleRequiredMixin):
    roles = ('administrador',)


# Listado general de usuarios
class UsuarioListView(AdminOnlyMixin, ListView):
    model = Usuario
    template_name = "usuarios/list.html"
    context_object_name = "usuarios"
    paginate_by = 10

    def get_queryset(self):
        """
        Retorna la lista de usuarios con opción de búsqueda por nombre de usuario.
        """
        qs = super().get_queryset().order_by('id_usuario')
        q = self.request.GET.get("q")
        if q:
            qs = qs.filter(username__icontains=q)
        return qs


# Detalle de un usuario 
class UsuarioDetailView(AdminOnlyMixin, DetailView):
    model = Usuario
    template_name = "usuarios/detail.html"
    context_object_name = "usuario"


# Crear usuario 
class UsuarioCreateView(AdminOnlyMixin, CreateView):
    model = Usuario
    form_class = UsuarioCreateForm
    template_name = "usuarios/form.html"
    success_url = reverse_lazy("usuarios:list")

    def form_valid(self, form):
        """
        Guarda el usuario con la contraseña escrita por el administrador,
        la cifra y envía un correo con esa misma contraseña.
        """
        password_ingresada = form.cleaned_data.get("password")

        # Crear objeto usuario
        obj = form.save(commit=False)
        obj.password = make_password(password_ingresada)
        obj.save()

        # Preparar correo con las credenciales reales
        asunto = "PlantGuard AI • Credenciales de acceso"
        cuerpo = (
            f"Hola {obj.nombre},\n\n"
            f"Has sido registrado en el sistema PlantGuard AI.\n"
            f"Tus credenciales de acceso son:\n\n"
            f"Usuario: {obj.username}\n"
            f"Contraseña: {password_ingresada}\n\n"
            f"Por seguridad, te recomendamos cambiar la contraseña después de iniciar sesión.\n\n"
            f"— Equipo PlantGuard AI"
        )

        # Enviar correo electrónico
        try:
            send_mail(
                asunto,
                cuerpo,
                settings.DEFAULT_FROM_EMAIL,
                [obj.correo],
                fail_silently=False,
            )
            messages.success(self.request, f"Usuario {obj.username} creado y correo enviado correctamente.")
        except Exception as e:
            messages.warning(self.request, f"Usuario creado, pero no se pudo enviar el correo ({e}).")

        return super().form_valid(form)


# Editar usuario existente
class UsuarioUpdateView(AdminOnlyMixin, UpdateView):
    model = Usuario
    form_class = UsuarioUpdateForm
    template_name = "usuarios/form.html"
    success_url = reverse_lazy("usuarios:list")

    def form_valid(self, form):
        """
        Guarda los cambios del usuario.
        """
        messages.success(self.request, "Usuario actualizado correctamente.")
        return super().form_valid(form)


#  Eliminar usuario 
class UsuarioDeleteView(AdminOnlyMixin, DeleteView):
    """
    Elimina un usuario desde el listado, mostrando confirmación en el navegador.
    """
    def post(self, request, *args, **kwargs):
        usuario = get_object_or_404(Usuario, pk=kwargs['pk'])
        nombre = usuario.username
        usuario.delete()
        messages.success(request, f"Usuario «{nombre}» eliminado correctamente.")
        return redirect('usuarios:list')
