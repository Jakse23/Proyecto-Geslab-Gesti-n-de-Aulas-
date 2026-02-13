from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.models import User
from db.models import UserProfile # Importación desde tu app centralizada

def redirect_by_role(user):
    """ Decide a dónde enviar al usuario apenas entra """
    # 
    if user.is_superuser:
        return redirect('/dashboard')  

    try:
        # Si tiene perfil, revisamos su rol (1: Profesor, 2: Estudiante)
        if user.profile.role == 1:
            return redirect('classroom')
        elif user.profile.role == 2:
            return redirect('classroom')
    except Exception:
        # Si por alguna razón no tiene perfil, mándalo a classroom por defecto
        return redirect('classroom')

    return redirect('classroom')

def login_view(request):
    if request.user.is_authenticated:
        return redirect_by_role(request.user)

    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(request, username=u, password=p)
        
        if user is not None:
            login(request, user)
            return redirect_by_role(user)
        else:
            messages.error(request, 'Usuario o contraseña incorrectos.')
            
    return render(request, 'login_register.html')

def register_view(request):
    if request.method == 'POST':
        u = request.POST.get('username')
        e = request.POST.get('email')
        r = request.POST.get('role')
        p1 = request.POST.get('password1')
        p2 = request.POST.get('password2')

        if p1 != p2:
            messages.error(request, "Las contraseñas no coinciden.")
            return render(request, 'login_register.html')

        if User.objects.filter(username=u).exists():
            messages.error(request, "Este usuario ya existe.")
            return render(request, 'login_register.html')

        try:
            # Creamos el usuario y su perfil en 'db'
            new_user = User.objects.create_user(username=u, email=e, password=p1)
            UserProfile.objects.create(user=new_user, role=int(r))
            
            messages.success(request, f"¡Registro exitoso! Ya puedes entrar.")
            return redirect('login')
        except Exception as err:
            messages.error(request, f"Error en el registro: {err}")

    return render(request, 'login_register.html')

def logout_view(request):
    logout(request)
    return redirect('login')