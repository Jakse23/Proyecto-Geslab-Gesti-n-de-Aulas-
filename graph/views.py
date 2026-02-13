from django.shortcuts import render
from db.models import Classroom, Application, User, Subject
from collections import Counter
import requests

def graph_home(request):
    # Edificio más usado
    aulas = Classroom.objects.all()
    edificios = [aula.location for aula in aulas]
    edificio_counter = Counter(edificios)
    edificio_labels = list(edificio_counter.keys())
    edificio_counts = list(edificio_counter.values())
    edificio_mas_usado = edificio_labels[edificio_counts.index(max(edificio_counts))] if edificio_counts else None

    # Solicitudes
    total_solicitudes = Application.objects.count()

    # Usuarios
    total_usuarios = User.objects.count()
    max_usuarios = 100  # Puedes ajustar este valor según el máximo esperado
    porcentaje_usuarios = round((total_usuarios / max_usuarios) * 100, 2) if max_usuarios else 0

    # --- API de clima ---
    try:
        response = requests.get("https://api.open-meteo.com/v1/forecast?latitude=10.5&longitude=-66.9&current_weather=true", timeout=3)
        data = response.json()
        clima = data['current_weather']
    except Exception:
        clima = None

    context = {
        'edificio_labels': edificio_labels,
        'edificio_counts': edificio_counts,
        'edificio_mas_usado': edificio_mas_usado,
        'total_solicitudes': total_solicitudes,
        'total_usuarios': total_usuarios,
        'porcentaje_usuarios': porcentaje_usuarios,
        'max_usuarios': max_usuarios,
        'clima': clima,  # <-- Añade el clima al contexto
    }
    return render(request, 'graph/graph.html', context)
