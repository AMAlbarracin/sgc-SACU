// static/js/autoevaluacion_princ.js
// static/js/autoevaluacion_princ.js

// autoevaluacion_princ.js

function handleAutoevaluacionSubmit(e) {
    console.log("📤 Enviando formulario de Autoevaluación...");
    e.preventDefault();
    const form = e.target;
    const formData = new FormData(form);

    fetch(form.action, {
        method: 'POST',
        body: formData,
        headers: { 'X-Requested-With': 'XMLHttpRequest' }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            Swal.fire({
                icon: 'success',
                title: '✅ Registro guardado',
                text: data.message,
                confirmButtonColor: '#0d6efd'
            });
            // Actualizar el contenido dinámicamente
            document.getElementById('main-content').innerHTML = data.html_form;
            initAutoevaluacionForm(); // volver a activar el nuevo formulario
        } 
        else if (data.html_form) {
            // Si hay errores de validación
            document.getElementById('main-content').innerHTML = data.html_form;
            initAutoevaluacionForm();
            Swal.fire({
                icon: 'error',
                title: '❌ Error al guardar',
                text: 'Revisá los campos e intentá nuevamente.',
                confirmButtonColor: '#dc3545'
            });
        } 
        else {
            Swal.fire({
                icon: 'error',
                title: '⚠️ Error',
                text: data.message || 'Hubo un problema al guardar.',
                confirmButtonColor: '#dc3545'
            });
        }
    })
    .catch(error => {
        Swal.fire({
            icon: 'error',
            title: '⚠️ Error inesperado',
            text: 'Hubo un problema al enviar el formulario.',
            confirmButtonColor: '#dc3545'
        });
        console.error('Error:', error);
    });
}

function initAutoevaluacionForm() {
    console.log("🔄 Inicializando formulario de Autoevaluación...");
    const form = document.getElementById('registro-form');
    if (!form) {
        console.warn("⚠️ No se encontró el formulario 'registro-form'.");
        return;
    }

    // Evitar duplicar listeners
    form.removeEventListener('submit', handleAutoevaluacionSubmit);
    form.addEventListener('submit', handleAutoevaluacionSubmit);
}

window.initAutoevaluacionForm = initAutoevaluacionForm;


// Espera a que el DOM esté listo
/*document.addEventListener("DOMContentLoaded", function() {
    const form = document.querySelector("form");  // Toma el formulario de la plantilla

    if (form) {
        form.addEventListener("submit", function(e) {
            e.preventDefault();  // Evita que se recargue la página

            const formData = new FormData(form);

            fetch(form.action, {
                method: "POST",
                body: formData,
                headers: {
                    "X-Requested-With": "XMLHttpRequest" // importante para Django
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // ✅ Mostrar alerta de éxito con SweetAlert2
                    Swal.fire({
                        icon: "success",
                        title: "Registro guardado",
                        text: data.message,
                        confirmButtonColor: "#0d6efd"
                    });

                    // ✅ Reemplaza el contenido del formulario (lo limpia visualmente)
                    document.querySelector("#main-content").innerHTML = data.html_form;

                } else if (data.html_form) {
                    // ⚠️ Mostrar errores del formulario
                    document.querySelector("#main-content").innerHTML = data.html_form;

                    Swal.fire({
                        icon: "error",
                        title: "Error al guardar",
                        text: "Revisá los campos del formulario e intentá nuevamente.",
                        confirmButtonColor: "#dc3545"
                    });
                }
            })
            .catch(error => {
                console.error("Error en la solicitud:", error);
                Swal.fire({
                    icon: "error",
                    title: "Error inesperado",
                    text: "Hubo un problema al enviar el formulario. Intentalo más tarde.",
                    confirmButtonColor: "#dc3545"
                });
            });
        });
    }
});
*/

