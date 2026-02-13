document.addEventListener('DOMContentLoaded', function () {
    const drawCharts = () => {
        try {
            const labels = JSON.parse(document.getElementById('data-edificio-labels').textContent);
            const counts = JSON.parse(document.getElementById('data-edificio-counts').textContent);
            const porcentaje = JSON.parse(document.getElementById('data-porcentaje').textContent);

            // 1. Gráfica de Barras con degradado
            const ctxBar = document.getElementById('edificioChart').getContext('2d');
            const gradBlue = ctxBar.createLinearGradient(0, 0, 0, 250);
            gradBlue.addColorStop(0, '#00d2ff');
            gradBlue.addColorStop(1, '#3a7bd5');

            new Chart(ctxBar, {
                type: 'bar',
                data: {
                    labels: labels,
                    datasets: [{
                        data: counts,
                        backgroundColor: gradBlue,
                        borderRadius: 8,
                        barThickness: 30
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        y: { beginAtZero: true, grid: { color: '#f0f0f0' } },
                        x: { grid: { display: false } }
                    }
                }
            });

            // 2. Gráfica de Dona
            const ctxDona = document.getElementById('usuariosChart').getContext('2d');
            new Chart(ctxDona, {
                type: 'doughnut',
                data: {
                    labels: ['Ocupado', 'Libre'],
                    datasets: [{
                        data: [porcentaje, 100 - porcentaje],
                        backgroundColor: ['#51cf66', '#f1f3f5'],
                        borderWidth: 0
                    }]
                },
                options: {
                    cutout: '80%',
                    responsive: true,
                    maintainAspectRatio: false
                }
            });
        } catch (e) { console.error("Error visual:", e); }
    };

    drawCharts();
});