from django.contrib import messages
from django.shortcuts import redirect, render
from db.models import User

def user_list(request):
    usuarios = User.objects.all()
    total_usuarios = usuarios.count()

    if request.method == 'POST':
        if 'delete_user_id' in request.POST:
            # Eliminar usuario
            user_id = request.POST.get('delete_user_id')
            # Aquí va tu lógica para eliminar el usuario
            # Por ejemplo:
            try:
                user = User.objects.get(id=user_id)
                user.delete()
                messages.success(request, "Usuario eliminado correctamente.")
            except User.DoesNotExist:
                messages.error(request, "El usuario no existe.")
            return redirect('user_list')
        else:
            # Agregar usuario
            # Aquí va tu lógica para agregar el usuario
            # Por ejemplo:
            username = request.POST.get('username')
            first_name = request.POST.get('first_name')
            last_name = request.POST.get('last_name')
            email = request.POST.get('email')
            password = request.POST.get('password')
            role = request.POST.get('role')
            User.objects.create(
                username=username,
                first_name=first_name,
                last_name=last_name,
                email=email,
                password=password,
                role=role
            )
            messages.success(request, "Usuario agregado correctamente.")
            return redirect('user_list')

    return render(request, 'user.html', {
        'usuarios': usuarios,
        'total_usuarios': total_usuarios
    })
