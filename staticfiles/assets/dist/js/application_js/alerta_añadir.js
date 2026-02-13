document.addEventListener("DOMContentLoaded", function() {
    const form = document.getElementById('addSolicitudForm');
    const addSolicitudModal = $('#addSolicitudModal');

    if (form) {
        form.addEventListener('submit', function(e) {
            e.preventDefault();

            let errors = [];
            // Validaciones de los campos que QUEDAN en el formulario
            const classroom = form.querySelector('[name="classroom"]').value;
            const subject = form.querySelector('[name="subject"]').value;
            const date = form.querySelector('[name="date"]').value.trim();
            const motive = form.querySelector('[name="motive"]').value.trim();

            if (!classroom) errors.push("Debes seleccionar un aula.");
            if (!subject) errors.push("Debes seleccionar una materia.");
            if (!date) errors.push("La fecha y hora son obligatorias.");
            if (!motive) errors.push("El motivo es obligatorio.");

            if (errors.length > 0) {
                Swal.fire({
                    icon: 'error',
                    title: 'Campos incompletos',
                    html: errors.join('<br>'),
                    confirmButtonColor: '#007bff'
                });
                return;
            }

            Swal.fire({
                title: '¿Confirmar solicitud?',
                text: "Se enviará la petición a coordinación con tus datos de perfil.",
                icon: 'question',
                showCancelButton: true,
                confirmButtonColor: '#007bff',
                cancelButtonColor: '#d33',
                confirmButtonText: 'Sí, enviar',
                cancelButtonText: 'Cancelar'
            }).then((result) => {
                if (result.isConfirmed) {
                    // Ahora sí enviamos el formulario
                    form.submit();
                }
            });
        });
    }

    // Limpieza de URL (para evitar repetir alertas al recargar con F5)
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.has('added')) {
        const cleanUrl = window.location.origin + window.location.pathname;
        window.history.replaceState({}, document.title, cleanUrl);
    }
});