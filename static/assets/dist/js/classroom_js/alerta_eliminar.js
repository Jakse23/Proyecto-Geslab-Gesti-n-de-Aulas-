document.addEventListener("DOMContentLoaded", function () {
  // Delegación para todos los botones de eliminar aula
  document.querySelectorAll('.btn-eliminar-aula').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      e.preventDefault();
      const aulaId = this.getAttribute('data-id');
      Swal.fire({
        title: '¿Estás seguro?',
        text: "Esta acción eliminará el aula de forma permanente.",
        icon: 'warning',
        showCancelButton: true,
        confirmButtonColor: '#007bff',
        cancelButtonColor: '#d33',
        confirmButtonText: 'Sí, eliminar',
        cancelButtonText: 'Cancelar'
      }).then((result) => {
        if (result.isConfirmed) {
          // Crea y envía un formulario POST para eliminar
          const form = document.createElement('form');
          form.method = 'POST';
          form.action = `/classroom/disable/${aulaId}/`;
          // Agrega CSRF token
          const csrfToken = document.querySelector('input[name="csrfmiddlewaretoken"]').value;
          const csrfInput = document.createElement('input');
          csrfInput.type = 'hidden';
          csrfInput.name = 'csrfmiddlewaretoken';
          csrfInput.value = csrfToken;
          form.appendChild(csrfInput);
          document.body.appendChild(form);
          form.submit();
        }
      });
    });
  });
});