// static/js/base.js

// Función principal para cargar contenido por AJAX en #main-content
function loadContent(element) {
    console.log("➡️ La función LoadContent() ha sido llamada.");
    let url = element.getAttribute('data-url');
    if (!url) {
        console.error("⚠️ No se encontró el atributo data-url en:", element);
        return;
    }

    console.log("🔗 Cargando contenido desde:", url, typeof url);

    fetch(url)
        .then(response => {
            console.log("Respuesta recibida:", response.status);
            if (!response.ok) {
                throw new Error(`❌ Error en la carga: ${response.statusText}`);
            }
            return response.text();
        })
        .then(html => {
            console.log("🎉 HTML obtenido correctamente. Longitud:", html.length);
            try {
                console.log("⏳ Intentando insertar HTML en #main-content...");

                const mainContentElement = document.getElementById('main-content');
                if (mainContentElement) {
                    mainContentElement.innerHTML = html;
                    // LOG 3: Este debería aparecer DESPUÉS de la inserción exitosa
                    console.log("✅ HTML insertado en #main-content.");
                } else {
                    console.error("❌ Error: No se encontró el elemento con ID 'main-content'.");
                    return; // Si no se encuentra, salimos
                }
  
                const fullUrl = new URL(url, window.location.origin);
                const pathname = fullUrl.pathname;

                console.log("📄 Página cargada:", pathname);

                // IMPORTANTE: Limpiar el JS de la página anterior si existe
                if (window.destroyCurrentPageJs && typeof window.destroyCurrentPageJs === 'function') {
                    window.destroyCurrentPageJs();
                    window.destroyCurrentPageJs = null; // Resetear la referencia
                }
              
                if (pathname.startsWith('/personal/')) {
                    console.log("📦 Ejecutando lógica de formulario personal");
                    if (typeof initPersonalForm === "function") {
                        initPersonalForm();
                        initPersonalListLogic();
                        
                        window.destroyCurrentPageJs = typeof window.destroyPersonalPage === 'function' ? window.destroyPersonalPage : null;
                    } else {
                        console.warn("⚠️ initFormularioPersonal no está definida. Cargando script...");
                        const script = document.createElement('script');
                        script.src = '/static/js/personal_form.js';
                        script.onload = () => {
                            console.log("📜 Script personal_form.js cargado dinámicamente");
                            if (typeof initFormularioPersonal === "function") {
                                initFormularioPersonal();
                                window.destroyCurrentPageJs = typeof window.destroyPersonalPage === 'function' ? window.destroyPersonalPage : null;
                            } else {
                                console.error("❌ initFormularioPersonal sigue sin estar definida.");
                            }
                        };
                        script.onerror = () => {
                            console.error("❌ Error al cargar /static/js/personal_form.js");
                        };
                        document.body.appendChild(script);
                    }    
                } 
                else if (pathname.startsWith('/organizacion/')) { // Nota: Usar 'else if' para exclusividad
                    console.log("📦 Ejecutando lógica de organización");
                    const organigramaDisplay = document.getElementById('organigrama-display');

                    let unitsData = {};
                    let urlsData = {};

                    if (organigramaDisplay) {
                        // PARSEO DE UNITS DATA
                        const unitsJsonString = organigramaDisplay.dataset.unitsJson;
                        if (unitsJsonString) {
                            try {
                                unitsData = JSON.parse(unitsJsonString);
                                console.log("DEBUG: Datos de unidades parseados correctamente.");
                            } catch (e) {
                                console.error("ERROR: No se pudo parsear el JSON de unidades del organigrama:", e);
                                console.error("String JSON problemático (unitsData):", unitsJsonString.substring(0, 200) + '...');
                            }
                        } else {
                            console.warn("ADVERTENCIA: data-units-json no encontrado en #organigrama-display.");
                        }

                        // PARSEO DE URLS DATA (NUEVO)
                        const urlsJsonString = organigramaDisplay.dataset.urlsJson; // Obtener la cadena JSON de las URLs
                        if (urlsJsonString) {
                            try {
                                urlsData = JSON.parse(urlsJsonString); // Parsear la cadena JSON a un objeto JS
                                console.log("DEBUG: Datos de URLs parseados correctamente.");
                            } catch (e) {
                                console.error("ERROR: No se pudo parsear el JSON de URLs del organigrama:", e);
                                console.error("String JSON problemático (urlsData):", urlsJsonString.substring(0, 200) + '...');
                            }
                        } else {
                            console.warn("ADVERTENCIA: data-urls-json no encontrado en #organigrama-display.");
                        }

                    } else {
                        console.error("❌ #organigrama-display no encontrado para inicializar Organigrama.");
                        // Si no se encuentra el contenedor principal, salimos
                        return;
                    }

                    // Llamar a la función de inicialización de organizacion_form.js
                    if (typeof initOrganizacionPage === "function") {
                        initOrganizacionPage(unitsData, urlsData); // Pasa AMBOS objetos ya parseados
                        window.destroyCurrentPageJs = typeof window.destroyOrganizacionPage === 'function' ? window.destroyOrganizacionPage : null;
                    } else {
                        console.warn("⚠️ initOrganizacionPage no está definida. Cargando script organizacion_form.js...");
                        const script = document.createElement('script');
                        script.src = '/static/js/organizacion_form.js';
                        script.onload = () => {
                            console.log("📜 Script organizacion_form.js cargado dinámicamente");
                            if (typeof initOrganizacionPage === "function") {
                                // Después de cargar el script, vuelve a intentar llamar con los datos ya obtenidos
                                initOrganizacionPage(unitsData, urlsData);
                                window.destroyCurrentPageJs = typeof window.destroyOrganizacionPage === 'function' ? window.destroyOrganizacionPage : null;
                            } else {
                                console.error("❌ initOrganizacionPage sigue sin estar definida después de cargar script.");
                            }
                        };
                        script.onerror = () => {
                            console.error("❌ Error al cargar /static/js/organizacion_form.js");
                        };
                        document.body.appendChild(script);
                    }
                } 
                // --- INICIO: Sección para la lógica de Documental ---
                else if (pathname.startsWith('/documental/')) {
                    console.log("📦 Ejecutando lógica de gestión documental");
                    if (typeof initDocumentalPage === "function") {
                        initDocumentalPage();
                        // Si documental_princ.js tiene una función de limpieza, asignarla aquí
                        window.destroyCurrentPageJs = typeof window.destroyDocumentalPage === 'function' ? window.destroyDocumentalPage : null;
                    } else {
                        console.warn("⚠️ initDocumentalPage no está definida. Cargando script documental_princ.js...");
                        const script = document.createElement('script');
                        script.src = '/static/js/documental_princ.js';
                        script.onload = () => {
                            console.log("📜 Script documental_princ.js cargado dinámicamente");
                            if (typeof initDocumentalPage === "function") {
                                initDocumentalPage();
                                window.destroyCurrentPageJs = typeof window.destroyDocumentalPage === 'function' ? window.destroyDocumentalPage : null;
                            } else {
                                console.error("❌ initDocumentalPage sigue sin estar definida después de cargar script.");
                            }
                        };
                        script.onerror = () => {
                            console.error("❌ Error al cargar /static/js/documental_princ.js");
                        };
                        document.body.appendChild(script);
                    }
                }       
                
                // --- INICIO: Sección para la lógica de Procesos ---
                else if (pathname.startsWith('/procesos/')) {
                    console.log("📦 Ejecutando lógica de gestión de procesos");
                    if (typeof initProcesosPage === "function") {
                        initProcesosPage();
                        window.destroyCurrentPageJs = typeof window.destroyProcesosPage === 'function' ? window.destroyProcesosPage : null;
                    } else {
                        console.warn("⚠️ initProcesosPage no está definida. Cargando script procesos_princ.js...");
                        const script = document.createElement('script');
                        script.src = '/static/js/procesos_princ.js';
                        script.onload = () => {
                            console.log("📜 Script procesos_princ.js cargado dinámicamente");
                            if (typeof initProcesosPage === "function") {
                                initProcesosPage();
                                window.destroyCurrentPageJs = typeof window.destroyProcesosPage === 'function' ? window.destroyProcesosPage : null;
                            } else {
                                console.error("❌ initProcesosPage sigue sin estar definida después de cargar script.");
                            }
                        };
                        script.onerror = () => { console.error("❌ Error al cargar /static/js/procesos_princ.js"); };
                        document.body.appendChild(script);
                    }
                }

                // --- INICIO: Sección para la lógica de Autoevaluacion ---
                else if (pathname.startsWith('/autoevaluacion/')) {
                    console.log("📦 Ejecutando lógica de Autoevaluacion");
                    if (typeof initAutoevaluacionForm === "function") {
                        initAutoevaluacionForm();
                        window.destroyCurrentPageJs = typeof window.destroyAutoevaluacionPage === 'function' ? window.destroyAutoevaluacionPage : null;
                    } else {
                        console.warn("⚠️ initAutoevaluacionForm no está definida. Cargando script autoevaluacion_princ.js...");
                        const script = document.createElement('script');
                        script.src = '/static/js/autoevaluacion_princ.js';
                        script.onload = () => {
                            console.log("📜 Script autoevaluacion_princ.js cargado dinámicamente");
                            if (typeof initAutoevaluacionForm === "function") {
                                initAutoevaluacionForm();
                                window.destroyCurrentPageJs = typeof window.destroyAutoevaluacionPage === 'function' ? window.destroyAutoevaluacionPage : null;
                            } else {
                                console.error("❌ initAutoevaluacionForm sigue sin estar definida después de cargar script.");
                            }
                        };
                        script.onerror = () => {
                            console.error("❌ Error al cargar /static/js/autoevaluacion_princ.js");
                        };
                        document.body.appendChild(script);
                    }
                }
                // --- FIN: Sección para la lógica de Autoevaluacion ---
                // ACA PARA SEGUIR AGREGANDO SECCIONES - Fin del if/else if de pathname.startsWith
                                    
                } catch (error) {
                console.error('Error dentro del .then():', error);
            }
        })
        .catch(error => console.error('Error:', error));
    }

// Delegación de eventos global para todos los elementos con data-url
// Esto permite que incluso elementos cargados dinámicamente puedan usar loadContent

//document.addEventListener('click', function (event) {
  //  const element = event.target.closest('[data-url]');
    //if (element) {
      //  event.preventDefault();
        //loadContent(element);
    //}
//});

// Para que esto funcione, los botones de edición de procesos deben tener la clase 'ajax-modal-btn'.
document.addEventListener('click', function (event) {
    const element = event.target.closest('[data-url]');
    
    // Si el elemento existe Y no es un botón de modal (con la clase 'ajax-modal-btn')
    if (element && !element.classList.contains('ajax-modal-btn')&& !element.closest('.modal')) {
        console.log("🚨 Interceptando clic en:", element);
        event.preventDefault();
        loadContent(element);
    } else if (element && element.classList.contains('ajax-modal-btn')) {
        // Opcional: solo para depuración. Si llega aquí, significa que es un botón de modal
        console.log("🔍 Ignorando clic en botón de modal para evitar conflicto.");
    }
});


// Configura jQuery para incluir automáticamente el token en las solicitudes POST
$.ajaxSetup({
    beforeSend: function(xhr, settings) {
        if (!/^GET|HEAD|OPTIONS|TRACE$/i.test(settings.type) && !this.crossDomain) {
            xhr.setRequestHeader("X-CSRFToken", csrftoken);
        }
    }
});

// ------------------------------
// 🔥 COOKIES CSRF  
// ------------------------------
// Función para obtener la cookie CSRF
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim(); 
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}
const csrftoken = getCookie('csrftoken');

// --- Manejo de la funcionalidad de modales ---
$(document).ready(function() {
    // Escuchar clics en los enlaces del sidebar para la carga dinámica
    $('#sidebar-menu').on('click', 'a', function(e) {
        e.preventDefault();
        loadContent(this);
    });

    // Cargar la página inicial al cargar la página por primera vez
    const initialLink = $('#sidebar-menu a[data-url]:first');
    if (initialLink.length) {
        loadContent(initialLink);
    }
    
    // --- LÓGICA CLAVE: Manejo de aria-hidden al abrir/cerrar modales ---
    // Esta es la corrección para el problema de foco y Select2
    const mainContent = $('#main-content');
    
    $(document).on('show.bs.modal', '.modal', function () {
        console.log("➡️ Modal abierto. Ocultando el contenido principal.");
        mainContent.attr('aria-hidden', 'true');
    });

    $(document).on('hidden.bs.modal', '.modal', function () {
        console.log("⬅️ Modal cerrado. Restaurando la visibilidad del contenido principal.");
        mainContent.removeAttr('aria-hidden');
    });
    // --- FIN LÓGICA CLAVE ---

});

// Hacer la función loadContent global
window.loadContent = loadContent;

