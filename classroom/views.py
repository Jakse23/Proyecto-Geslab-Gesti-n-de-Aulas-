from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
import openpyxl

# Importa tus modelos y formularios
from db.models import Classroom, Subject
from .forms import ClassroomForm

# 1. VISTA PRINCIPAL (GESTIÓN DE AULAS)
@login_required
def classroom(request):
    try:
        # Obtenemos el rol desde el perfil (0: Admin, 1: Profesor, 2: Estudiante)
        user_role = request.user.profile.role
    except Exception:
        user_role = 2  # Estudiante/Invitado por defecto

    query = request.GET.get('name')

    # Filtrado de visualización por rol (Seguridad)
    if request.user.is_superuser or user_role == 0:
        aulas_queryset = Classroom.objects.all()
    elif user_role == 1:
        aulas_queryset = Classroom.objects.filter(professor=request.user)
    else:
        # Estudiantes ven todas las aulas pero no editan
        aulas_queryset = Classroom.objects.all()

    if query:
        aulas_queryset = aulas_queryset.filter(name__icontains=query)

    # Paginación (8 por página)
    paginator = Paginator(aulas_queryset.order_by('name'), 8)
    page_number = request.GET.get("page")
    aulas_page = paginator.get_page(page_number)

    total_aulas = aulas_queryset.count()
    form = ClassroomForm()
    
    # Lógica para cargar datos en el modal de edición si se solicita
    update_id = request.GET.get('update_id')
    update_form = None
    if update_id:
        aula_update = get_object_or_404(Classroom, id=update_id)
        update_form = ClassroomForm(instance=aula_update)

    # PROCESAMIENTO DE FORMULARIOS (POST)
    if request.method == 'POST':
        # CASO A: AGREGAR NUEVA AULA
        if 'add_aula' in request.POST:
            form = ClassroomForm(request.POST)
            if form.is_valid():
                aula = form.save(commit=False)
                # Asegura valor por defecto si no viene en POST
                aula.academic_period = request.POST.get('academic_period') or "2026-I"
                aula.save()
                messages.success(request, "Aula agregada exitosamente.")
                return redirect('/classroom?added=1')
            else:
                messages.error(request, "Error en los datos del formulario.")

        # CASO B: ACTUALIZAR AULA EXISTENTE
        elif 'update_aula' in request.POST:
            aula_id = request.POST.get('aula_id')
            aula = get_object_or_404(Classroom, id=aula_id)
            
            # Actualización de campos directos
            aula.name = request.POST.get('name')
            aula.capacity = request.POST.get('capacity')
            aula.location = request.POST.get('location')
            aula.date = request.POST.get('date')
            aula.time_range = request.POST.get('time_range')
            aula.academic_period = request.POST.get('academic_period')
            
            # --- LÓGICA DE MATERIA (Texto Libre) ---
            subject_name = request.POST.get('subject_name') 
            if subject_name and subject_name.strip():
                subject_obj, _ = Subject.objects.get_or_create(name=subject_name.strip())
                aula.subject = subject_obj
            else:
                aula.subject = None

            # --- LÓGICA DE PROFESOR (Seguridad: Solo IDs válidos) ---
            professor_id = request.POST.get('professor')
            if professor_id and professor_id.isdigit():
                # Verificamos que el usuario asignado sea realmente un profesor (role 1)
                try:
                    prof_user = User.objects.get(id=professor_id, profile__role=1)
                    aula.professor = prof_user
                except User.DoesNotExist:
                    aula.professor = None
                    messages.warning(request, "El usuario seleccionado no es un profesor válido.")
            else:
                aula.professor = None

            aula.save()
            messages.success(request, f"Aula '{aula.name}' actualizada correctamente.")
            return redirect('classroom')

    return render(request, 'classroom.html', {
        'aulas': aulas_page,
        'form': form,
        'total_aulas': total_aulas,
        'update_form': update_form,
        'update_id': update_id,
        'materias': Subject.objects.all(),
        # FILTRO CRÍTICO: Solo pasamos usuarios con rol de Profesor (1) al template
        'profesores': User.objects.filter(profile__role=1) 
    })

# 2. EXPORTAR A EXCEL
def export_classroom_excel(request):
    # Creamos el libro de trabajo y la hoja
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Horario de Aulas"

    # Cabeceras del Excel
    columns = ['Aula', 'Ubicación', 'Capacidad', 'Profesor', 'Materia', 'Fecha/Hora', 'Periodo']
    ws.append(columns)

    # Obtenemos los datos de las aulas
    classrooms = Classroom.objects.all()

    for classroom in classrooms:
        
        professor_name = classroom.professor.get_full_name() if classroom.professor else "Sin asignar"
        
        row = [
            classroom.name,
            classroom.location,
            classroom.capacity,
            professor_name,
            classroom.subject.name if classroom.subject else "N/A",
            classroom.time_range,  
            classroom.academic_period
        ]
        ws.append(row)


    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    response['Content-Disposition'] = 'attachment; filename="Horario_Aulas_2026.xlsx"'
    
    wb.save(response)
    return response


def import_classroom_excel(request):
    if request.method == 'POST' and request.FILES.get('excel_file'):
        excel_file = request.FILES['excel_file']
        try:
            wb = openpyxl.load_workbook(excel_file)
            sheet = wb.active
            count = 0
            
            for row in sheet.iter_rows(min_row=2, values_only=True):
                if not row or row[0] is None: continue
                
                
                name, capacity, location, date, time_range, subject_name = row[:6]
                
                
                subject_obj = None
                if subject_name:
                    subject_obj, _ = Subject.objects.get_or_create(name=str(subject_name).strip())
                
                Classroom.objects.update_or_create(
                    name=str(name).strip(),
                    defaults={
                        'capacity': capacity,
                        'location': location,
                        'date': date,
                        'time_range': time_range,
                        'subject': subject_obj
                    }
                )
                count += 1
            
            messages.success(request, f"Proceso terminado: {count} registros procesados.")
        except Exception as e:
            messages.error(request, f"Error en el archivo Excel: {e}")
            
    return redirect('classroom')


def disable_aula(request, id):
    aula = get_object_or_404(Classroom, id=id)
    if request.method == 'POST':
        aula.delete()
        messages.success(request, "Registro eliminado satisfactoriamente.")
    return redirect('classroom')


def delete_classroom(request, classroom_id):
    aula = get_object_or_404(Classroom, id=classroom_id)
    aula.delete()
    messages.success(request, "Aula eliminada correctamente.")
    return redirect('classroom')  