/**
 * Gestión de Interfaz - Sistema GesLab
 * MODIFICACIÓN: Se eliminan validaciones de fecha para probar el envío de correos.
 */
document.addEventListener('DOMContentLoaded', function() {
    
    const forms = document.querySelectorAll('form');

    forms.forEach(form => {
        form.addEventListener('submit', function() {
            const btn = this.querySelector('button[type="submit"]');

            // Solo aplicamos el efecto de carga si el formulario es válido según el navegador
            // y no es un botón de eliminación (que suele ser inmediato).
            if (btn && !btn.classList.contains('btn-eliminar-solicitud')) {
                
                // Usamos un pequeño delay para permitir que los datos se adjunten al request
                setTimeout(() => {
                    btn.innerHTML = '<i class="fas fa-spinner fa-spin mr-1"></i> Enviando solicitud...';
                    btn.disabled = true;
                    
                    // Nota: Si el internet es lento y el correo tarda, 
                    // el botón se quedará así hasta que el servidor responda.
                }, 50);
            }
        });
    });
});