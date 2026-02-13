from db.models import Classroom

def total_aulas(request):
    return {
        'total_aulas': Classroom.objects.count()
    }
