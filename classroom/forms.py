from django import forms
from db.models import Classroom, Subject
from django.contrib.auth.models import User
import re

class ClassroomForm(forms.ModelForm):
    name = forms.CharField(
        label="Nombre",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': "Ej: A-123"
        })
    )
    
    # Capacidad ajustada a un máximo de 35
    capacity = forms.IntegerField(
        min_value=0,
        max_value=35,  # Límite en el servidor
        label="Capacidad",
        widget=forms.NumberInput(attrs={
            'min': '0', 
            'max': '35', # Límite en el navegador
            'class': 'form-control',
            'placeholder': 'Máximo 35'
        })
    )
    
    location = forms.CharField(
        label="Ubicación",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': "Ej: Edificio-1"
        })
    )
    
    date = forms.DateField(
        label="Fecha",
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )
    
    time_range = forms.CharField(
        label="Horario",
        widget=forms.TextInput(attrs={
            'placeholder': '08:00 am - 12:00 pm',
            'class': 'form-control',
        }),
        initial='08:00 am - 12:00 pm'
    )
    
    subject_name = forms.CharField(
        required=True,
        label="Materia",
        widget=forms.TextInput(attrs={'placeholder': 'Ej: Física', 'class': 'form-control'})
    )
    
    professor = forms.ModelChoiceField(
        queryset=User.objects.none(),
        label="Profesor",
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    
    academic_period = forms.CharField(
        label="Periodo Académico",
        initial="2026-I",
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtra solo usuarios con rol de profesor (1)
        self.fields['professor'].queryset = User.objects.filter(profile__role=1)
        self.fields['professor'].label_from_instance = lambda obj: f"{obj.get_full_name() or obj.username}"

    class Meta:
        model = Classroom
        fields = ['name', 'capacity', 'location', 'date', 'time_range', 'subject_name', 'professor', 'academic_period']

    # --- VALIDACIONES ---

    def clean_capacity(self):
        capacity = self.cleaned_data.get('capacity')
        # Doble verificación de seguridad para el límite de 35
        if capacity and capacity > 35:
            raise forms.ValidationError("La capacidad máxima permitida es de 35 personas.")
        return capacity

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if not re.match(r'^[A-Za-z]\.?-\d{3}$', name or ''):
            raise forms.ValidationError("Formato requerido: 'A-123' o 'A.-123'.")
        return name

    def clean_location(self):
        location = self.cleaned_data.get('location')
        if not re.match(r'^Edificio-(10|[1-9])$', location or ''):
            raise forms.ValidationError("Debe ser entre 'Edificio-1' y 'Edificio-10'.")
        return location

    def save(self, commit=True):
        # Lógica para manejar la materia (Subject) automáticamente
        subject_name = self.cleaned_data.get('subject_name')
        subject, _ = Subject.objects.get_or_create(name=subject_name)
        self.instance.subject = subject
        return super().save(commit=commit)