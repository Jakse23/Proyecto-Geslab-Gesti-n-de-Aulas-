from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import send_mail
from django.conf import settings
from django.contrib import messages
from db.models import Application, Classroom, Subject
from .forms import ApplicationForm
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, JsonResponse
from django.db.models import Q # <--- IMPORTANTE: Necesario para el filtro doble

@login_required
def application(request):
    try:
        user_role = request.user.profile.role
    except Exception:
        user_role = 2 

    if request.method == "POST":
        action = request.POST.get("action")
        solicitud_id = request.POST.get("solicitud_id")

        if action == "create":
            return crear_solicitud(request)

        # Acciones para Coordinador o Superusuario
        if request.user.is_superuser or user_role == 0:
            solicitud = get_object_or_404(Application, id=solicitud_id)
            
            if action == "accept":
                solicitud.status = "Aceptada"
                solicitud.save()
                
                Classroom.objects.create(
                    name=solicitud.classroom.name,
                    location=solicitud.classroom.location,
                    capacity=solicitud.classroom.capacity,
                    professor=solicitud.user,  
                    subject=solicitud.subject,
                    time_range=solicitud.date.strftime('%d/%m/%Y %H:%M'),
                    academic_period="2026-I"
                )

                enviar_notificacion_estado(solicitud, "Aceptada")
                messages.success(request, f"✅ Solicitud aceptada. Aula asignada al profesor {solicitud.user.last_name}.")
                
            elif action == "reject":
                solicitud.status = "Rechazada"
                solicitud.save()
                enviar_notificacion_estado(solicitud, "Rechazada")
                messages.warning(request, "🚫 Solicitud rechazada.")
                
            elif action == "delete":
                solicitud.delete()
                messages.success(request, "🗑️ Registro eliminado.")
                
            return redirect('application')

    # --- Lógica de listado (GET) CORREGIDA ---
    query = request.GET.get('name')
    if request.user.is_superuser or user_role == 0:
        base_query = Application.objects.all()
    else:
        # CAMBIO CLAVE: Filtramos por el correo del estudiante O por el usuario (profesor)
        # Esto permite que el estudiante vea lo que envió usando su email como identificador
        base_query = Application.objects.filter(
            Q(email=request.user.email) | Q(user=request.user)
        ).distinct()

    if query:
        application_list = base_query.filter(first_name__icontains=query).order_by('-id')
    else:
        application_list = base_query.order_by('-id')

    form = ApplicationForm(user=request.user)

    context = {
        'application': application_list,
        'aulas': Classroom.objects.all(),
        'materias': Subject.objects.all(),
        'form': form,
        'user_role': user_role,
    }
    return render(request, 'application.html', context)

def crear_solicitud(request):
    if request.method == 'POST':
        form = ApplicationForm(request.POST, user=request.user)
        if form.is_valid():
            try:
                solicitud = form.save(commit=False)
                profesor_responsable = form.cleaned_data.get('professor')
                solicitud.user = profesor_responsable
                
                solicitante = request.user
                solicitud.first_name = solicitante.first_name if solicitante.first_name else solicitante.username
                solicitud.last_name = solicitante.last_name
                solicitud.email = solicitante.email
                solicitud.status = "Pendiente"
                
                try:
                    solicitud.role = solicitante.profile.role
                except:
                    solicitud.role = 2
                
                solicitud.save()
                enviar_alerta_coordinador(solicitud, solicitante)
                
                messages.success(request, "✨ ¡Solicitud enviada con éxito!")
                return redirect('/application/?added=1')
            except Exception as e:
                messages.error(request, f"Error al procesar: {e}")
        else:
            return application_con_errores(request, form)
            
    return redirect('application')

def application_con_errores(request, form_con_errores):
    try:
        user_role = request.user.profile.role
    except:
        user_role = 2
    
    # Aplicamos el mismo filtro Q aquí para consistencia
    if request.user.is_superuser or user_role == 0:
        base_query = Application.objects.all()
    else:
        base_query = Application.objects.filter(
            Q(email=request.user.email) | Q(user=request.user)
        ).distinct()

    context = {
        'application': base_query.order_by('-id'),
        'aulas': Classroom.objects.all(),
        'materias': Subject.objects.all(),
        'form': form_con_errores,
        'user_role': user_role,
    }
    return render(request, 'application.html', context)

# --- SISTEMA DE NOTIFICACIONES ---

def enviar_alerta_coordinador(solicitud, solicitante):
    coordinadores = User.objects.filter(is_superuser=True) | User.objects.filter(profile__role=0)
    emails = [c.email for c in coordinadores if c.email]
    
    if emails:
        mensaje = (
            f"Nueva solicitud de laboratorio:\n\n"
            f"SOLICITANTE: {solicitante.get_full_name() or solicitante.username}\n"
            f"PARA EL PROFESOR: {solicitud.user.get_full_name()}\n"
            f"AULA: {solicitud.classroom.name}\n"
            f"MATERIA: {solicitud.subject.name}\n"
            f"MOTIVO: {solicitud.motive}\n"
        )
        send_mail("GesLab: Nueva Solicitud", mensaje, settings.EMAIL_HOST_USER, emails, fail_silently=True)

def enviar_notificacion_estado(solicitud, estado):
    if solicitud.email:
        send_mail(
            f"GesLab: Solicitud {estado}",
            f"Estimado(a) {solicitud.first_name},\n\nSu solicitud para el profesor {solicitud.user.last_name} ha sido {estado.lower()}.",
            settings.EMAIL_HOST_USER, [solicitud.email], fail_silently=True
        )

def get_professor_data(request):
    professor_id = request.GET.get('professor_id')
    data = {'classrooms': [], 'subjects': [], 'email': ''}
    if professor_id:
        classrooms = Classroom.objects.filter(professor_id=professor_id)
        subjects = Subject.objects.filter(classroom__professor_id=professor_id).distinct()
        professor = User.objects.filter(id=professor_id).first()
        data['classrooms'] = [{'id': c.id, 'name': c.name} for c in classrooms]
        data['subjects'] = [{'id': s.id, 'name': s.name} for s in subjects]
        data['email'] = professor.email if professor else ''
    return JsonResponse(data)