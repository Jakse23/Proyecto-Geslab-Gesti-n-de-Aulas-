document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll('.btn-eliminar-usuario').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      e.preventDefault();
      const form = this.closest('form');
      Swal.fire({
        title: '¿Estás seguro?',
        text: "Esta acción eliminará el usuario de forma permanente.",
        icon: 'warning',
        showCancelButton: true,
        confirmButtonColor: '#007bff',
        cancelButtonColor: '#d33',
        confirmButtonText: 'Sí, eliminar',
        cancelButtonText: 'Cancelar'
      }).then((result) => {
        if (result.isConfirmed) {
          form.submit();
        }
      });
    });
  });

  // Alerta de éxito si la URL contiene ?deleted=1
  if (window.location.search.indexOf('deleted=1') !== -1) {
    Swal.fire({ icon: 'success', title: '¡Usuario eliminado!', confirmButtonColor: '#007bff' });
  }
});
