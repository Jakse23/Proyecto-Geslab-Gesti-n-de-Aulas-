from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.models import User
# Importamos UserProfile para manejar los roles
from db.models import Application, Classroom, Subject, UserProfile 
from django.db.models import Count
from django.core.paginator import Paginator
from classroom.forms import ClassroomForm
from application.forms import ApplicationForm
import datetime

def base(request):
    total_aulas = Classroom.objects.count()
    total_solicitudes = Application.objects.filter(status="Pendiente").count()
    total_usuarios = User.objects.count()
    return render(request, 'base.html', {
        'total_aulas': total_aulas,
        'total_solicitudes': total_solicitudes,
        'total_usuarios': total_usuarios,
    })

def user_list(request):
    # Trae todos los usuarios y su perfil
    usuarios_list = User.objects.all().select_related('profile').order_by('-is_superuser', '-id')
    
    # Buscador
    name = request.GET.get("name", "")
    if name:
        usuarios_list = usuarios_list.filter(
            first_name__icontains=name
        ) | usuarios_list.filter(
            last_name__icontains=name
        ) | usuarios_list.filter(
            username__icontains=name
        )

    # Lógica de POST (Eliminar y Crear)
    if request.method == "POST":
        # 1. ELIMINAR
        delete_user_id = request.POST.get("delete_user_id")
        if delete_user_id:
            user_to_del = User.objects.filter(id=delete_user_id).first()
            # Evitar que el superusuario se borre a sí mismo
            if user_to_del and not user_to_del.is_superuser:
                user_to_del.delete()
                messages.success(request, "Usuario eliminado correctamente.")
            return redirect('user_list')

        # 2. CREAR USUARIO (Desde el Modal)
        username = request.POST.get("username")
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        email = request.POST.get("email")
        password = request.POST.get("password")
        role = int(request.POST.get("role", 2))

        if User.objects.filter(username=username).exists():
            messages.error(request, "El nombre de usuario ya existe.")
        else:
            # Creamos el usuario en la tabla de Django
            new_user = User.objects.create_user(
                username=username,
                first_name=first_name,
                last_name=last_name,
                email=email,
                password=password
            )
            # Creamos el perfil en tu tabla 'db' para asignar el ROL
            UserProfile.objects.create(user=new_user, role=role)
            messages.success(request, f"Usuario {username} creado con éxito.")
            
        return redirect('user_list')

    # Paginación
    paginator = Paginator(usuarios_list, 8)
    page_number = request.GET.get("page")
    usuarios_page = paginator.get_page(page_number)
    
    return render(request, 'user.html', {
        'usuarios': usuarios_page,
        'total_usuarios': usuarios_list.count(),
    })

def application(request):
    application_list = Application.objects.all().order_by('-date')
    name = request.GET.get("name", "")
    if name:
        application_list = application_list.filter(
            first_name__icontains=name
        ) | application_list.filter(
            last_name__icontains=name
        )
    
    paginator = Paginator(application_list, 8)
    page_number = request.GET.get("page")
    application_page = paginator.get_page(page_number)
    
    aulas = Classroom.objects.all()
    materias = Subject.objects.all()
    error_message = None
    form = ApplicationForm(request.POST or None)

    if request.method == "POST":
        action = request.POST.get("action")
        solicitud_id = request.POST.get("solicitud_id")

        if action == "accept" and solicitud_id:
            solicitud = Application.objects.filter(id=solicitud_id).first()
            if solicitud:
                solicitud.status = "Aceptada"
                solicitud.save()
                if not User.objects.filter(email=solicitud.email).exists():
                    # Crear usuario y su perfil
                    u = User.objects.create_user(
                        username=solicitud.email.split('@')[0],
                        first_name=solicitud.first_name,
                        last_name=solicitud.last_name,
                        email=solicitud.email,
                        password="123456"
                    )
                    UserProfile.objects.create(user=u, role=solicitud.role)
            return redirect('application')

        elif action == "reject" and solicitud_id:
            Application.objects.filter(id=solicitud_id).update(status="Rechazada")
            return redirect('application')

        elif action == "delete" and solicitud_id:
            Application.objects.filter(id=solicitud_id).delete()
            return redirect('application')

        elif action == "create":
            if form.is_valid():
                solicitud = form.save(commit=False)
                solicitud.status = "Pendiente"
                solicitud.save()
                return redirect('application')

    return render(request, 'application.html', {
        'application': application_page,
        'aulas': aulas,
        'materias': materias,
        'form': form,
        'error_message': error_message,
    })

def classroom(request):
    aulas = Classroom.objects.all()
    name = request.GET.get("name", "")
    if name:
        aulas = aulas.filter(name__icontains=name)
        
    paginator = Paginator(aulas, 8)
    page_number = request.GET.get("page")
    aulas_page = paginator.get_page(page_number)

    form = ClassroomForm(request.POST or None)
    if request.method == "POST" and "add_aula" in request.POST:
        if form.is_valid():
            form.save()
            return redirect('classroom')

    return render(request, 'classroom.html', {
        'aulas': aulas_page,
        'form': form,
    })