document.addEventListener("DOMContentLoaded", function() {
  const form = document.getElementById('addUsuarioForm');
  const addUsuarioModal = $('#addUsuarioModal');

  if (form) {
    form.addEventListener('submit', function(e) {
      e.preventDefault();

      let errors = [];
      const username = form.querySelector('[name="username"]').value.trim();
      const firstName = form.querySelector('[name="first_name"]').value.trim();
      const lastName = form.querySelector('[name="last_name"]').value.trim();
      const email = form.querySelector('[name="email"]').value.trim();
      const password = form.querySelector('[name="password"]').value.trim();
      const role = form.querySelector('[name="role"]').value.trim();

      if (!username) errors.push("El usuario es obligatorio.");
      if (!firstName) errors.push("El nombre es obligatorio.");
      if (!lastName) errors.push("El apellido es obligatorio.");
      if (!email || !/^[^@]+@[^@]+\.[^@]+$/.test(email)) errors.push("Correo electrónico inválido.");
      if (!password) errors.push("La contraseña es obligatoria.");
      if (!role) errors.push("El rol es obligatorio.");

      if (errors.length > 0) {
        Swal.fire({
          icon: 'error',
          title: 'Error en el formulario',
          html: errors.join('<br>'),
          confirmButtonColor: '#007bff'
        });
        return;
      }

      Swal.fire({
        title: '¿Estás seguro?',
        text: "¿Deseas crear este usuario?",
        icon: 'question',
        showCancelButton: true,
        confirmButtonColor: '#007bff',
        cancelButtonColor: '#d33',
        confirmButtonText: 'Sí, crear',
        cancelButtonText: 'Cancelar'
      }).then((result) => {
        if (result.isConfirmed) {
          form.submit();
        }
      });
    });
  }

  // Limpia el formulario al cerrar el modal
  addUsuarioModal.on('hidden.bs.modal', function () {
    if (form) {
      form.reset();
    }
  });

  // Alerta de éxito si la URL contiene ?added=1
  if (window.location.search.indexOf('added=1') !== -1) {
    Swal.fire({ icon: 'success', title: '¡Usuario registrado!', confirmButtonColor: '#007bff' });
  }
});
