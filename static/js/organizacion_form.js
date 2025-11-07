// static/js/organizacion_form.js

// Variables globales para los datos (se inicializan en initOrganizacionPage)
let GLOBAL_ALL_UNITS_DATA = {};
let GLOBAL_URLS = {};

// Helper para mostrar SweetAlert2
function showSwal(icon, title, text, timer = 0, showConfirmButton = true) {
    Swal.fire({
        icon: icon,
        title: title,
        text: text,
        timer: timer > 0 ? timer : undefined, // Solo setear timer si es mayor que 0
        timerProgressBar: timer > 0,
        showConfirmButton: showConfirmButton
    });
}

// Función para inicializar Select2 (asumimos que Select2 JS está cargado)
function initializeSelect2() {
    console.log("Inicializando Select2...");
    $('.select2-enable').each(function() {
        // Verifica si Select2 ya está inicializado para evitar duplicados
        if (!$(this).data('select2')) {
            $(this).select2({
                placeholder: $(this).data('placeholder') || 'Seleccione una opción',
                allowClear: true,
                dropdownParent: $(this).closest('.modal-body') // Esto es importante para que el dropdown aparezca correctamente en modales
            });
            console.log("Select2 inicializado para:", this.id || this.name);
        }
    });
}

// Función para renderizar el organigrama (sin cambios significativos aquí por ahora)
function renderOrganigrama() {
    console.log("🔄 Renderizando Organigrama...");
    const container = document.getElementById('organigrama-display');
    if (!container) {
        console.error("❌ Contenedor de organigrama no encontrado.");
        return;
    }

    // Limpiar el organigrama existente
    container.innerHTML = '';

    // Lógica de construcción del organigrama
    const buildNode = (unit) => {
        const node = document.createElement('div');
        node.className = `org-node ${unit.type}`;
        node.dataset.unitId = unit.id;
        node.dataset.unitType = unit.type;
        node.innerHTML = `
            <div class="node-name">${unit.nombre}</div>
            <div class="node-type">${unit.type.charAt(0).toUpperCase() + unit.type.slice(1)}</div>
            <div class="org-node-actions">
                <button class="btn btn-sm btn-primary edit-unit-btn" data-bs-toggle="modal" data-bs-target="#unitModal" data-action="update" data-unit-type="${unit.type}" data-unit-id="${unit.id}">
                    <i class="fas fa-edit"></i>
                </button>
                <button class="btn btn-sm btn-danger delete-unit-btn" data-bs-toggle="modal" data-bs-target="#confirmDeleteModal" data-unit-type="${unit.type}" data-unit-id="${unit.id}">
                    <i class="fas fa-trash"></i>
                </button>
                <button class="btn btn-sm btn-info view-details-btn"
                        data-bs-toggle="modal"
                        data-bs-target="#unitDetailsModal" // Apunta al nuevo modal
                        data-unit-type="${unit.type}"
                        data-unit-id="${unit.id}">
                    <i class="fas fa-eye"></i> Detalles
                </button>
                ${unit.type === 'secretaria' ? `
                <button class="btn btn-sm btn-info add-child-btn" data-bs-toggle="modal" data-bs-target="#unitModal" data-action="create" data-unit-type="direccion" data-parent-id="${unit.id}" data-parent-type="${unit.type}">
                    <i class="fas fa-plus"></i> Dir
                </button>` : ''}
                ${unit.type === 'direccion' ? `
                <button class="btn btn-sm btn-warning add-child-btn" data-bs-toggle="modal" data-bs-target="#unitModal" data-action="create" data-unit-type="departamento" data-parent-id="${unit.id}" data-parent-type="${unit.type}">
                    <i class="fas fa-plus"></i> Depto
                </button>
                <button class="btn btn-sm btn-dark add-child-btn" data-bs-toggle="modal" data-bs-target="#unitModal" data-action="create" data-unit-type="instituto" data-parent-id="${unit.id}" data-parent-type="${unit.type}">
                    <i class="fas fa-plus"></i> Inst
                </button>` : ''}
            </div>
        `;
        return node;
    };

    const appendChildren = (parentNodeElement, parentUnitId, parentUnitType) => {
        const children = getChildren(parentUnitId, parentUnitType);
        if (children.length > 0) {
            const childrenContainer = document.createElement('div');
            childrenContainer.className = 'org-children';
            children.forEach(child => {
                const childNode = buildNode(child);
                childrenContainer.appendChild(childNode);
                appendChildren(childNode, child.id, child.type); // Recursivamente añadir hijos de hijos
            });
            parentNodeElement.appendChild(childrenContainer);
        }
    };

    const getChildren = (parentId, parentType) => {
        let allChildren = [];

        if (parentType === 'secretaria') {
            // Hijos directos de una Secretaría
            // 1. Direcciones
            const direccionesHijas = GLOBAL_ALL_UNITS_DATA.direcciones.filter(
                d => d.parent_id === parentId && d.parent_type === parentType
            );
            allChildren = allChildren.concat(direccionesHijas);

            // 2. Departamentos que dependen DIRECTAMENTE de esta Secretaría
            const departamentosDirectosHijos = GLOBAL_ALL_UNITS_DATA.departamentos.filter(
                d => d.parent_id === parentId && d.parent_type === parentType
            );
            allChildren = allChildren.concat(departamentosDirectosHijos);

            // 3. Institutos que dependen DIRECTAMENTE de esta Secretaría
            const institutosDirectosHijos = GLOBAL_ALL_UNITS_DATA.institutos.filter(
                i => i.parent_id === parentId && i.parent_type === parentType
            );
            allChildren = allChildren.concat(institutosDirectosHijos);

        } else if (parentType === 'direccion') {
            // Hijos directos de una Dirección (solo Departamentos e Institutos)
            const departamentosDeDireccion = GLOBAL_ALL_UNITS_DATA.departamentos.filter(
                d => d.parent_id === parentId && d.parent_type === parentType
            );
            allChildren = allChildren.concat(departamentosDeDireccion);

            const institutosDeDireccion = GLOBAL_ALL_UNITS_DATA.institutos.filter(
                i => i.parent_id === parentId && i.parent_type === parentType
            );
            allChildren = allChildren.concat(institutosDeDireccion);

        }
        // Si tuvieras más niveles (ej. un "Area" bajo un Departamento),
        // añadirías más 'else if' para esos parentType.

        return allChildren;
    };

    // Renderizar secretarías (nodos raíz)
    if (GLOBAL_ALL_UNITS_DATA.secretarias && GLOBAL_ALL_UNITS_DATA.secretarias.length > 0) {
        GLOBAL_ALL_UNITS_DATA.secretarias.forEach(sec => {
            const secNode = buildNode(sec);
            container.appendChild(secNode);
            appendChildren(secNode, sec.id, sec.type);
        });
    } else {
        container.innerHTML = '<p class="text-center">No hay unidades organizativas para mostrar. ¡Añade la primera Secretaría!</p>';
    }

    console.log("✅ Organigrama renderizado.");
}

// --- Manejo de Modales y Formularios AJAX ---
let unitModal, unitModalLabel, unitFormAjaxContainer;
let confirmDeleteModal, confirmDeleteBtn;
let buscarUnidadModal, buscarUnidadModalContent;
let unitDetailsModal, unitDetailsModalBody;

let currentUnitType = null;
let currentUnitId = null;
let unitToDelete = { id: null, type: null };

// Función para inicializar los selectores y adjuntar listeners a los modales
// Se llamará *después* de que los modales estén en el DOM
function initModalElementsAndListeners() {
    console.log("🔍 Intentando localizar elementos de modal y adjuntar listeners...");

    // Intentar encontrar los elementos del modal
    unitModal = document.getElementById('unitModal');
    unitModalLabel = $('#unitModalLabel'); // jQuery para el label
    unitFormAjaxContainer = $('#unitModalBody'); // jQuery para el contenedor del formulario

    confirmDeleteModal = document.getElementById('confirmDeleteModal');
    confirmDeleteBtn = document.getElementById('confirmDeleteBtn');

    buscarUnidadModal = document.getElementById('buscarUnidadModal');
    buscarUnidadModalContent = document.getElementById('buscarUnidadModalContent');

    unitDetailsModal = document.getElementById('unitDetailsModal');
    unitDetailsModalBody = document.getElementById('unitDetailsModalBody');

    let allModalsFound = true;

    if (!unitModal || !unitFormAjaxContainer.length) { // .length para jQuery
        console.error("❌ Modal #unitModal o su body no encontrado.");
        allModalsFound = false;
    } else {
        console.log("✅ Modal #unitModal y body encontrados.");
        setupUnitModalListeners();
    }

    if (!confirmDeleteModal || !confirmDeleteBtn) {
        console.error("❌ Modal #confirmDeleteModal o su botón no encontrado.");
        allModalsFound = false;
    } else {
        console.log("✅ Modal #confirmDeleteModal y botón encontrados.");
        setupDeleteModalListeners();
    }

    if (!buscarUnidadModal || !buscarUnidadModalContent) {
        console.error("❌ Modal #buscarUnidadModal o su content no encontrado.");
        allModalsFound = false;
    } else {
        console.log("✅ Modal #buscarUnidadModal y content encontrados.");
        setupSearchModalListeners();
    }

    if (!unitDetailsModal || !unitDetailsModalBody) {
        console.error("❌ Modal #unitDetailsModal o su body no encontrado.");
        allModalsFound = false;
    } else {
        console.log("✅ Modal #unitDetailsModal y body encontrados.");
        setupDetailsModalListeners(); // LLAMADA A LA NUEVA FUNCIÓN DE LISTENERS
    }

    if (!allModalsFound) {
        console.warn("⚠️ No todos los modales fueron encontrados. Reintentando en 100ms...");
        // Reintentar si no se encuentran todos los modales.
        // Esto es un fallback en caso de que el DOM aún no esté listo.
        setTimeout(initModalElementsAndListeners, 100);
    } else {
        console.log("🎉 Todos los elementos de modal encontrados y listeners configurados.");
    }
}

let unitModalInstance;

function setupUnitModalListeners() {
    // Evitar adjuntar múltiples listeners
    if (unitModal && !unitModal.dataset.listenerAttached) {
        unitModal.dataset.listenerAttached = "true";
        console.log("Configurando listeners para #unitModal.");

        $(unitModal).on('shown.bs.modal', function (event) {
            console.log("📥 Modal de Unidad abriéndose y cargando contenido...");
            
            // Aseguramos que aria-hidden sea false al abrir el modal
            $(this).attr('aria-hidden', 'false');
            console.log("Asegurando aria-hidden='false' en #unitModal.");
                                    
            const button = event.relatedTarget;
            const action = button.dataset.action;
            currentUnitType = button.dataset.unitType;
            currentUnitId = button.dataset.unitId || null;

            unitFormAjaxContainer.html('<p class="text-center">Cargando formulario...</p>');

            let url = '';
            // Lógica para determinar la URL (create/update)
            if (action === 'create') {
                unitModalLabel.text(`Crear ${currentUnitType.charAt(0).toUpperCase() + currentUnitType.slice(1)}`);
                url = GLOBAL_URLS.create_unidad_ajax_base.replace('__unit_type__', currentUnitType);
                // Si estamos creando un hijo, establecer el parent en el formulario
                const parentId = button.dataset.parentId;
                const parentType = button.dataset.parentType;
                if (parentId && parentType) {
                    console.log(`Creando hijo para ${parentType} (ID: ${parentId})`);
                    // Podríamos añadir estos datos como hidden inputs después de cargar el formulario
                    // O pasarlos al backend de Django para preseleccionar
                }
            } else if (action === 'update') {
                unitModalLabel.text(`Editar ${currentUnitType.charAt(0).toUpperCase() + currentUnitType.slice(1)}`);
                url = GLOBAL_URLS.update_unidad_ajax_base.replace('__unit_type__', currentUnitType).replace('__pk__', currentUnitId);
            } else {
                unitFormAjaxContainer.html('<p class="text-danger">Acción no válida.</p>');
                showSwal('error', 'Error', 'Acción no válida al abrir el formulario.', 3000); // SweetAlert para error de acción
                console.error("❌ Acción no válida en el botón de unidad:", action);
                return;
            }

            console.log(`📡 Solicitando formulario a: ${url}`);
            fetch(url)
                .then(response => {
                    if (!response.ok) {
                        return response.text().then(text => { throw new Error(`HTTP error! status: ${response.status}, response: ${text}`); });
                    }
                    return response.text();
                })
                .then(html => {
                    unitFormAjaxContainer.html(html);
                    // Si estamos creando un hijo, intenta preseleccionar el padre
                    const parentId = button.dataset.parentId;
                    const parentType = button.dataset.parentType;
                    if (action === 'create' && parentId && parentType) {
                        const parentSelect = unitFormAjaxContainer.find('select[name="parent_id"]');
                        if (parentSelect.length) {
                               // Asegúrate de que el valor exista en las opciones del select
                            if (parentSelect.find(`option[value="${parentId}"]`).length) {
                                parentSelect.val(parentId).trigger('change'); // .trigger('change') para Select2
                                console.log(`Padre (ID: ${parentId}) preseleccionado en el formulario.`);
                            } else {
                                console.warn(`Opción de padre con ID ${parentId} no encontrada en el select.`);
                                showSwal('warning', 'Advertencia', `La opción de padre con ID ${parentId} no está disponible en el selector.`, 3000);
                            }
                        }
                    }
                    initializeSelect2();
                    console.log("✅ Formulario cargado exitosamente.");
                })
                .catch(error => {
                    console.error('❌ Error cargando el formulario AJAX:', error);
                    unitFormAjaxContainer.html('<p class="text-danger">Error al cargar el formulario. Intente de nuevo.</p>');
                    showSwal('error', 'Error de Carga', 'No se pudo cargar el formulario. Por favor, intente de nuevo.', 0);
                });
        });

        $('#submitUnitFormBtn').off('click').on('click', function(e) {
            e.stopPropagation();
            e.preventDefault();

            console.log("💾 Botón Guardar presionado.");
            const form = unitFormAjaxContainer.find('form');
            if (!form.length) {
                console.error("❌ Formulario no encontrado en el modal.");
                showSwal('error', 'Error', 'No se pudo encontrar el formulario para guardar.', 0);
                return;
            }

            const formData = new FormData(form[0]);
            const action = currentUnitId ? 'update' : 'create';
            let url = '';

            if (action === 'create') {
                url = GLOBAL_URLS.create_unidad_ajax_base.replace('__unit_type__', currentUnitType);
            } else {
                url = GLOBAL_URLS.update_unidad_ajax_base.replace('__unit_type__', currentUnitType).replace('__pk__', currentUnitId);
            }

            console.log(`💾 Enviando formulario a: ${url}`);
            
            // Mostrar spinner y deshabilitar botón
            $('#loadingSpinner').show(); // Asume que tienes un spinner visible
            $('#submitUnitFormBtn').prop('disabled', true);

            fetch(url, {
                method: 'POST',
                body: formData,
                headers: {
                    // Si usas FormData, el token CSRF ya está incluido en el body
                    // No es necesario enviarlo de nuevo en los headers.
                    // Sin embargo, si tu backend lo espera en los headers (menos común con FormData), descomenta:
                    // 'X-CSRFToken': $('[name="csrfmiddlewaretoken"]').val()
                }
            })
            .then(response => {
                // Ocultar spinner y habilitar botón
                $('#loadingSpinner').hide();
                $('#submitUnitFormBtn').prop('disabled', false);

                if (!response.ok) {
                    return response.json().then(errorData => {
                        // Si la respuesta es JSON y contiene errores
                        throw {
                            isJsonResponse: true,
                            status: response.status,
                            message: errorData.message || 'Error desconocido del servidor.',
                            html_form: errorData.html_form // Puede que venga el form con errores
                        };
                    }).catch(jsonError => {
                        // Si no es un JSON o falla la lectura del JSON
                        if (jsonError.isJsonResponse) throw jsonError; // Re-lanzar si ya lo procesamos
                        return response.text().then(text => { 
                            throw {
                                isJsonResponse: false,
                                status: response.status,
                                message: `Error HTTP: ${response.status} - ${response.statusText}`,
                                responseText: text // Para depuración
                            };
                        });
                    });
                }
                return response.json();
            })
            .then(data => {
                if (data.success) {
                    showSwal('success', '¡Éxito!', data.message, 3000); // SweetAlert de éxito
                    console.log("✅ Operación exitosa. Datos de la unidad:", data);
                    
                    // Actualizar GLOBAL_ALL_UNITS_DATA y re-renderizar
                    const unitTypePlural = data.unit_type + 's';
                    if (action === 'create') {
                        if (!GLOBAL_ALL_UNITS_DATA[unitTypePlural]) GLOBAL_ALL_UNITS_DATA[unitTypePlural] = [];
                        GLOBAL_ALL_UNITS_DATA[unitTypePlural].push({
                            id: data.unit_id,
                            nombre: data.unit_text,
                            type: data.unit_type,
                            parent_id: data.parent_id,
                            parent_type: data.parent_type
                        });
                    } else { // Update
                        const unitIndex = GLOBAL_ALL_UNITS_DATA[unitTypePlural].findIndex(u => u.id === data.unit_id);
                        if (unitIndex !== -1) {
                            GLOBAL_ALL_UNITS_DATA[unitTypePlural][unitIndex].nombre = data.unit_text;
                            GLOBAL_ALL_UNITS_DATA[unitTypePlural][unitIndex].parent_id = data.parent_id;
                            GLOBAL_ALL_UNITS_DATA[unitTypePlural][unitIndex].parent_type = data.parent_type;
                        }
                    }
                    renderOrganigrama();
                    
                    // Cerrar el modal de Bootstrap
                    const modalInstance = bootstrap.Modal.getInstance(unitModal);
                    if (modalInstance) {
                        modalInstance.hide();
                    } else {
                        console.warn("⚠️ No se pudo obtener la instancia del modal de unidad para ocultar.");
                    }
                } else {
                    // Esto es para casos donde Django devuelve success: false PERO HTTP 200 (ej. errores de negocio)
                    // o errores de validación con HTML del formulario
                    if (data.html_form) {
                        unitFormAjaxContainer.html(data.html_form);
                        initializeSelect2(); // Re-inicializar Select2 para el formulario con errores
                        showSwal('error', 'Errores en el Formulario', 'Por favor, corrige los errores marcados en el formulario.', 0); // SweetAlert para errores de validación
                    } else {
                        showSwal('error', 'Error', data.message || 'Ocurrió un error inesperado al procesar la solicitud.', 0); // SweetAlert para otros errores de negocio
                    }
                    console.error("❌ Error en la operación del formulario:", data.message || "Detalles en data.html_form");
                }
            })
            .catch(error => {
                console.error('❌ Error al enviar el formulario AJAX (catch):', error);
                if (error.isJsonResponse && error.html_form) {
                    unitFormAjaxContainer.html(error.html_form); // Recarga el formulario con errores del backend
                    initializeSelect2();
                    showSwal('error', 'Errores de Validación', 'Por favor, corrige los errores en el formulario.', 0);
                } else {
                    showSwal('error', 'Error de Conexión', error.message || 'Hubo un problema al comunicarse con el servidor.', 0); // SweetAlert para errores de red/servidor
                }
            });
        });
    }
}

function setupDeleteModalListeners() {
    // Evitar adjuntar múltiples listeners
    if (confirmDeleteModal && confirmDeleteBtn && !confirmDeleteModal.dataset.listenerAttached) {
        confirmDeleteModal.dataset.listenerAttached = "true";
        console.log("Configurando listeners para #confirmDeleteModal.");

        $(confirmDeleteModal).on('show.bs.modal', function(event) {
            console.log("🗑️ Modal de Confirmación de Eliminación abriéndose...");
            const button = event.relatedTarget;
            unitToDelete.id = button.dataset.unitId;
            unitToDelete.type = button.dataset.unitType;
            // Asegúrate de que este elemento existe en tu temp_org_test.html
            const modalBody = confirmDeleteModal.querySelector('.modal-body');
            if (modalBody) {
                modalBody.innerHTML = `¿Está seguro de que desea eliminar la unidad ${unitToDelete.type} con ID <strong>${unitToDelete.id}</strong>? Esta acción es irreversible y podría afectar a sus unidades dependientes.`;
            } else {
                console.warn("Elemento .modal-body no encontrado en #confirmDeleteModal.");
            }
        });

        $(confirmDeleteBtn).off('click').on('click', function() {
            console.log("✅ Confirmación de eliminación.");
            if (unitToDelete.id && unitToDelete.type) {
                const url = GLOBAL_URLS.delete_unidad_ajax_base.replace('__unit_type__', unitToDelete.type).replace('__pk__', unitToDelete.id);
                
                // Mostrar spinner o deshabilitar botón
                $(this).prop('disabled', true); 

                fetch(url, {
                    method: 'POST',
                    headers: {
                        'X-CSRFToken': $('[name="csrfmiddlewaretoken"]').val()
                    }
                })
                .then(response => response.json())
                .then(data => {
                    // Habilitar botón
                    $('#confirmDeleteBtn').prop('disabled', false);

                    if (data.success) {
                        showSwal('success', '¡Eliminada!', data.message, 3000); // SweetAlert de éxito
                        console.log("🗑️ Unidad eliminada. Datos:", data);
                        const unitTypePlural = data.unit_type + 's';
                        GLOBAL_ALL_UNITS_DATA[unitTypePlural] = GLOBAL_ALL_UNITS_DATA[unitTypePlural].filter(u => u.id !== data.unit_id);
                        renderOrganigrama();
                        const modalInstance = bootstrap.Modal.getInstance(confirmDeleteModal);
                        if (modalInstance) {
                            modalInstance.hide();
                        } else {
                            console.warn("⚠️ No se pudo obtener la instancia del modal de eliminación para ocultar.");
                        }
                    } else {
                        showSwal('error', 'Error al Eliminar', data.message || 'Ocurrió un error al intentar eliminar la unidad.', 0); // SweetAlert de error
                        console.error("❌ Error al eliminar la unidad:", data.message);
                    }
                })
                .catch(error => {
                    // Habilitar botón
                    $('#confirmDeleteBtn').prop('disabled', false);
                    console.error('❌ Error al eliminar la unidad (catch):', error);
                    showSwal('error', 'Error de Conexión', 'Hubo un problema al comunicarse con el servidor al intentar eliminar.', 0); // SweetAlert de error de conexión
                });
            } else {
                console.error("❌ No se pudo determinar la unidad a eliminar.");
                showSwal('error', 'Error', 'No se especificó la unidad a eliminar.', 0); // SweetAlert de error de lógica
            }
        });
    }
}


function setupSearchModalListeners() {
    // Evitar adjuntar múltiples listeners
    if (buscarUnidadModal && buscarUnidadModalContent && !buscarUnidadModal.dataset.listenerAttached) {
        buscarUnidadModal.dataset.listenerAttached = "true";
        console.log("Configurando listeners para #buscarUnidadModal.");

        $(buscarUnidadModal).on('show.bs.modal', function () {
            console.log("🔍 Modal de Búsqueda abriéndose y cargando contenido...");
            // Limpiar y mostrar mensaje de carga
            buscarUnidadModalContent.innerHTML = '<p class="text-center"><i class="fas fa-spinner fa-spin"></i> Cargando buscador...</p>'; // Agregado spinner

            fetch(GLOBAL_URLS.buscar_unidad_modal_ajax)
                .then(response => {
                    if (!response.ok) {
                        return response.text().then(text => { throw new Error(`HTTP error! status: ${response.status}, response: ${text}`); });
                    }
                    return response.text();
                })
                .then(html => {
                    buscarUnidadModalContent.innerHTML = html;
                    // Aquí podrías necesitar re-inicializar Select2 si tu modal de búsqueda lo usa.
                    // initSelect2ForSearchModal(); // Si tienes una función para esto
                    console.log("✅ Contenido del modal de búsqueda cargado.");
                })
                .catch(error => {
                    console.error('❌ Error cargando el modal de búsqueda:', error);
                    buscarUnidadModalContent.innerHTML = '<p class="text-danger">Error al cargar el buscador de unidades.</p>';
                    showSwal('error', 'Error de Carga', 'No se pudo cargar el buscador de unidades. Intente de nuevo.', 0);
                });
        });

        // Este listener podría estar en un archivo JS dedicado al buscador de unidades si es complejo
        window.addEventListener('unitSelected', function(event) {
            const selectedUnit = event.detail;
            console.log("✅ Unidad seleccionada desde el modal de búsqueda:", selectedUnit);
            // Hacer algo con la unidad seleccionada, por ejemplo, resaltar en el organigrama
            // Aquí puedes añadir lógica para cerrar el modal o navegar a la unidad.
            const modalInstance = bootstrap.Modal.getInstance(buscarUnidadModal);
            if (modalInstance) {
                modalInstance.hide();
            } else {
                console.warn("⚠️ No se pudo obtener la instancia del modal de búsqueda para ocultar.");
            }
            // Opcional: Centrar la vista en la unidad seleccionada en el organigrama
            // showSwal('info', 'Unidad Seleccionada', `Has seleccionado: ${selectedUnit.nombre}`, 2000); // Opcional: Notificar selección
            // highlightUnitInOrganigram(selectedUnit.id); // Si tienes esta función
        });
    }
}

function setupDetailsModalListeners() {
    if (unitDetailsModal && unitDetailsModalBody && !unitDetailsModal.dataset.listenerAttached) {
        unitDetailsModal.dataset.listenerAttached = "true";
        console.log("Configurando listeners para #unitDetailsModal.");

        $(unitDetailsModal).on('shown.bs.modal', function (event) {
            console.log("🔍 Modal de Detalles abriéndose y cargando contenido...");
            const button = event.relatedTarget; // El botón que disparó el modal
            const unitType = button.dataset.unitType;
            const unitId = button.dataset.unitId;

            // Llamar a la función que carga los detalles
            loadUnitDetailsModal(unitType, unitId);
        });
    }
}

function loadUnitDetailsModal(unitType, unitId) {
    const modalBody = unitDetailsModalBody; // Usamos la variable global ya localizada
    if (!modalBody) {
        console.error("❌ Elemento 'unitDetailsModalBody' no encontrado al intentar cargar detalles.");
        showSwal('error', 'Error Interno', 'No se encontró el contenedor de detalles del modal.', 0);
        return;
    }

    // Mostrar un mensaje de carga
    modalBody.innerHTML = '<p class="text-center"><i class="fas fa-spinner fa-spin"></i> Cargando detalles...</p>';

    // Construir la URL para la vista get_unidad_detail
    const url = `${GLOBAL_URLS.get_unidad_detail}?type=${unitType}&pk=${unitId}`;

    console.log(`📡 Solicitando detalles a: ${url}`);
    fetch(url)
        .then(response => {
            if (!response.ok) {
                // Si la respuesta no es OK (ej. 404, 500), lanzar un error
                return response.text().then(text => { throw new Error(`Error HTTP: ${response.status} - ${response.statusText}, Response: ${text}`); });
            }
            return response.json(); // Esperamos un JSON como respuesta
        })
        .then(data => {
            // Limpiar y poblar el modal con los detalles recibidos
            modalBody.innerHTML = ''; // Limpiamos el mensaje de carga

            if (data.error) {
                modalBody.innerHTML = `<p class="alert alert-danger">${data.error}</p>`;
                showSwal('error', 'Error del Servidor', data.error, 0); // SweetAlert para error del servidor
                console.error("❌ Error del servidor al obtener detalles:", data.error);
                return;
            }

            // Aquí construyes el HTML para mostrar los detalles.
            // Los campos disponibles dependerán de lo que tu vista `get_unidad_detail` devuelva.
            // Asegúrate de que los nombres de los campos (ej. data.nombre, data.descripcion)
            // coincidan con los que tu vista de Django envía.
            let detailsHtml = `
                <table class="table table-bordered table-sm">
                    <tr><th>Nombre:</th><td>${data.nombre || 'N/A'}</td></tr>
                    <tr><th>Tipo:</th><td>${data.type ? (data.type.charAt(0).toUpperCase() + data.type.slice(1)) : 'N/A'}</td></tr>
                    <tr><th>Descripción:</th><td>${data.descripcion || 'No disponible'}</td></tr>
                    <tr><th>Fecha Creación Registro:</th><td>${data.fecha_creacion_registro || 'N/A'}</td></tr>
                    <tr><th>Última Actualización Registro:</th><td>${data.ultima_actualizacion_registro || 'N/A'}</td></tr>
            `;

            // Añadir más detalles específicos según el tipo de unidad
            if (data.type === 'secretaria') {
                if (data.responsable_actual_nombre) {
                    detailsHtml += `<tr><th>Responsable Actual:</th><td>${data.responsable_actual_nombre} (${data.responsable_actual_rol || 'N/A'})</td></tr>`;
                }
            } else if (data.type === 'direccion') {
                if (data.secretaria_superior_nombre) {
                    detailsHtml += `<tr><th>Depende de Secretaría:</th><td>${data.secretaria_superior_nombre}</td></tr>`;
                }
            } else if (data.type === 'departamento') {
                if (data.direccion_superior_nombre) {
                    detailsHtml += `<tr><th>Depende de Dirección:</th><td>${data.direccion_superior_nombre}</td></tr>`;
                } else if (data.secretaria_superior_nombre) {
                    detailsHtml += `<tr><th>Depende de Secretaría:</th><td>${data.secretaria_superior_nombre}</td></tr>`;
                }
            } else if (data.type === 'instituto') {
                if (data.secretaria_superior_nombre) {
                    detailsHtml += `<tr><th>Depende de Secretaría:</th><td>${data.secretaria_superior_nombre}</td></tr>`;
                }
                if (data.anio_creacion) {
                    detailsHtml += `<tr><th>Año de Creación:</th><td>${data.anio_creacion}</td></tr>`;
                }
                if (data.nro_ordenanza_creacion) {
                    detailsHtml += `<tr><th>Nro. Ordenanza Creación:</th><td>${data.nro_ordenanza_creacion}</td></tr>`;
                }
                if (data.ordenanza_creacion_url) {
                    detailsHtml += `<tr><th>Ordenanza Documento:</th><td><a href="${data.ordenanza_creacion_url}" target="_blank">Ver Documento</a></td></tr>`;
                }
            }
            detailsHtml += `</table>`; // Cierra la tabla

            modalBody.innerHTML = detailsHtml;
            console.log("✅ Detalles de unidad cargados exitosamente.");
        })
        .catch(error => {
            console.error("❌ Error al cargar detalles de la unidad:", error);
            modalBody.innerHTML = `<p class="alert alert-danger">No se pudieron cargar los detalles: ${error.message}</p>`;
            showSwal('error', 'Error de Carga', `No se pudieron cargar los detalles de la unidad: ${error.message}`, 0); // SweetAlert para error de carga
        });
}


// Función principal de inicialización para la página de Organigrama
// Recibe los datos y URLs específicos de Django al ser cargada por base.js
window.initOrganizacionPage = function(unitsData, urlsData) {
    console.log("🚀 Iniciando initOrganizacionPage (con verificación de DOM)...");
    GLOBAL_ALL_UNITS_DATA = unitsData;
    GLOBAL_URLS = urlsData;

    console.log("DEBUG (organizacion_form.js): GLOBAL_ALL_UNITS_DATA:", GLOBAL_ALL_UNITS_DATA);
    console.log("DEBUG (organizacion_form.js): GLOBAL_URLS:", GLOBAL_URLS);

    // Renderiza el organigrama inicial inmediatamente
    renderOrganigrama();
    
    setTimeout(() => {
        initModalElementsAndListeners(); // Llamada a la nueva función de inicialización de modales
    }, 50); // Un pequeño retraso para asegurar que Bootstrap haya "hidratado" los elementos.

    console.log("✅ initOrganizacionPage completada (esperando modales...).");
};


// Función para limpiar listeners si la página es reemplazada por AJAX
window.destroyOrganizacionPage = function() {
    console.log("🧹 Destruyendo lógica de la página de Organización.");
    // Desvincular eventos para evitar memory leaks
    if (unitModal) {
        $(unitModal).off('shown.bs.modal');
        unitModal.dataset.listenerAttached = ""; // Reiniciar estado
    }
    $('#submitUnitFormBtn').off('click');

    if (confirmDeleteModal) {
        $(confirmDeleteModal).off('show.bs.modal');
        confirmDeleteModal.dataset.listenerAttached = "";
    }
    $('#confirmDeleteBtn').off('click');

    if (buscarUnidadModal) {
        $(buscarUnidadModal).off('show.bs.modal');
        buscarUnidadModal.dataset.listenerAttached = "";
    }
    // Para removeEventListener con addEventListener de funciones anónimas, necesitas la referencia a la función.
    // O puedes usar un selector más amplio para limpiar eventos en todo el DOM si sabes que tu página se recarga completamente.
    // window.removeEventListener('unitSelected', function(){}); // Esto no es ideal, necesitarías una referencia a la función original
    // Mejor si el listener de 'unitSelected' se adjunta solo una vez a nivel global o se maneja en el buscador.

    if (unitDetailsModal) {
        $(unitDetailsModal).off('shown.bs.modal');
        unitDetailsModal.dataset.listenerAttached = "";
    }

    // Limpiar variables globales si es necesario
    GLOBAL_ALL_UNITS_DATA = {};
    GLOBAL_URLS = {};
    unitModal = unitModalLabel = unitFormAjaxContainer = null;
    confirmDeleteModal = confirmDeleteBtn = null;
    buscarUnidadModal = buscarUnidadModalContent = null;
    unitDetailsModal = unitDetailsModalBody = null;
};