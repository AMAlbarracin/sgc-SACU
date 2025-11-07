/**
 * ------------------------------------------------------------------------------------------------------------------
 * Archivo JS unificado para la gestión de Procesos, Subprocesos y Funciones
 * ------------------------------------------------------------------------------------------------------------------
 *
 * Este script maneja la lógica de la página de procesos, incluyendo:
 * 1. La inicialización y destrucción de la página.
 * 2. La lógica para los modales de CREACIÓN (Proceso, Subproceso, Función).
 * 3. La lógica unificada para los modales de EDICIÓN y ELIMINACIÓN.
 * 4. La sincronización de los selectores jerárquicos (Select2 encadenado).
 * 5. La gestión de peticiones AJAX y mensajes de feedback al usuario.
 *
 * Se ha estandarizado el uso de Select2 con el tema 'bootstrap-5' para una apariencia consistente.
 */


// --- Funciones de utilidad ---

/**
 * Función para obtener el valor de una cookie por su nombre. Es crucial para las peticiones POST de AJAX que requieren el token CSRF.
 * @param {string} name - El nombre de la cookie a buscar.
 * @returns {string|null} El valor de la cookie o null si no se encuentra.
 */
/*function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.startsWith(name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}*/

/**
 * Muestra u oculta el campo de unidad responsable en función del valor seleccionado en el campo superior.
 * Esto es para la lógica jerárquica.
 * @param {object} parentContainer - El objeto jQuery del contenedor padre del selector.
 */
function toggleUnidadResponsable(parentContainer) {
    const selectedValue = parentContainer.find('select').val();
    const nextContainer = parentContainer.next('.form-group');

    if (nextContainer.length) {
        if (selectedValue) {
            nextContainer.show();
            nextContainer.find('select').prop('disabled', false);
        } else {
            nextContainer.hide();
            nextContainer.find('select').val(null).trigger('change').prop('disabled', true);
        }
    }
}

/**
 * Lógica para inicializar el Select2 y adjuntar los listeners de cambio
 * para los selectores jerárquicos de unidad responsable.
 * @param {object} modalContainer - El objeto jQuery del modal o contenedor que tiene los selectores.
 */
function setupUnidadResponsableLogic(modalContainer) {
    const hierarchySelectors = [
        '#id_secretaria_responsable',
        '#id_instituto_responsable',
        '#id_direccion_responsable',
        '#id_departamento_responsable'
    ];

    hierarchySelectors.forEach(selector => {
        const $selector = modalContainer.find(selector);
        
        // Adjuntar el listener para cuando el valor cambia.
        $selector.off('change.unidad').on('change.unidad', function() {
            const parentContainer = $(this).closest('.form-group');
            toggleUnidadResponsable(parentContainer);
        });

        // Llamar a la función al cargar el modal para establecer el estado inicial.
        $selector.each(function() {
            toggleUnidadResponsable($(this).closest('.form-group'));
        });
    });
}

/**
 * Muestra una alerta de SweetAlert2 con un mensaje de éxito.
 * @param {string} title - El título de la alerta.
 * @param {string} text - El mensaje de la alerta.
 */
function showSuccessAlert(title, text) {
    Swal.fire({
        title: title,
        text: text,
        icon: 'success',
        confirmButtonText: 'Aceptar'
    });
}

/**
 * Muestra una alerta de SweetAlert2 con un mensaje de error.
 * @param {string} title - El título de la alerta.
 * @param {string} text - El mensaje de la alerta.
 */
function showErrorAlert(title, text) {
    Swal.fire({
        title: title,
        text: text,
        icon: 'error',
        confirmButtonText: 'Aceptar'
    });
}


function recargarVistaProcesos() {
    const procesosLink = document.querySelector('a[data-url*="/procesos/"]');
    if (procesosLink && typeof window.loadContent === 'function') {
        window.loadContent(procesosLink);
    } else {
        console.warn("⚠️ No se pudo recargar dinámicamente, se recarga la página.");
        window.location.reload();
    }
}

/**
 * Inicializa Select2 en los elementos del formulario si existen.
 * @param {object} container - El objeto jQuery del contenedor donde se inicializarán los selectores.
 */
function initializeSelect2(container) {
    const $container = $(container); // fuerza a jQuery incluso si era HTMLElement o selector string

    if (!$container.length) {
        console.warn('initializeSelect2: contenedor no encontrado o vacío.', container);
        return;
    }

    $container.find('.form-control-select2').each(function () {
        $(this).select2({
            theme: "bootstrap-5",
            dropdownParent: $container,
            width: '100%'
        });
    });
}

// --- Lógica General de la Página ---
// Función principal de inicialización para la página de Procesos
function initProcesosPage() {
    console.log("🚀 Inicializando la página de Gestión de Procesos.");
    initProcesoModal();
    initSubProcesoModal();
    initFuncionModal();
    initUnifiedModals();

    // ----------------- Funcionalidad de Expandir/Colapsar -----------------

    const expandAllBtn = document.getElementById('expandAllBtn');
    const collapseAllBtn = document.getElementById('collapseAllBtn');

    // Escucha el evento de clic en el botón 'Expandir Todo'
    if (expandAllBtn) {
        expandAllBtn.addEventListener('click', () => {
            // Selecciona todos los elementos de acordeón colapsados
            const collapsedItems = document.querySelectorAll('.accordion-collapse:not(.show)');
            collapsedItems.forEach(item => {
                // Usa la API de Bootstrap para mostrar cada acordeón
                const bsCollapse = new bootstrap.Collapse(item, {
                    toggle: true
                });
            });
        });
    }

    // Escucha el evento de clic en el botón 'Colapsar Todo'
    if (collapseAllBtn) {
        collapseAllBtn.addEventListener('click', () => {
            // Selecciona todos los elementos de acordeón expandidos
            const expandedItems = document.querySelectorAll('.accordion-collapse.show');
            expandedItems.forEach(item => {
                // Usa la API de Bootstrap para ocultar cada acordeón
                const bsCollapse = new bootstrap.Collapse(item, {
                    toggle: true
                });
            });
        });
    }

     // ---------------------- Funcionalidad de Filtro Multinivel Robusta ----------------------

    const filterInput = document.getElementById('filterInput');
    
    // Este selector ahora incluye todos los elementos que queremos filtrar:
    // Los acordeones principales (secretarías, procesos) y los elementos de lista (subprocesos, funciones).
    const allSearchableItems = document.querySelectorAll(
        '.accordion-item, .list-group-item-subproceso, .list-group-item-funcion'
    );

    if (filterInput) {
        filterInput.addEventListener('input', (e) => {
            const searchTerm = e.target.value.toLowerCase().trim();

            if (searchTerm === '') {
                // Si el campo de búsqueda está vacío, mostramos todos los elementos.
                allSearchableItems.forEach(item => {
                    item.style.display = '';
                });
                return;
            }

            // Oculta todos los elementos al inicio del filtrado.
            allSearchableItems.forEach(item => {
                item.style.display = 'none';
            });

            // Itera sobre todos los elementos filtrables para encontrar coincidencias.
            allSearchableItems.forEach(item => {
                // Primero intentamos obtener el texto del atributo `data-search-term`.
                let textToSearch = item.getAttribute('data-search-term');
                
                // Si no existe, buscamos el texto dentro del elemento para los subprocesos y funciones.
                // Para los acordeones, obtenemos el texto del botón.
                if (!textToSearch) {
                    const button = item.querySelector('.accordion-button');
                    textToSearch = (button ? button.textContent : item.textContent).toLowerCase();
                } else {
                    textToSearch = textToSearch.toLowerCase();
                }

                // Si el texto del elemento actual coincide con el término de búsqueda.
                if (textToSearch.includes(searchTerm)) {
                    // Muestra el elemento que coincidió.
                    item.style.display = '';

                    // Lógica para mostrar y expandir a los elementos padres.
                    // Recorremos el árbol del DOM hacia arriba.
                    let parent = item.parentNode;
                    while (parent) {
                        // Busca el 'accordion-item' más cercano para mostrar.
                        const parentAccordionItem = parent.closest('.accordion-item');
                        if (!parentAccordionItem) {
                            break; // Se detiene si ya no hay más padres de acordeón.
                        }
                        
                        // Muestra el padre del acordeón.
                        parentAccordionItem.style.display = '';
                        
                        // Expande el contenido del acordeón padre si no está expandido.
                        const parentCollapse = parentAccordionItem.querySelector('.accordion-collapse');
                        if (parentCollapse && !parentCollapse.classList.contains('show')) {
                            parentCollapse.classList.add('show');
                        }

                        // Sube al siguiente nivel de padre.
                        parent = parentAccordionItem.parentNode;
                    }
                }
            });
        });
    }
}

// Función de limpieza (si es necesaria para esta página)
function destroyProcesosPage() {
    console.log("🧹 Destruyendo la lógica de la página de Gestión de Procesos.");
    $('.form-control-select2').each(function() {
        if ($(this).data('select2')) {
            $(this).select2('destroy');
        }
    });
    // Limpiar los listeners de la nueva lógica de edición/eliminación
    $(document).off('click', '.ajax-edit-btn');
    $(document).off('submit', '#proceso-modal-form');
    $(document).off('click', '.ajax-delete-btn');
    $(document).off('click', '#confirmDeleteBtn');
}

// Hacemos las funciones disponibles globalmente si se cargan dinámicamente
window.initProcesosPage = initProcesosPage;
window.destroyProcesosPage = destroyProcesosPage;

/**
 * ------------------------------------------------------------------------------------------------------------------
 * Lógica para los Modales de Creación (Proceso, Subproceso, Función)
 * ------------------------------------------------------------------------------------------------------------------
 */

// Lógica para el Modal de Proceso (CREAR)
function initProcesoModal() {
    const addProcesoModal = $('#addProcesoModal');
    const modalBody = $('#proceso-modal-body');
    const saveProcesoBtn = $('#saveProcesoBtn');

    if (!addProcesoModal.length) return;

    addProcesoModal.on('show.bs.modal', function () {
        modalBody.html('<p>Cargando formulario...</p>');
        $.get('/procesos/crear_proceso_modal_ajax/')
            .done(function (html) {
                modalBody.html(html);
                initializeSelect2(modalBody);
                setupUnidadResponsableLogic(modalBody);
            })
            .fail(function (jqXHR) {
                console.error("Error al cargar el formulario de proceso:", jqXHR.responseText);
                modalBody.html('<p class="text-danger">Error al cargar el formulario.</p>');
            });
    });

    saveProcesoBtn.on('click', function () {
        const form = modalBody.find('form');
        if (!form.length) return;
        const formData = new FormData(form[0]);

        $.ajax({
            url: form.attr('action'),
            method: 'POST',
            data: formData,
            processData: false,
            contentType: false,
            headers: { 'X-CSRFToken': getCookie('csrftoken') },
            success: function (response) {
                if (response.success) {
                    addProcesoModal.modal('hide');
                    showSuccessAlert('¡Éxito!', 'Proceso guardado correctamente.');
                    recargarVistaProcesos();
                } else {
                    modalBody.html(response.html);
                    initializeSelect2(modalBody);
                    setupUnidadResponsableLogic(modalBody);
                }
            },
            error: function (xhr) {
                console.error("Error al guardar el proceso:", xhr.responseText);
                modalBody.html('<p class="text-danger">Error al guardar el proceso. Intente nuevamente.</p>');
            }
        });
    });
}

// Lógica para el Modal de Subproceso (CREAR)
function initSubProcesoModal() {
    const addSubProcesoModal = $('#addSubProcesoModal');
    const modalBody = $('#subproceso-modal-body');
    const saveSubProcesoBtn = $('#saveSubProcesoBtn');

    if (!addSubProcesoModal.length) return;

    addSubProcesoModal.on('show.bs.modal', function () {
        modalBody.html('<p>Cargando formulario...</p>');
        $.get('/procesos/crear_subproceso_modal_ajax/')
            .done(function (html) {
                modalBody.html(html);
                initializeSelect2(modalBody);
                setupUnidadResponsableLogic(modalBody);
            })
            .fail(function (jqXHR) {
                console.error("Error al cargar el formulario de subproceso:", jqXHR.responseText);
                modalBody.html('<p class="text-danger">Error al cargar el formulario.</p>');
            });
    });

    saveSubProcesoBtn.on('click', function () {
        const form = modalBody.find('form');
        if (!form.length) return;
        const formData = new FormData(form[0]);

        $.ajax({
            url: form.attr('action'),
            method: 'POST',
            data: formData,
            processData: false,
            contentType: false,
            headers: { 'X-CSRFToken': getCookie('csrftoken') },
            success: function (response) {
                if (response.success) {
                    addSubProcesoModal.modal('hide');
                    showSuccessAlert('¡Éxito!', 'Subproceso guardado correctamente.');
                    recargarVistaProcesos();
                } else {
                    modalBody.html(response.html);
                    initializeSelect2(modalBody);
                    setupUnidadResponsableLogic(modalBody);
                }
            },
            error: function (xhr) {
                console.error("Error al guardar el subproceso:", xhr.responseText);
                modalBody.html('<p class="text-danger">Error al guardar el subproceso. Intente nuevamente.</p>');
            }
        });
    });
}

// Lógica para el Modal de Función (CREAR)
function initFuncionModal() {
    const addFuncionModal = $('#addFuncionModal');
    const modalBody = $('#funcion-modal-body');
    const saveFuncionBtn = $('#saveFuncionBtn');

    if (!addFuncionModal.length) return;

    addFuncionModal.on('show.bs.modal', function () {
        modalBody.html('<p>Cargando formulario...</p>');
        $.get('/procesos/crear_funcion_modal_ajax/')
            .done(function (html) {
                modalBody.html(html);
                initializeSelect2(modalBody);

                const procesoSelector = modalBody.find('#id_proceso_selector');
                const subprocesoSelect = modalBody.find('#id_subproceso_padre');
                const initialProcesoSelectorValue = procesoSelector.val();
                const initialSubprocesoSelectValue = subprocesoSelect.val();

                procesoSelector.on('change', function() {
                    const procesoId = $(this).val();
                    subprocesoSelect.empty().append($('<option></option>').val('').text('---------')).trigger('change');
                    
                    if (procesoId) {
                        $.get('/procesos/get_subprocesos_ajax/', { proceso_id: procesoId })
                            .done(function(data) {
                                $.each(data.subprocesos, function(key, value) {
                                    subprocesoSelect.append($('<option></option>').val(value.id).text(value.text));
                                });
                                // Restaurar el valor del subproceso si es válido para las nuevas opciones
                                const subprocesoFound = data.subprocesos.some(sp => String(sp.id) === String(initialSubprocesoSelectValue));
                                if (initialSubprocesoSelectValue && subprocesoFound) {
                                    subprocesoSelect.val(initialSubprocesoSelectValue).trigger('change');
                                }
                            });
                    }
                });

                if (initialProcesoSelectorValue) {
                    procesoSelector.val(initialProcesoSelectorValue).trigger('change');
                }
            })
            .fail(function (jqXHR) {
                console.error("Error al cargar el formulario de función:", jqXHR.responseText);
                modalBody.html('<p class="text-danger">Error al cargar el formulario.</p>');
            });
    });

    saveFuncionBtn.on('click', function () {
        const form = modalBody.find('form');
        if (!form.length) return;
        const formData = new FormData(form[0]);

        $.ajax({
            url: form.attr('action'),
            method: 'POST',
            data: formData,
            processData: false,
            contentType: false,
            headers: { 'X-CSRFToken': getCookie('csrftoken') },
            success: function (response) {
                if (response.success) {
                    addFuncionModal.modal('hide');
                    showSuccessAlert('¡Éxito!', 'Función guardada correctamente.');
                    recargarVistaProcesos();
                } else {
                    modalBody.html(response.html);
                    initializeSelect2(modalBody);

                    // Re-adjuntar la lógica para Select2 encadenado en caso de error
                    const reloadedProcesoSelector = modalBody.find('#id_proceso_selector');
                    const reloadedSubprocesoSelect = modalBody.find('#id_subproceso_padre');
                    const reloadedInitialProcesoSelectorValue = reloadedProcesoSelector.val();
                    const reloadedInitialSubprocesoSelectValue = reloadedSubprocesoSelect.val();
                    
                    reloadedProcesoSelector.on('change', function() {
                        const procesoId = $(this).val();
                        reloadedSubprocesoSelect.empty().append($('<option></option>').val('').text('---------')).trigger('change');

                        if (procesoId) {
                            $.get('/procesos/get_subprocesos_ajax/', { proceso_id: procesoId })
                                .done(function(data) {
                                    $.each(data.subprocesos, function(key, value) {
                                        reloadedSubprocesoSelect.append($('<option></option>').val(value.id).text(value.text));
                                    });
                                    const subprocesoFound = data.subprocesos.some(sp => String(sp.id) === String(reloadedInitialSubprocesoSelectValue));
                                    if (reloadedInitialSubprocesoSelectValue && subprocesoFound) {
                                        reloadedSubprocesoSelect.val(reloadedInitialSubprocesoSelectValue).trigger('change');
                                    }
                                });
                        }
                    });

                    if (reloadedInitialProcesoSelectorValue) {
                        reloadedProcesoSelector.val(reloadedInitialProcesoSelectorValue).trigger('change');
                    }
                }
            },
            error: function (xhr) {
                console.error("Error al guardar la función:", xhr.responseText);
                modalBody.html('<p class="text-danger">Error al guardar la función. Intente nuevamente.</p>');
            }
        });
    });
}

/**
 * ------------------------------------------------------------------------------------------------------------------
 * Lógica UNIFICADA para Edición y Eliminación
 * ------------------------------------------------------------------------------------------------------------------
 * * Se ha encapsulado en una función para ser llamada desde initProcesosPage()
 */
function initUnifiedModals() {
    console.log("🔄 Inicializando la lógica unificada para Edición y Eliminación de Procesos, Subprocesos y Funciones.");
    // --- Selectores y Variables de Modales ---
    const $editModal = $('#editModal');
    const $deleteModal = $('#deleteModal');
    const $editFormContainer = $editModal.find('.modal-body');
    const $deleteMessageContainer = $deleteModal.find('.modal-body');

    // --- Manejadores de Eventos ---
    
    $(document).off('click', '.ajax-edit-btn').on('click', '.ajax-edit-btn', function(e) {
        console.log(" Boton de edicion clickeado" + $(this).data('url'));
        e.preventDefault(); 
        
        const url = $(this).data('url');
        const title = $(this).data('title');

        if (!url) {
            console.error('El botón de edición no tiene un atributo data-url.');
            showErrorAlert('Error de Configuración', 'El botón de edición no tiene una URL configurada.');
            return;
        }

        // Muestra un indicador de carga
        $editFormContainer.html('<div class="text-center py-5"><div class="spinner-border text-warning" role="status"><span class="visually-hidden">Cargando...</span></div></div>');
        $editModal.find('.modal-title').text('Editar ' + (title || 'Elemento'));
        
        // Creamos la instancia del modal justo antes de mostrarlo
        const editModalEl = document.getElementById('editModal');

        // Recuperar instancia existente
        let editModal = bootstrap.Modal.getInstance(editModalEl);
        if (editModal) {
            // ⚠️ Necesitamos destruir la instancia anterior (Bootstrap 5 no tiene destroy, pero podemos reinicializar)
            editModal._config.backdrop = 'static';
            editModal._config.keyboard = false;
        } else {
            editModal = new bootstrap.Modal(editModalEl, {
                backdrop: 'static',
                keyboard: false
            });
        }
        editModal.show();
        

        // **PASO 1:** Realiza la petición AJAX (GET) para obtener el formulario de edición
        $.ajax({
            url: url,
            type: 'GET',
            dataType: 'json',
            success: function(response) {
                // LÍNEA MODIFICADA: La lógica ya era correcta, pero la reforzamos con un mensaje de éxito en la consola.
                console.log('Formulario de edición cargado con éxito.');
                if (response.html) {
                    $editFormContainer.html(response.html);
                    // Aseguramos que la función `initializeSelect2` exista antes de llamarla
                    if (typeof initializeSelect2 === 'function') {
                        initializeSelect2($editFormContainer);
                    }
                } else {
                    console.error('La respuesta del servidor no contiene HTML.');
                    $editFormContainer.html('<p class="text-danger">El servidor no devolvió el formulario de edición.</p>');
                    editModal.hide();
                    showErrorAlert('Error en la Respuesta', 'La respuesta del servidor no fue la esperada.');
                }
            },
            error: function(xhr, status, error) {
                console.error("Error al cargar el formulario de edición:", status, error);
                // LÍNEA MODIFICADA: Mensaje de error más descriptivo
                $editFormContainer.html('<p class="text-danger">Ocurrió un error en la comunicación con el servidor. Por favor, inténtalo de nuevo.</p>');
                showErrorAlert('Error del Servidor', 'Ocurrió un error al intentar cargar el formulario.');
                // LÍNEA MODIFICADA: Es una buena práctica ocultar el modal si la carga falla
                editModal.hide();
            }
        });
    });

    
    /**BOTO GUARDAR - Formulario EDICION*/

    $(document).off('click', '#saveEditBtn').on('click', '#saveEditBtn', function (e) {
        e.preventDefault();
        console.log("🟡 Se hizo clic en el botón 'Guardar Cambios'.");

        // Obtenemos el formulario dentro del modal.
        const $form = $editModal.find('form');
        
        // Verificamos si el formulario existe
        if ($form.length === 0) {
            console.error('No se encontró el formulario dentro del modal de edición.');
            showErrorAlert('Error del cliente', 'No se pudo encontrar el formulario para guardar los cambios.');
            return;
        }

        const url = $form.attr('action');
        const formData = new FormData($form[0]);

        // Muestra un indicador de carga mientras se guarda
        Swal.fire({
            title: 'Guardando...',
            text: 'Por favor, espera.',
            allowOutsideClick: false,
            showConfirmButton: false,
            didOpen: () => {
                Swal.showLoading();
            }
        });

        $.ajax({
            url: url,
            type: 'POST',
            data: formData,
            processData: false,
            contentType: false,
            headers: { 'X-CSRFToken': getCookie('csrftoken') },
            success: function (response) {
                Swal.close();
                if (response.success) {
                    const editModal = bootstrap.Modal.getInstance(document.getElementById('editModal'));
                    editModal.hide();
                    showSuccessAlert('¡Éxito!', 'Se guardaron los cambios correctamente.');

                    if (typeof recargarVistaProcesos === 'function') {
                        recargarVistaProcesos(); // Recarga la lista actual
                    }
                } else {
                    const $editFormContainer = $('#editModal .modal-body');
                    $editFormContainer.html(response.html);

                    if (typeof initializeSelect2 === 'function') {
                        initializeSelect2($editFormContainer);
                    }

                    showErrorAlert('Error de Validación', 'Revisá los campos del formulario.');
                }
            },
            error: function (xhr, status, error) {
                console.error("Error al guardar:", status, error);
                Swal.close();
                showErrorAlert('Error del Servidor', 'Ocurrió un error al intentar guardar los cambios.');
            }
        });
    });

    /** Maneja el clic en los botones ELIMINAR para abrir los modales de eliminación.*/

    $(document).on('click', '.ajax-delete-btn', function(e) {
        e.preventDefault();
        e.stopImmediatePropagation(); // Evita que se dispare más de una vez

        const url = $(this).data('url');
        const name = $(this).data('name');

        if (!url) {
            console.error('El botón de eliminación no tiene un atributo data-url.');
            showErrorAlert('Error de Configuración', 'El botón de eliminación no tiene una URL configurada.');
            return;
        }

        $('#confirmDeleteBtn').data('url', url);
        $('#confirmDeleteBtn').data('name', name);

        // LÍNEA MODIFICADA: Se añade un mensaje de confirmación más robusto en el modal
        $deleteMessageContainer.html('<p>¿Estás seguro de que quieres eliminar <strong>' + (name || 'este elemento') + '</strong>? Esta acción no se puede deshacer.</p>');
        const deleteModal = new bootstrap.Modal(document.getElementById('deleteModal'));
        deleteModal.show();
    });

    /**
     * Maneja el clic en el botón de confirmar eliminación.
     */
    $(document).on('click', '#confirmDeleteBtn', function() {
        console.log(" Boton de edicion clickeado" + $(this).data('url'));
        const url = $(this).data('url');
        const name = $(this).data('name');

        if (!url) {
            console.error('La URL de eliminación no está definida.');
            showErrorAlert('Error de Configuración', 'La URL de eliminación no está disponible.');
            return;
        }

        // Se usa SweetAlert2 para mostrar un mensaje de 'Eliminando...'
        Swal.fire({
            title: 'Eliminando...',
            text: 'Por favor, espera.',
            allowOutsideClick: false,
            showConfirmButton: false,
            didOpen: () => {
                Swal.showLoading();
            }
        });

        console.log("✅ Ejecutando AJAX para eliminar: ", url);
        $.ajax({
            url: url,
            type: 'POST',
            headers: {'X-CSRFToken': getCookie('csrftoken')},
            success: function(response) {
                Swal.close();
                
                const deleteModal = bootstrap.Modal.getInstance(document.getElementById('deleteModal'));
                deleteModal.hide();

                if (response.success) {
                    showSuccessAlert('¡Eliminado!', response.message || `El elemento "${name}" ha sido eliminado.`);
                    if (typeof recargarVistaProcesos === 'function') {
                         recargarVistaProcesos();
                    }
                } else {
                    showErrorAlert('Error al Eliminar', response.message || 'No se pudo eliminar el elemento.');
                }
            },
            error: function(xhr, status, error) {
                console.error("Error al eliminar:", status, error);
                Swal.close();
                const deleteModal = bootstrap.Modal.getInstance(document.getElementById('deleteModal'));
                deleteModal.hide();
                showErrorAlert('Error del Servidor', 'Ocurrió un error al intentar eliminar el elemento. Por favor, inténtalo de nuevo.');
            }
        });
    });
}

/*/ Este código debe ir en tu archivo procesos_princ.js o similar
// Y debe ser cargado DESPUÉS de jQuery y Bootstrap

$(document).ready(function() {
    // Lógica para el filtro de búsqueda
    const filterInput = $('#filterInput');
    const secretariasAccordion = $('#secretariasAccordion');
    
    filterInput.on('keyup', function() {
        const searchTerm = $(this).val().toLowerCase();
        
        // Oculta todos los elementos de subproceso y función por defecto
        secretariasAccordion.find('.list-group-item-subproceso, .list-group-item-funcion').show();
        
        // Itera sobre cada proceso
        secretariasAccordion.find('.accordion-proceso').each(function() {
            const procesoItem = $(this);
            let match = false;
            
            // Busca en el propio proceso
            const procesoSearchTerm = procesoItem.data('search-term');
            if (procesoSearchTerm.includes(searchTerm)) {
                match = true;
            }
            
            // Si no hay match en el proceso, busca en sus hijos (subprocesos y funciones)
            if (!match) {
                procesoItem.find('.list-group-item-subproceso, .list-group-item-funcion').each(function() {
                    const itemSearchTerm = $(this).data('search-term');
                    if (itemSearchTerm.includes(searchTerm)) {
                        match = true;
                    }
                });
            }
            
            // Muestra u oculta el proceso completo según el resultado de la búsqueda
            if (match) {
                procesoItem.show();
                
                // Si hay un término de búsqueda, expande los acordeones que contienen el resultado
                if (searchTerm.length > 0) {
                    procesoItem.find('.accordion-collapse').collapse('show');
                    procesoItem.parents('.accordion-collapse').collapse('show');
                }
            } else {
                procesoItem.hide();
            }
        });

        // Asegúrate de que las secretarías se muestren si tienen procesos visibles
        secretariasAccordion.find('.accordion-secretaria').each(function() {
            const secretariaItem = $(this);
            const visibleProcesos = secretariaItem.find('.accordion-proceso:visible').length;
            if (visibleProcesos > 0) {
                secretariaItem.show();
            } else {
                secretariaItem.hide();
            }
        });
    });

    // Lógica para Expandir/Colapsar todo
    $('#expandAllBtn').on('click', function() {
        $('.accordion-collapse').collapse('show');
    });

    $('#collapseAllBtn').on('click', function() {
        $('.accordion-collapse').collapse('hide');
    });
});*/
