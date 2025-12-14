import secrets
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.hashers import make_password, check_password
from entrenamiento.models import Notificacion
from .forms import PerfilUsuarioForm


from .models import Usuario
from .forms import LoginForm, RegistroForm, ResetByUsernameForm

def login_view(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            u = form.cleaned_data["username"]
            p = form.cleaned_data["password"]
            try:
                user = Usuario.objects.get(username=u)
            except Usuario.DoesNotExist:
                messages.error(request, "Usuario o contraseña incorrectos.")
            else:
                if check_password(p, user.password):
                    # sesión
                    request.session["usuario_id"] = user.id_usuario
                    request.session["username"]   = user.username
                    request.session["tipo"]       = user.tipo
                    messages.success(request, f"¡Bienvenido {user.nombre}!")
                    # redirección por rol usando namespace 'cuentas'
                    if user.tipo == "administrador":
                        return redirect("cuentas:dashboard_admin")
                    elif user.tipo == "experto":
                        return redirect("cuentas:dashboard_experto")
                    return redirect("cuentas:dashboard_tester")
                messages.error(request, "Usuario o contraseña incorrectos.")
    else:
        form = LoginForm()
    return render(request, "cuentas/login.html", {"form": form})

def logout_view(request):
    request.session.flush()
    return redirect("cuentas:login")

def registro_view(request):
    if request.method == "POST":
        form = RegistroForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data["username"].strip()
            correo   = form.cleaned_data["correo"].strip()

            # Duplicados
            if Usuario.objects.filter(username__iexact=username).exists():
                form.add_error("username", "Ese usuario ya existe.")
            elif Usuario.objects.filter(correo__iexact=correo).exists():
                form.add_error("correo", "Ese correo ya está registrado.")
            else:
                Usuario.objects.create(
                    username=username,
                    password=make_password(form.cleaned_data["password"]),
                    tipo="tester",  # por defecto
                    nombre=form.cleaned_data["nombre"],
                    apellidoP=form.cleaned_data["apellidoP"],
                    apellidoM=form.cleaned_data["apellidoM"],
                    numero=form.cleaned_data["numero"],
                    correo=correo,
                    token=secrets.token_hex(16)[:32],
                )
                messages.success(request, "Registro exitoso. Inicia sesión.")
                return redirect("cuentas:login")

        return render(request, "cuentas/registro.html", {"form": form})

    form = RegistroForm()
    return render(request, "cuentas/registro.html", {"form": form})

def reset_password_by_username(request):
    """
    Flujo pedido: el usuario ingresa SU USUARIO y le llega una CONTRASEÑA NUEVA al correo registrado.
    """
    if request.method == "POST":
        form = ResetByUsernameForm(request.POST)
        if form.is_valid():
            u = form.cleaned_data["username"]
            try:
                user = Usuario.objects.get(username=u)
            except Usuario.DoesNotExist:
                messages.error(request, "Usuario no encontrado.")
            else:
                nueva = secrets.token_urlsafe(8)  # p.ej. 'aB3x9KqZ'
                user.password = make_password(nueva)
                user.save(update_fields=["password"])

                asunto = "Estadia • Nueva contraseña"
                cuerpo = (
                    f"Hola {user.nombre},\n\n"
                    f"Has solicitado restablecer tu contraseña.\n"
                    f"Tu nueva contraseña temporal es: {nueva}\n\n"
                    f"Por seguridad, cámbiala al iniciar sesión.\n\n"
                    f"— Estadia"
                )
                send_mail(asunto, cuerpo, settings.DEFAULT_FROM_EMAIL, [user.correo], fail_silently=False)
                messages.success(request, "Se envió una nueva contraseña a tu correo.")
                return redirect("cuentas:login")
    else:
        form = ResetByUsernameForm()
    return render(request, "cuentas/reset_username.html", {"form": form})


def panel_administrador(request):
    notifs = Notificacion.objects.order_by('-fecha')[:10]
    sin_ver = Notificacion.objects.filter(visto=False).count()
    return render(request, "cuentas/Panel_administrador.html", {
        "notificaciones": notifs,
        "sin_ver": sin_ver
    })

def panel_experto(request):
    notifs = Notificacion.objects.order_by('-fecha')[:10]
    sin_ver = Notificacion.objects.filter(visto=False).count()
    return render(request, "cuentas/Panel_experto.html", {
        "notificaciones": notifs,
        "sin_ver": sin_ver
    })

def panel_tester(request):
    notifs = Notificacion.objects.order_by('-fecha')[:10]
    sin_ver = Notificacion.objects.filter(visto=False).count()
    return render(request, "cuentas/Panel_tester.html", {
        "notificaciones": notifs,
        "sin_ver": sin_ver
    })



def editar_perfil(request):
    """
    Muestra y permite editar la información del usuario que está actualmente en sesión.
    """
    # Recuperar el ID del usuario desde la sesión
    id_usuario = request.session.get('usuario_id')  

    if not id_usuario:
        messages.error(request, "No se encontró el usuario activo en la sesión.")
        return redirect('cuentas:login')

    #Obtener al usuario logeado desde la base de datos
    usuario = Usuario.objects.filter(id_usuario=id_usuario).first()  

    if not usuario:
        messages.error(request, "El usuario no existe en la base de datos.")
        return redirect('cuentas:login')

    #  Procesar formulario
    if request.method == 'POST':
        form = PerfilUsuarioForm(request.POST, instance=usuario)
        if form.is_valid():
            form.save()
            messages.success(request, "Tu información fue actualizada correctamente.")
            return redirect('cuentas:editar_perfil')
    else:
        form = PerfilUsuarioForm(instance=usuario)

    return render(request, 'cuentas/editar_perfil.html', {'form': form})
