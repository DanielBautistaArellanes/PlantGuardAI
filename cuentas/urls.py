from django.urls import path
from . import views

app_name = "cuentas"

urlpatterns = [
    path('login/',    views.login_view, name='login'),
    path('logout/',   views.logout_view, name='logout'),
    path('register/', views.registro_view, name='register'),
    path('password-reset/', views.reset_password_by_username, name='password_reset'),
    path('panel/admin/',   views.panel_administrador, name='dashboard_admin'),
    path('panel/experto/', views.panel_experto,       name='dashboard_experto'),
    path('panel/tester/',  views.panel_tester,        name='dashboard_tester'),
    path('perfil/editar/', views.editar_perfil, name='editar_perfil'),

]

