document.addEventListener('DOMContentLoaded', function() {
    const profSelect = document.getElementById('id_professor_filter');
    const aulaSelect = document.getElementById('id_classroom');
    const materiaSelect = document.getElementById('id_subject');
    
    // Guardamos las opciones originales al cargar
    if (aulaSelect) {
        const todasLasAulas = Array.from(aulaSelect.options);

        // 1. Filtrar Aulas por Profesor
        if (profSelect) {
            profSelect.addEventListener('change', function() {
                const profId = this.value;
                aulaSelect.value = "";
                materiaSelect.value = "";

                aulaSelect.innerHTML = "";
                todasLasAulas.forEach(option => {
                    const optProfId = option.getAttribute('data-profesor');
                    if (profId === "" || optProfId === profId || option.value === "") {
                        aulaSelect.appendChild(option);
                    }
                });
            });
        }

        // 2. Auto-seleccionar Materia al cambiar Aula
        aulaSelect.addEventListener('change', function() {
            const selectedOption = this.options[this.selectedIndex];
            const materiaId = selectedOption.getAttribute('data-materia');
            
            if (materiaId) {
                materiaSelect.value = materiaId;
            } else {
                materiaSelect.value = "";
            }
        });
    }
});