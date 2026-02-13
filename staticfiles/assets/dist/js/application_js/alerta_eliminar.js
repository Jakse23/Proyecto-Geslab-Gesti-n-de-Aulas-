document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll('.btn-eliminar-solicitud').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      const form = this.closest('form');
      Swal.fire({
        title: '¿Estás seguro?',
        text: "Esta acción eliminará la solicitud de forma permanente.",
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
    Swal.fire({ icon: 'success', title: '¡Solicitud eliminada!', confirmButtonColor: '#007bff' });
  }
});
