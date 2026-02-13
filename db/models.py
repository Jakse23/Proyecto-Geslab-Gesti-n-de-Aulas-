from django.db import models
from django.contrib.auth.models import User

class Subject(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name

class Classroom(models.Model):
    name = models.CharField(max_length=100)
    capacity = models.IntegerField()
    location = models.CharField(max_length=100)
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, null=True, blank=True)
    professor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    academic_period = models.CharField(max_length=100, default="2026-I")
    time_range = models.CharField(max_length=50)  # Ejemplo: "08:00-10:00"

    def __str__(self):
        return self.name

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.IntegerField(default=2)  # 0: Coordinador, 1: Profesor, 2: Estudiante

    def __str__(self):
        return f"{self.user.username} - Rol: {self.role}"

class Application(models.Model):
    STATUS_CHOICES = [
        ('Pendiente', 'Pendiente'),
        ('Aceptada', 'Aceptada'),
        ('Rechazada', 'Rechazada'),
    ]
    # Apuntamos al User de Django para que la solicitud sepa quién la hizo
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    classroom = models.ForeignKey(Classroom, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    date = models.DateTimeField()
    motive = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pendiente'
    )
    email = models.CharField(max_length=255, blank=True, default="")
    role = models.IntegerField(default=2)
    first_name = models.CharField(max_length=255, blank=True, default="")
    last_name = models.CharField(max_length=255, blank=True, default="")

    def __str__(self):
        return f"{self.user} - {self.classroom} - {self.status}"

class EmailBox(models.Model):
    subject = models.CharField(max_length=255)
    body = models.TextField()
    # Usamos el User de Django para remitente y destinatario
    sender = models.ForeignKey(
        User, related_name='sent_messages', on_delete=models.SET_NULL, null=True, blank=True
    )
    recipient = models.ForeignKey(
        User, related_name='received_messages', on_delete=models.CASCADE
    )
    sent_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.subject} - {self.recipient.username}"