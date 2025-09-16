document.addEventListener('DOMContentLoaded', function() {
    const entradaBtn = document.getElementById('entrada');
    const salidaBtn = document.getElementById('salida');
    const empleadoSelect = document.getElementById('empleado');
    const confirmacion = document.getElementById('confirmacion');

    function marcar(tipo) {
        const empleado_id = empleadoSelect.value;
        fetch('/marcar', {
            method: 'POST',
            headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
            body: `empleado_id=${empleado_id}&tipo=${tipo}`
        })
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                confirmacion.textContent = `¡${tipo === 'entrada' ? 'Entrada' : 'Salida'} registrada a las ${data.hora}!`;
                confirmacion.classList.add('mostrar');
                confirmacion.style.display = 'block';
                setTimeout(() => {
                    confirmacion.classList.remove('mostrar');
                    confirmacion.style.display = 'none';
                }, 2000);
            }
        });
    }

    entradaBtn.addEventListener('click', function() {
        marcar('entrada');
        entradaBtn.blur();
    });
    salidaBtn.addEventListener('click', function() {
        marcar('salida');
        salidaBtn.blur();
    });
});
