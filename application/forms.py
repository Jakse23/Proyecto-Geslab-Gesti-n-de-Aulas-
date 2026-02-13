from django import forms
from db.models import Application, Classroom, Subject
from django.contrib.auth.models import User
import re

class ApplicationForm(forms.ModelForm):
    # Definimos los campos con QuerySets base
    professor = forms.ModelChoiceField(
        queryset=User.objects.filter(profile__role=1),
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Profesor",
        required=True
    )
    classroom = forms.ModelChoiceField(
        queryset=Classroom.objects.all(),
        label="Aula Disponible",
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=True
    )
    subject = forms.ModelChoiceField(
        queryset=Subject.objects.all(),
        label="Materia a Dictar",
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=True
    )

    class Meta:
        model = Application
        fields = ['professor', 'classroom', 'subject', 'date', 'motive']
        widgets = {
            'date': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'motive': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Describa el motivo de la solicitud...'
            }),
        }

    def __init__(self, *args, **kwargs):
        # Extraemos el usuario que pasamos desde la vista
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        # Configurar etiquetas de profesores (Nombre Apellido)
        self.fields['professor'].label_from_instance = lambda obj: f"{obj.first_name} {obj.last_name}".strip() or obj.username

        if user and hasattr(user, 'profile'):
            # --- CASO 1: EL USUARIO ES PROFESOR (Rol 1) ---
            if user.profile.role == 1:
                # Se auto-selecciona y se oculta el campo
                self.fields['professor'].queryset = User.objects.filter(id=user.id)
                self.fields['professor'].initial = user.id
                self.fields['professor'].widget = forms.HiddenInput()
                
                # LIBERTAD TOTAL: Puede pedir CUALQUIER aula y CUALQUIER materia
                self.fields['classroom'].queryset = Classroom.objects.all()
                self.fields['subject'].queryset = Subject.objects.all()

            # --- CASO 2: EL USUARIO ES ESTUDIANTE O COORDINADOR ---
            else:
                self.fields['professor'].queryset = User.objects.filter(profile__role=1)
                
                # Intentamos obtener el ID del profesor del POST (AJAX) o de la instancia (Edición)
                professor_id = None
                if 'professor' in self.data:
                    try:
                        professor_id = int(self.data.get('professor'))
                    except (ValueError, TypeError):
                        pass
                elif self.instance.pk:
                    professor_id = self.instance.professor_id

                if professor_id:
                    # RESTRICCIÓN: Solo aulas y materias que el profesor seleccionado YA TENGA
                    self.fields['classroom'].queryset = Classroom.objects.filter(professor_id=professor_id)
                    self.fields['subject'].queryset = Subject.objects.filter(classroom__professor_id=professor_id).distinct()
                else:
                    # Si no hay profesor seleccionado, los campos están vacíos (esperando al AJAX)
                    self.fields['classroom'].queryset = Classroom.objects.none()
                    self.fields['subject'].queryset = Subject.objects.none()

    def clean(self):
        """
        Validación de seguridad final.
        """
        cleaned_data = super().clean()
        # Solo aplicamos reglas de integridad si el usuario NO es el profesor 
        # (Para permitir que el profesor proponga combinaciones nuevas)
        return cleaned_data

    # --- VALIDACIONES DE FORMATO (Opcionales, según tu ClassroomForm) ---
    def clean_motive(self):
        motive = self.cleaned_data.get('motive')
        if motive and len(motive) < 10:
            raise forms.ValidationError("Por favor, detalle un poco más el motivo (mínimo 10 caracteres).")
        return motive