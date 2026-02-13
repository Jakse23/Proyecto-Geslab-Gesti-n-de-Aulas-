document.addEventListener("DOMContentLoaded", function() {
  const form = document.getElementById('addAulaForm');
  const addAulaModal = $('#addAulaModal');

  if (form) {
    form.addEventListener('submit', function(e) {
      e.preventDefault();

      let errors = [];
      // Validaciones personalizadas
      const name = form.querySelector('[name="name"]').value.trim();
      if (!/^[A-Za-z]-\d{3}$/.test(name)) {
        errors.push("El nombre debe tener el formato 'A-123'.");
      }
      const location = form.querySelector('[name="location"]').value.trim();
      if (!/^Edificio-(10|[1-9])$/.test(location)) {
        errors.push("La ubicación debe tener el formato 'Edificio-1' a 'Edificio-10'.");
      }
      const capacity = form.querySelector('[name="capacity"]').value.trim();
      if (!/^\d+$/.test(capacity) || parseInt(capacity) < 0) {
        errors.push("La capacidad debe ser un número mayor o igual a 0.");
      }
      const date = form.querySelector('[name="date"]').value.trim();
      if (!date) {
        errors.push("La fecha es obligatoria.");
      }
      const timeRange = form.querySelector('[name="time_range"]').value.trim();
      if (!timeRange) {
        errors.push("El horario es obligatorio.");
      }
      const subjectName = form.querySelector('[name="subject_name"]').value.trim();
      if (!subjectName) {
        errors.push("La materia es obligatoria.");
      }
      if (errors.length > 0) {
        Swal.fire({
          icon: 'error',
          title: 'Error en el formulario',
          html: errors.join('<br>'),
          confirmButtonColor: '#007bff'
        });
        return;
      }

      // SweetAlert de confirmación
      Swal.fire({
        title: '¿Estás seguro?',
        text: "¿Deseas guardar esta aula?",
        icon: 'question',
        showCancelButton: true,
        confirmButtonColor: '#007bff',
        cancelButtonColor: '#d33',
        confirmButtonText: 'Sí, guardar',
        cancelButtonText: 'Cancelar'
      }).then((result) => {
        if (result.isConfirmed) {
          form.submit();
        }
      });
    });
  }

  // Al cerrar el modal, limpia el formulario
  addAulaModal.on('hidden.bs.modal', function () {
    if (form) {
      form.reset();
    }
  });
});