// static/js/personal_form.js

//let activeUnitAssignmentSelectId = null; 

// --- Funciones de inicialización principales ---
function initPersonalForm() {
    console.log("🟢 Inicializando formulario de gestión personal (v4.3 - Sincronización de edición mejorada)");

    // ✅ Paso 1: Inicialización de Select2 para todos los selectores relevantes.
    $('.select2').each(function() {
        if (!$(this).data('select2')) {
            $(this).select2();
        }
    });

    // ✅ CORRECCIÓN CLAVE: Asegurar que el Select2 para titulos_obtenidos refleje los valores iniciales.
    const titulosSelect = $('#id_titulos_obtenidos');
    if (titulosSelect.length) {
        const initialValues = titulosSelect.data('initial');
        if (initialValues) {
            const valuesArray = JSON.parse(initialValues.replace(/'/g, '"'));
            titulosSelect.val(valuesArray).trigger('change');
            console.log("DEBUG: Forzando la selección inicial de títulos:", valuesArray);
        }
    }

    initSituacionActualListeners();
    initTipoRolListeners();
    initGlobalFormsetLogic();

    // ✅ PASO CRUCIAL PARA EL MODO DE EDICIÓN: SINCRONIZACIÓN INICIAL
    // Esto asegura que la lógica se aplique a las filas ya existentes al cargar la página.
    $('.formset-row').each(function() {
        const $rolRow = $(this);
        const tipoRolSelect = $rolRow.find('.rol-tipo-selector').first();
        const tipoRol = tipoRolSelect.val() || '';
        const formPrefix = tipoRolSelect.attr('name').split('-').slice(0, 2).join('-');
        console.log(`DEBUG: Procesando fila de Rol (Prefijo: ${formPrefix}) con tipo: '${tipoRol}'`);
        // 1. Forzar la visibilidad correcta del rol en carga de página
        toggleCamposPorTipo($rolRow);
        
        // 2. Sincronizar las unidades anidadas dentro de este rol
        $rolRow.find('.formset-row-unidad').each(function() {
            const $unidadRow = $(this);
            const unidadTipoSelect = $unidadRow.find('.unidad-tipo-selector');
            const unidadSelect = $unidadRow.find('.unidad-seleccionada-selector');
            
            // ✅ CORRECCIÓN CLAVE: Obtener el valor inicial de la unidad asignada del atributo de datos
            const initialUnidadValue = unidadSelect.data('initial-value');

            console.log(`DEBUG: Procesando fila de Unidad (ID: ${$unidadRow.attr('id')}) con valor inicial: '${initialUnidadValue}'`);

            if (unidadTipoSelect.length && unidadSelect.length) {
                // Se pasa la fila del rol padre para que 'loadUnitsForType' obtenga el tipo de rol de forma segura.
                loadUnitsForType(unidadTipoSelect.val(), unidadSelect, initialUnidadValue, $rolRow, tipoRol);
            }
        });
    });

    initModalTitulo();
    initModalDocumento();
    initModalAdjunto();

    // Listener para el evento de cambio en los selectores de tipo de unidad.
    $(document).off('change', '.unidad-tipo-selector').on('change', '.unidad-tipo-selector', function() {
        const $this = $(this);
        const formRowUnidad = $this.closest('.formset-row-unidad');
        const unitType = $this.val();
        const unitSelect = formRowUnidad.find('.unidad-seleccionada-selector');

        // 🔑 Corrección: buscar el ROL padre de forma robusta
        // 1) Subir hasta el contenedor anidado y luego buscar el formset-row del rol
        let formRowRol = formRowUnidad.closest('.nested-formset-container').closest('.formset-row');

        // 2) Fallback: si no encuentra, usar data-prefix para detectar el índice
        let rolType = "";
        if (formRowRol.length) {
            const rolTypeSelect = formRowRol.find('.rol-tipo-selector').first();
            if (rolTypeSelect.length) {
                rolType = rolTypeSelect.val();
            }
        } else {
            const prefix = formRowUnidad.closest('.nested-formset-container').data('prefix') || "";
            const m = String(prefix).match(/^roles_personal-(\d+)-asignacionunidad$/);
            if (m) {
                const parentIndex = m[1];
                const rolSelectById = $(`#id_roles_personal-${parentIndex}-tipo_rol`);
                if (rolSelectById.length) {
                    rolType = rolSelectById.val();
                    console.log("✅ (fallback por prefix) rolType detectado:", rolType);
                }
            }
        }

        console.log("DEBUG: Cambio en tipo de unidad. unitType:", unitType, "rolType:", rolType);

        if (unitType) {
            loadUnitsForType(unitType, unitSelect, null, formRowRol, rolType);
        } else {
            unitSelect.empty().append('<option value="">--- Seleccione un tipo de unidad primero ---</option>').prop('disabled', true);
            if (unitSelect.data('select2')) unitSelect.val(null).trigger('change');
        }
    });

    // Listener para el envío del formulario.
    $('body').off('submit', '#personal-main-form').on('submit', '#personal-main-form', function (e) {
        e.preventDefault();

        const $form = $(this);
        const url = $form.attr('action');
        console.log("DEBUG: submit -> usando URL:", url);

        handleFormsetSubmission($form, url);
    });
}

// función para controlar la visibilidad de los campos de baja
function initSituacionActualListeners() {
    console.log("🔄 Inicializando listeners para el campo de situación actual");
    const situacionActualSelector = $('#tipo_situacion_actual');

    if (situacionActualSelector.length) {
        toggleCamposBaja(situacionActualSelector.val());
    } else {
        console.warn("ADVERTENCIA: Selector '#tipo_situacion_actual' no encontrado en el DOM.");
    }
    situacionActualSelector.on('change', function() {
        toggleCamposBaja($(this).val());
    });
}

// Muestra u oculta los campos de baja segun el valor seleccionado. 
function toggleCamposBaja(selectedValue) {
    const bajaGroup = $('.baja-group');
    console.log("DEBUG: toggleCamposBaja - Valor seleccionado:", selectedValue);
    console.log("DEBUG: toggleCamposBaja - Elementos .baja-group encontrados:", bajaGroup.length);

    if (selectedValue === 'JUBILADO' || selectedValue === 'RENUNCIA') {
        bajaGroup.removeClass('d-none');
        console.log("DEBUG: bajaGroup visible.");
    } else {
        bajaGroup.addClass('d-none');
        console.log("DEBUG: bajaGroup oculto.");
    }
}

// --- Lógica para mostrar/ocultar campos de Rol según tipo_rol ---
// Escucha cambios en tipo_rol para mostrar campos específicos
function initTipoRolListeners() {
    $('#asignaciones_rol_formset').off('change', '.rol-tipo-selector').on('change', '.rol-tipo-selector', function() {
        console.log("DEBUG: Tipo de rol cambiado. Actualizando visibilidad...");
        const formRow = $(this).closest('.formset-row');
        toggleCamposPorTipo(formRow);

        const rolType = $(this).val();
        formRow.find('.formset-row-unidad').each(function() {
            $(this).attr('data-tipo_rol', rolType);
            $(this).find('input[name$="-tipo_rol"]').val(rolType);
            console.log("DEBUG: Sincronizado tipo_rol en fila unidad:", rolType);
        });
    });
    // ✅ Se dispara la función para las filas de roles existentes al cargar.
    $('.formset-row').each(function() {
        toggleCamposPorTipo($(this));
    });
}

function toggleCamposPorTipo(formRow) {
    console.log("DEBUG: toggleCamposPorTipo - Fila recibida (elemento DOM):", formRow[0]);
    var tipoRolSelector = formRow.find('.rol-tipo-selector');

    if (tipoRolSelector.length === 0) {
        console.error("ERROR: Selector de tipo de rol (.rol-tipo-selector) no encontrado dentro de la fila:", formRow[0]);
        return;
    }
    var tipoRol = tipoRolSelector.val();

    var $docenteHeader = formRow.find('.docente-header-group');
    var $nodocenteHeader = formRow.find('.nodocente-header-group');
    var $becarioHeader = formRow.find('.becario-header-group');

    function getGroupElements(startHeader, nextHeader) {
        if (startHeader.length === 0) return $();
        var elements = startHeader;
        var stopSelector = 'h6.mt-3';
        if (nextHeader && nextHeader.length > 0) {
            stopSelector += ', #' + nextHeader.attr('id');
        } else {
            stopSelector += ', .mb-3.form-check, .nested-formset-card';
        }
        elements = elements.add(startHeader.nextUntil(nextHeader.length ? nextHeader : '.nested-formset-card, .mb-3.form-check'));
        return elements;
    }

    var docenteGroup = getGroupElements($docenteHeader, $nodocenteHeader);
    var nodocenteGroup = getGroupElements($nodocenteHeader, $becarioHeader);
    var becarioGroup = getGroupElements($becarioHeader, formRow.find('.mb-3.form-check'));

    docenteGroup.addClass('d-none');
    nodocenteGroup.addClass('d-none');
    becarioGroup.addClass('d-none');

    if (tipoRol === 'DOCENTE') {
        console.log("DEBUG: Tipo de rol es DOCENTE.");
        docenteGroup.removeClass('d-none');
    } else if (tipoRol === 'NODOCENTE') {
        console.log("DEBUG: Tipo de rol es NODOCENTE.");
        nodocenteGroup.removeClass('d-none');
    } else if (tipoRol === 'BECARIO') {
        console.log("DEBUG: Tipo de rol es BECARIO.");
        becarioGroup.removeClass('d-none');
    }
}


// ===========================================================
// 🔄 Lógica global para agregar/eliminar roles y unidades
// ===========================================================
function initGlobalFormsetLogic() {
    console.log("📦 Inicializando lógica global de formsets");

    // -------------------------------
    // EVENTO: Agregar nuevo rol o nueva unidad
    // -------------------------------
    $(document).off('click', '#add_rol_form, .add-unidad-form').on('click', '#add_rol_form, .add-unidad-form', function(e) {
        e.preventDefault();
        const addBtn = $(this);

        // 🚀 CASO 1: NUEVO ROL
        if (addBtn.is('#add_rol_form')) {
            const formsetContainer = $('#asignaciones_rol_formset');
            const templateElement = $('#empty_form_template');
            
            // Obtener los inputs del management form del formset principal
            let totalFormsInput = formsetContainer.find('input[name="roles_personal-TOTAL_FORMS"]');
            let totalForms = parseInt(totalFormsInput.val(), 10) || 0;
            const newIndex = totalForms;

            console.log("➕ Añadiendo nuevo ROL con índice:", newIndex);

            // Clonar toda la plantilla oculta del rol
            const newFormElement = templateElement.clone(true);
            newFormElement.removeAttr('id').removeAttr('style').show();
            
            // Reemplazar todos los __prefix__ con el nuevo índice en el HTML clonado
            const newHtml = newFormElement.html().replace(/__prefix__/g, newIndex);
            newFormElement.html(newHtml);

            // Añadir manualmente el management_form para el formset anidado
            const nestedFormsetContainer = newFormElement.find('.nested-formset-container');
            if (nestedFormsetContainer.length) {
                const nestedPrefix = `roles_personal-${newIndex}-asignacionunidad`;
                const managementFormHtml = `
                    <input type="hidden" name="${nestedPrefix}-TOTAL_FORMS" value="0" id="id_${nestedPrefix}-TOTAL_FORMS">
                    <input type="hidden" name="${nestedPrefix}-INITIAL_FORMS" value="0" id="id_${nestedPrefix}-INITIAL_FORMS">
                    <input type="hidden" name="${nestedPrefix}-MIN_NUM_FORMS" value="0" id="id_${nestedPrefix}-MIN_NUM_FORMS">
                    <input type="hidden" name="${nestedPrefix}-MAX_NUM_FORMS" value="1000" id="id_${nestedPrefix}-MAX_NUM_FORMS">
                `;
                nestedFormsetContainer.prepend(managementFormHtml);
            }

            // Insertar en el contenedor principal
            formsetContainer.append(newFormElement);

            // Resetear select2 en el nuevo rol
            const tipoRolSelect = newFormElement.find('.rol-tipo-selector');
            if (tipoRolSelect.length) {
                tipoRolSelect.next('.select2-container').remove();
                tipoRolSelect.removeClass('select2-hidden-accessible').removeAttr('data-select2-id');
                tipoRolSelect.val(tipoRolSelect.find('option').first().val());
                if (!tipoRolSelect.data('select2')) tipoRolSelect.select2();
                tipoRolSelect.trigger('change');
            }

            // Actualizar contador de roles
            totalFormsInput.val(newIndex + 1);
            updateFormCounters(formsetContainer);
        }

        // 🚀 CASO 2: NUEVA UNIDAD
        else {
            const nestedContainer = addBtn.closest('.nested-formset-container');
            if (!nestedContainer.length) {
                console.error("❌ No se encontró contenedor anidado de unidades.");
                return;
            }

            const rolFormsetPrefix = nestedContainer.data('prefix'); // ej: "roles_personal-0-asignacionunidad"
            console.log("➕ Añadiendo nueva UNIDAD dentro de:", rolFormsetPrefix);

            const templateElement = $('#empty_form_template .unidad-empty-form-template').first();
            if (!templateElement.length) {
                console.error("❌ Plantilla de unidad no encontrada.");
                return;
            }

            let totalFormsInput = nestedContainer.find(`input[name="${rolFormsetPrefix}-TOTAL_FORMS"]`);
            if (!totalFormsInput.length) {
                console.error(`❌ No se encontró management_form para ${rolFormsetPrefix}`);
                return;
            }
            let totalForms = parseInt(totalFormsInput.val(), 10) || 0;
            const newIndex = totalForms;

            const newFormElement = templateElement.clone(true);
            newFormElement.removeAttr('style').show();

            // 🔑 CORRECCIÓN CLAVE: Reemplazar tanto el prefijo del rol como el prefijo de la plantilla
            const newHtml = newFormElement.html().replace(/__prefix__-asignacionunidad-__prefix__/g, `${rolFormsetPrefix}-${newIndex}`);
            newFormElement.html(newHtml);

            // Insertar la nueva fila en el contenedor
            const insertionPoint = nestedContainer.find('.unidad-formset-rows').length ? nestedContainer.find('.unidad-formset-rows') : nestedContainer;
            insertionPoint.append(newFormElement);
            
            // Inicializar select2
            newFormElement.find('.select2').each(function() {
                const $select = $(this);
                $select.next('.select2-container').remove();
                $select.removeClass('select2-hidden-accessible').removeAttr('data-select2-id');
                $select.val(null);
                if (!$select.data('select2')) $select.select2();
            });

            // Actualizar contador
            totalFormsInput.val(newIndex + 1);
            updateFormCounters(nestedContainer);

            // 🔑 REFACTORIZADO: Obtener el rolType usando la nueva función
            const rolType = getRolTypeFromElement(addBtn);
            console.log("✅ RolType final detectado:", rolType);

            // Cargar unidades si corresponde
            const unidadTipoSel = newFormElement.find('.unidad-tipo-selector').first();
            const unidadSel = newFormElement.find('.unidad-seleccionada-selector').first();

            if (unidadTipoSel.length) {
                loadUnitsForType(unidadTipoSel.val(), unidadSel, null, newFormElement, rolType);
            }
        }
    });

    // -------------------------------
    // EVENTO: Eliminar rol o unidad
    // -------------------------------
    $(document).off('click', '.remove-item-formset').on('click', '.remove-item-formset', function() {
        const row = $(this).closest('.formset-row');
        row.find('input[type="checkbox"][id$="-DELETE"]').prop('checked', true);
        row.hide();
        updateFormCounters($('#asignaciones_rol_formset'));
    });

    $(document).off('click', '.remove-item-formset-unidad').on('click', '.remove-item-formset-unidad', function() {
        const row = $(this).closest('.formset-row-unidad');
        const container = row.closest('.nested-formset-container');
        row.find('input[type="checkbox"][id$="-DELETE"]').prop('checked', true);
        row.hide();
        updateFormCounters(container);
    });

    // -------------------------------
    // Función auxiliar: actualizar contadores visibles
    // -------------------------------
    function updateFormCounters(formsetContainer) {
        let visibleForms = 0;
        const rowSelector = formsetContainer.hasClass('nested-formset-container') ? '.formset-row-unidad' : '.formset-row';
        const counterClass = formsetContainer.hasClass('nested-formset-container') ? '.form-counter-unidad' : '.form-counter';

        formsetContainer.find(rowSelector).each(function() {
            const deleteCheckbox = $(this).find('input[type="checkbox"][id$="-DELETE"]');
            if (!deleteCheckbox.is(':checked') && $(this).is(':visible')) {
                const counterElement = $(this).find(counterClass);
                if (counterElement.length) counterElement.text(visibleForms + 1);
                visibleForms++;
            }
        });
    }

    // Inicializar contadores existentes
    $('[data-prefix]').each(function() {
        updateFormCounters($(this));
    });
}

// --- Funciones auxiliares ---
function getRolTypeFromElement(element) {
    // 1. Intentar desde la fila del rol
    let rolRow = element.closest('.formset-row');
    if (rolRow.length) {
        let rolType = rolRow.find('.rol-tipo-selector').val();
        if (rolType) {
            console.log("✅ (desde rolRow) rolType detectado:", rolType);
            return rolType;
        }
    }

    // 2. Intentar desde el prefijo del formset (fallback)
    const container = element.closest('.nested-formset-container');
    if (container.length) {
        const prefix = container.data('prefix');
        if (prefix) {
            const parts = prefix.split('-');
            const rolIndex = parts[1];
            const rolType = $(`#id_roles_personal-${rolIndex}-tipo_rol`).val();
            if (rolType) {
                console.log("✅ (fallback por prefix) rolType detectado:", rolType);
                return rolType;
            }
        }
    }
    
    // 3. Intento desde el ID del elemento
    const id = element.attr('id');
    if (id && id.includes('rol-type-selector')) {
        const value = element.val();
        if (value) {
            console.log(`✅ (fallback por id) rolType detectado desde id: ${value}`);
            return value;
        }
    }
    
    console.warn("⚠️ RolType no detectado. Retornando null.");
    return null;
}
// --- Lógica de unidades unificada en una sola función de carga. ---
function loadUnitsForType(unitType, unitSelectElement, initialSelectedId = null, formRow = null, rolType = null) {
    const $unitSelect = $(unitSelectElement);
    if (!formRow) formRow = $unitSelect.closest('.formset-row');
    
    if (!rolType) {
        rolType = formRow.find('.rol-tipo-selector').val() || '';
        console.log("DEBUG: rolType no se pasó, se obtiene del selector del rol padre:", rolType);
    }

    console.log(`DEBUG: Realizando llamada AJAX con unitType: ${unitType} y rol_tipo: ${rolType}`);

    $unitSelect.prop('disabled', true).empty().append('<option>Cargando unidades...</option>');
    if ($unitSelect.data('select2')) $unitSelect.val(null);

    $.ajax({
        url: `/personal/get_units_by_type_ajax/?unit_type=${unitType}&tipo_rol=${rolType}`,
        method: 'GET',
        success: function(response) {
            const unitsData = response.units || [];
            $unitSelect.empty().append('<option value="">--- Seleccione una unidad específica ---</option>');
            $.each(unitsData, function(_, unit) {
                const option = $('<option>').val(unit.id).text(unit.nombre);
                // Si el ID de la unidad coincide con el inicial, se selecciona.
                if (String(unit.id) === String(initialSelectedId)) {
                    option.attr('selected', 'selected');
                    console.log(`DEBUG: Unidad ${unit.nombre} preseleccionada.`);
                }
                $unitSelect.append(option);
            });
            $unitSelect.prop('disabled', false);

            if ($unitSelect.data('select2')) {
                $unitSelect.val(initialSelectedId).trigger('change');
            }
            console.log("DEBUG: Finalizada la carga de unidades. Valor inicial preseleccionado:", initialSelectedId);
        },
        error: function(xhr, status, error) {
            console.error("Error al cargar unidades:", error);
            $unitSelect.empty().append('<option value="">Error al cargar unidades</option>').prop('disabled', true).val(null);
            if ($unitSelect.data('select2')) {
                $unitSelect.trigger('change');
            }
        }
    });
}


function handleFormsetSubmission($form, url) {
    console.log("➡️ Envío AJAX: Recolectando todos los datos del formulario de manera segura.");
    
    // 🔑 CORRECCIÓN CLAVE: Usar el constructor FormData directamente
    // Esto asegura que todos los campos, incluso los añadidos dinámicamente, se capturen correctamente.
    const formData = new FormData($form[0]);
    
    // Deshabilitar el botón y mostrar el spinner
    const $submitButton = $form.find('button[type="submit"], input[type="submit"]');
    const originalBtnHtml = $submitButton.html();
    $submitButton.prop('disabled', true).html('<span class="spinner-border spinner-border-sm"></span> Guardando...');

    // Opcional: Para depuración, puedes ver los datos en la consola
    console.log("DEBUG: --- FormData a enviar ---");
    for (let pair of formData.entries()) {
        console.log(pair[0], ":", pair[1]);
    }
    console.log("DEBUG: -----------------------");

    $.ajax({
        url: url,
        type: 'POST',
        data: formData,
        processData: false,
        contentType: false,
        dataType: 'json',
        headers: { 'X-CSRFToken': getCookie('csrftoken') },
        timeout: 20000,
        success: function(response) {
            if (response && response.success === false && response.errors) {
                let mensajes = [];
                // Manejar errores de formulario principal
                if (response.errors.personal_form) {
                    for(const key in response.errors.personal_form) {
                         mensajes.push(`<b>${key}</b>: ${escapeHtml(response.errors.personal_form[key])}`);
                    }
                }
                // Manejar errores de formsets anidados
                if (response.errors.nested_formsets) {
                    for(const formsetKey in response.errors.nested_formsets) {
                         response.errors.nested_formsets[formsetKey].forEach((err, index) => {
                             if (Object.keys(err).length > 0) {
                                 for(const key in err) {
                                      mensajes.push(`<b>${formsetKey} - Formulario ${index + 1} - ${key}</b>: ${escapeHtml(err[key])}`);
                                 }
                             }
                         });
                    }
                }
                 // Manejar errores de formsets principales
                if (response.errors.asignacion_rol_formset) {
                    response.errors.asignacion_rol_formset.forEach((err, index) => {
                         if (Object.keys(err).length > 0) {
                             for(const key in err) {
                                 mensajes.push(`<b>Asignación Rol ${index + 1} - ${key}</b>: ${escapeHtml(err[key])}`);
                             }
                         }
                    });
                }
                Swal.fire({
                    icon: 'error',
                    title: 'Errores en el formulario',
                    html: mensajes.join('<br>'),
                    confirmButtonText: 'Corregir'
                });
            } else if (response && response.success === true) {
                Swal.fire({
                    title:'¡Guardado!',
                    text: response.message || 'Guardado correctamente.',
                    icon:'success',
                    timer:1500,
                    showConfirmButton:false
                }).then(() => {
                    if (response.redirect_url) {
                        $('#main-content').load(response.redirect_url, function() {
                            if (typeof initPersonalListLogic === "function") initPersonalListLogic();
                        });
                    }
                });
            } else {
                Swal.fire({
                    icon:'warning',
                    title:'Respuesta inesperada',
                    text:'El servidor devolvió una respuesta válida pero inesperada.'
                });
                console.warn("Respuesta inesperada:", response);
            }
        },
        error: function(xhr, status, error) {
            console.error("⛔ Error servidor:", status, error);
            console.error("XHR status:", xhr.status);
            console.error("XHR responseText (primeros 2000 chars):", xhr.responseText ? xhr.responseText.substring(0, 2000) : '');

            let errorHtml = `Status: ${xhr.status} - ${escapeHtml(status)}`;
            if (xhr.responseText) {
                try {
                    const responseJson = JSON.parse(xhr.responseText);
                    let mensajes = [];
                    // Mejorado para manejar diferentes tipos de errores devueltos por la vista
                    if (responseJson.errors) {
                         const personalFormErrors = responseJson.errors.personal_form;
                         if (personalFormErrors && Object.keys(personalFormErrors).length > 0) {
                             for(const key in personalFormErrors) {
                                 mensajes.push(`<b>Personal Form - ${key}</b>: ${escapeHtml(personalFormErrors[key])}`);
                             }
                         }
                         const rolFormsetErrors = responseJson.errors.asignacion_rol_formset;
                         if (rolFormsetErrors && Array.isArray(rolFormsetErrors)) {
                              rolFormsetErrors.forEach((err, index) => {
                                  if (Object.keys(err).length > 0) {
                                      for(const key in err) {
                                          mensajes.push(`<b>Asignación Rol ${index + 1} - ${key}</b>: ${escapeHtml(err[key])}`);
                                      }
                                  }
                              });
                         }
                         const nestedFormsetErrors = responseJson.errors.nested_formsets;
                         if (nestedFormsetErrors) {
                             for(const formsetKey in nestedFormsetErrors) {
                                  nestedFormsetErrors[formsetKey].forEach((err, index) => {
                                      if (Object.keys(err).length > 0) {
                                         for(const key in err) {
                                              mensajes.push(`<b>${formsetKey} - Formulario ${index + 1} - ${key}</b>: ${escapeHtml(err[key])}`);
                                         }
                                      }
                                  });
                             }
                         }
                         if (mensajes.length > 0) {
                             errorHtml += `<br><br>${mensajes.join('<br>')}`;
                         } else {
                             errorHtml += `<br><b>Respuesta del servidor:</b><br><pre style="white-space:pre-wrap">${escapeHtml(xhr.responseText)}</pre>`;
                         }
                    } else {
                         errorHtml += `<br><pre style="white-space:pre-wrap">${escapeHtml(responseJson.message || responseJson.detail || 'Error desconocido')}</pre>`;
                    }
                } catch (e) {
                     errorHtml += `<br><b>Error de parsing de JSON:</b><br><pre style="white-space:pre-wrap">${escapeHtml(xhr.responseText.substring(0, 1000))}</pre>`;
                }
            }

            if (xhr.status === 403) {
                 Swal.fire({ icon: 'error', title: 'Error CSRF o permisos', html: 'No se pudo procesar la solicitud (403). Verifique que esté autenticado y que el token CSRF sea válido.' });
            } else if (xhr.status === 302 || xhr.status === 0) {
                 Swal.fire({ icon: 'warning', title: 'Redirección o problema de conexión', html: `La petición fue redirigida o no se completó (status ${xhr.status}). Puede ser que la sesión haya expirado.` });
            } else if (xhr.status === 500) {
                 Swal.fire({ icon: 'error', title: 'Error interno (500)', html: `El servidor devolvió un error interno. Mensaje: <pre style="white-space:pre-wrap">${escapeHtml(xhr.responseText.replace(/<[^>]+>/g,'').substring(0,800))}</pre><br>Revise la consola del navegador y la terminal del servidor para la traza completa.` });
            } else {
                 Swal.fire({ icon: 'error', title: 'Error al guardar', html: errorHtml });
            }
        },
        complete: function() {
            $submitButton.prop('disabled', false).html(originalBtnHtml || '<i class="fas fa-save me-2"></i>Guardar');
        }
    });
}


/**
 * Escapa caracteres HTML para prevenir inyección en mensajes de alerta.
 * @param {string} unsafe El string a sanear.
 * @returns {string} El string seguro.
 */
function escapeHtml(unsafe) {
    return unsafe
           .replace(/&/g, "&amp;")
           .replace(/</g, "&lt;")
           .replace(/>/g, "&gt;")
           .replace(/"/g, "&quot;")
           .replace(/'/g, "&#039;");
}


// --- Lógica del modal para añadir nuevo título 🧾 Modal para añadir nuevo título
function initModalTitulo() {
    console.log("📥 Inicializando lógica del modal de Título");
    const modalElement = document.getElementById('addTituloModal');
    if (!modalElement) {
        console.warn("⚠️ Modal 'addTituloModal' no encontrado en el DOM");
        return;
    }
    const modalBody = $('#titulo-modal-body');

    $('#addTituloModal').off('show.bs.modal').on('show.bs.modal', function () {
        console.log("➡️ Mostrando modal de Título...");
        modalBody.html('<p>Cargando formulario...</p>'); 

        $.get('/personal/crear_titulo_modal_ajax/') 
            .done(function (html) {
                modalBody.html(html); 
                modalBody.find('.select2').each(function() {
                        const $this = $(this);
                        if ($this.data('select2')) {
                            $this.select2('destroy'); // Destruye cualquier instancia Select2 anterior
                            console.log("DEBUG: Destruyendo Select2 existente para:", this);
                        }
                        $this.next('.select2-container').remove(); // Elimina el contenedor visual de Select2
                        $this.removeAttr('data-select2-id'); // Limpia el atributo data-select2-id

                        $this.select2({
                            // Opcional: Para asegurar que el dropdown se muestre correctamente dentro del modal
                            dropdownParent: $('#addTituloModal') 
                        });
                        console.log("DEBUG: Select2 inicializado en modal de título para:", this);
                    });

                    // Si tu TituloForm incluye un DateInput, podrías necesitar inicializarlo aquí también
                    // Por ejemplo, si usas Flatpickr:
                    // modalBody.find('input[type="date"]').flatpickr({}); 
                })

            .fail(function () {
                modalBody.html('<p class="text-danger">Error al cargar el formulario.</p>'); 
            });
    });

    $('#saveTituloBtn').off('click').on('click', function () {
        const form = modalBody.find('form'); 
        if (!form.length) {
            console.error("No se encontró el formulario de título en el modal.");
            return;
        }
        const formData = new FormData(form[0]);

        $.ajax({
            url: form.attr('action'), 
            method: 'POST',
            data: formData,
            processData: false, 
            contentType: false, 
            success: function (response) {
                if (response.success) {
                    const select = $('#id_titulos_obtenidos'); 
                    const option = new Option(response.nombre, response.id, true, true); 
                    
                    if (!select.find(`option[value="${response.id}"]`).length) {
                        select.append(option);
                    }
                    select.val(select.val() ? [...select.val(), response.id] : [response.id]).trigger('change');
                    
                    $('#addTituloModal').modal('hide'); 
                } else {
                    $('#titulo-modal-body').html(response.html); 
                    $('#titulo-modal-body').find('.select2').select2(); 
                }
            },
            error: function () {
                $('#titulo-modal-body').html('<p class="text-danger">Error al guardar el título. Intente nuevamente.</p>');
            }
        });
    });
}

// --- Lógica del modal para subir nuevo Adjunto
function initModalAdjunto() {
    console.log("📁 Inicializando lógica del modal de Adjunto");

    const modalElement = document.getElementById('uploadAdjuntoModal');
    if (!modalElement) {
        console.warn("⚠️ Modal 'uploadAdjuntoModal' no encontrado en el DOM");
        return;
    }

    let currentDocumentFieldSelector = null;

    // 1. Listener para el botón que abre el modal.
    $(document).off('click', '.btn-add-adjunto').on('click', '.btn-add-adjunto', function() {
        console.log("➡️ Clic en el botón 'btn-add-adjunto' detectado. Asignando IDs...");
        
        const button = $(this);
        const parentContentTypeId = button.data('content-type-id');
        const parentObjectId = button.data('object-id');
        currentDocumentFieldSelector = button.data('target-field');

        const modalForm = $('#uploadAdjuntoModal');
        modalForm.find('#content_type_id').val(parentContentTypeId);
        modalForm.find('#object_id').val(parentObjectId);

        console.log("✔️ IDs asignados - ContentType ID:", parentContentTypeId, " | Object ID:", parentObjectId);

        $('#uploadAdjuntoModal').modal('show');
    });

    // 2. Listener para cuando el modal se muestra. Aquí reiniciamos el formulario.
    $('#uploadAdjuntoModal').on('show.bs.modal', function () {
        console.log("➡️ Mostrando modal de Adjunto...");
        const form = $('#upload-adjunto-form');
        form[0].reset(); 
        form.find('.invalid-feedback').remove();
        form.find('.is-invalid').removeClass('is-invalid');
        form.find('.alert').remove();
    });

    // 2.1. Listener para mostrar el nombre del archivo en el modal al seleccionarlo
    $('#id_adjunto_archivo').on('change', function() {
        const fileName = $(this).val().split('\\').pop();
        $('#file-name-display').text(fileName || 'Seleccionar archivo'); 
    });

    // --- Lógica para eliminar adjunto (temporal o permanente) ---
    $(document).off('click', '.btn-remove-adjunto').on('click', '.btn-remove-adjunto', function() {
        console.log("➡️ Clic en el botón 'btn-remove-adjunto' detectado.");
        const button = $(this);

        // --- LÓGICA REVISADA: Usamos navegación DOM para encontrar los elementos
        const adjuntoFieldGroup = button.closest('.adjunto-field-group');
        const hiddenInput = adjuntoFieldGroup.find('input[type="hidden"]');
        const displaySpan = adjuntoFieldGroup.find('.form-control'); // Usamos una clase o selector más genérico
        const removeButton = button;
        const addButton = adjuntoFieldGroup.find('.btn-add-adjunto');
        
        const currentFileName = displaySpan.text();
        const tempId = hiddenInput.val(); // Obtenemos el valor del campo oculto

        Swal.fire({
            title: `¿Estás seguro?`,
            text: `Se eliminará el archivo "${currentFileName}" de este formulario.`,
            icon: 'warning',
            showCancelButton: true,
            confirmButtonColor: '#d33',
            cancelButtonColor: '#3085d6',
            confirmButtonText: 'Sí, eliminar',
            cancelButtonText: 'Cancelar'
        }).then((result) => {
            if (result.isConfirmed) {
                // Si hay un ID temporal, llamamos al backend para eliminar
                if (tempId) {
                    // Lógica para la eliminación en el backend
                    const apiUrl = '/documental/eliminar_adjunto_api/';
                    const csrftoken = $('input[name="csrfmiddlewaretoken"]').val();

                    $.ajax({
                        url: apiUrl,
                        method: 'POST',
                        headers: {
                            'X-CSRFToken': csrftoken
                        },
                        data: {
                            adjunto_id: tempId
                        },
                        success: function(response) {
                            if (response.success) {
                                console.log(`✅ Archivo con ID ${tempId} eliminado del servidor.`);
                                resetAdjuntoState();
                                Swal.fire({
                                    title: 'Eliminado',
                                    text: 'El adjunto ha sido eliminado permanentemente.',
                                    icon: 'success',
                                    timer: 1500,
                                    showConfirmButton: false
                                });
                            } else {
                                Swal.fire('Error', response.message || 'No se pudo eliminar el adjunto.', 'error');
                            }
                        },
                        error: function() {
                            Swal.fire('Error', 'Hubo un error de conexión al intentar eliminar el adjunto.', 'error');
                        }
                    });
                } else {
                    // Si no hay ID, solo eliminamos del formulario (eliminación temporal)
                    console.log(`ℹ️ No hay ID de adjunto. Eliminando solo del formulario.`);
                    resetAdjuntoState();
                    Swal.fire({
                        title: 'Eliminado',
                        text: 'El adjunto ha sido eliminado del formulario.',
                        icon: 'success',
                        timer: 1500,
                        showConfirmButton: false
                    });
                }
            }
        });

        // Función para resetear el estado del adjunto en la UI
        // Esta función ahora usa las variables definidas en el ámbito del click handler
        function resetAdjuntoState() {
            hiddenInput.val('');
            displaySpan.text('Ningún archivo adjunto');
            removeButton.hide();
            if (addButton.length) {
                addButton.show();
            }
        }
    });

    // 3. Listener para la subida del formulario usando el evento submit.
    $('#upload-adjunto-form').off('submit').on('submit', function (e) {
        e.preventDefault();

        const form = $(this);
        const submitBtn = form.find('button[type="submit"]');

        submitBtn.prop('disabled', true).text('Subiendo...');
        
        const csrftoken = form.find('input[name="csrfmiddlewaretoken"]').val();
        
        if (!csrftoken) {
            console.error('❌ Token CSRF no encontrado. La solicitud fallará.');
            const modalBody = form.find('.modal-body');
            modalBody.prepend('<div class="alert alert-danger fade show" role="alert">Error de seguridad: No se pudo obtener el token CSRF. Recargue la página e intente nuevamente.</div>');
            submitBtn.prop('disabled', false).text('Guardar Adjunto');
            return;
        }
        
        // --- LÓGICA CLAVE: PREPARACIÓN Y ENVÍO DE DATOS ---
        const formData = new FormData();
        
        const inputFile = $('#id_adjunto_archivo')[0].files[0];
        let titulo = form.find('#id_adjunto_titulo').val(); 
        const objectId = form.find('#object_id').val();
        const contentTypeId = form.find('#content_type_id').val();
        
        if (!inputFile) {
            Swal.fire({
                icon: 'warning',
                title: 'Archivo no seleccionado',
                text: 'Por favor, selecciona un archivo para subir.',
                timer: 2000,
                showConfirmButton: false
            });
            submitBtn.prop('disabled', false).text('Guardar Adjunto');
            return;
        }

        if (!titulo.trim()) {
            titulo = inputFile.name;
        }
        
        formData.append('archivo', inputFile);
        formData.append('titulo', titulo);
        formData.append('object_id', objectId);
        formData.append('content_type_id', contentTypeId);
        
        let apiUrl = '';
        if (objectId === 'None' || objectId === '') {
            console.log("ℹ️ Subiendo archivo temporalmente. El objeto principal aún no se ha guardado.");
            apiUrl = '/documental/subir_adjunto_temp_api/'; 
        } else {
            console.log("ℹ️ Subiendo archivo definitivo. Object ID:", objectId);
            apiUrl = form.attr('action') || '/documental/subir_adjunto_api/';
        }
        
        console.log("URL de la API a usar:", apiUrl);
        
        $.ajax({
            url: apiUrl,
            method: 'POST',
            data: formData,
            processData: false, 
            contentType: false, 
            headers: {
                'X-CSRFToken': csrftoken 
            },
            success: function (response) {
                if (response.success) {
                    if (response.temp_id && currentDocumentFieldSelector) {
                        const targetField = $(currentDocumentFieldSelector);
                        if (targetField.length) {
                            targetField.val(response.temp_id);
                            
                            // Encuentra el contenedor padre y luego los botones
                            const adjuntoGroup = targetField.closest('.adjunto-field-group');
                            const fileNameDisplay = adjuntoGroup.find('.form-control');
                            const removeButton = adjuntoGroup.find('.btn-remove-adjunto');
                            const addButton = adjuntoGroup.find('.btn-add-adjunto');

                            fileNameDisplay.text(titulo);
                            removeButton.show();
                            addButton.hide();
                            
                            console.log(`✅ Archivo subido temporalmente. ID temporal: ${response.temp_id}`);
                            Swal.fire({
                                icon: 'success',
                                title: 'Adjunto guardado temporalmente',
                                text: `Archivo "${titulo}" subido temporalmente. Este se guardará definitivamente al guardar todo el formulario.`,
                                timer: 2000,
                                showConfirmButton: false
                            });
                        }
                    } else {
                        console.log("✅ Archivo adjunto subido exitosamente.");
                        const modalBody = form.find('.modal-body');
                        modalBody.prepend(`<div class="alert alert-success fade show" role="alert">${response.message}</div>`);
                    }

                    setTimeout(() => {
                        $('#uploadAdjuntoModal').modal('hide'); 
                    }, 2000); 
                } else {
                    form.find('.invalid-feedback').remove();
                    form.find('.is-invalid').removeClass('is-invalid');
                    
                    for (const fieldName in response.errors) {
                        const field = $(`#id_adjunto_${fieldName}`);
                        const errorList = response.errors[fieldName].map(err => `<div class="invalid-feedback d-block">${err}</div>`).join('');
                        field.addClass('is-invalid').after(errorList);
                    }
                }
            },
            error: function () {
                const modalBody = form.find('.modal-body');
                modalBody.prepend('<div class="alert alert-danger fade show" role="alert">Error al subir el adjunto. Posiblemente faltan datos o la conexión falló.</div>');
            },
            complete: function () {
                submitBtn.prop('disabled', false).text('Guardar Adjunto');
            }
        });
    });
}

// --- Lógica del modal para subir nuevo documento 
function initModalDocumento() {
    console.log("📁 Inicializando lógica del modal de Documento");

    const modalElement = document.getElementById('addDocumentoModal');
    if (!modalElement) {
        console.warn("⚠️ Modal 'addDocumentoModal' no encontrado en el DOM");
        return;
    }

    const modalBody = $('#documento-modal-body');
    let currentDocumentField = null; 

    // Este es el listener del botón para abrir el modal, que debes tener en tu PersonalForm
    $(document).off('click', '.btn-add-document').on('click', '.btn-add-document', function() {
        currentDocumentField = $(this).data('target-field'); 
        $('#addDocumentoModal').modal('show');
    });

    $('#addDocumentoModal').off('show.bs.modal').on('show.bs.modal', function () {
        console.log("➡️ Mostrando modal de Documento...");
        modalBody.html('<p>Cargando formulario...</p>');

        $.get('/documental/crear_documento_modal_ajax/') 
            .done(function (html) {
                modalBody.html(html);
                // Reinicialización robusta de Select2
                modalBody.find('.select2').each(function() {
                    const $this = $(this);
                    if ($this.data('select2')) {
                        $this.select2('destroy');
                    }
                    $this.next('.select2-container').remove();
                    $this.removeAttr('data-select2-id');

                    $this.select2({
                        dropdownParent: $('#documento-modal-body') // Importante para Select2 dentro de modales
                    });
                });
                // También inicializar cualquier campo de fecha si usas un datepicker aquí
                // modalBody.find('input[type="date"]').flatpickr(); // Ejemplo para Flatpickr
            })
            .fail(function () {
                modalBody.html('<p class="text-danger">Error al cargar el formulario de documento.</p>');
            });
    });

    $('#saveDocumentoBtn').off('click').on('click', function () {
        const form = modalBody.find('form');
        if (!form.length) {
            console.error("No se encontró el formulario de documento en el modal.");
            return;
        }
        const formData = new FormData(form[0]);

        // Asegúrate de que el CSRF token se incluya, especialmente con FormData
        // Aunque FormData de un formulario ya lo incluye si está en el HTML
        // formData.append('csrfmiddlewaretoken', $('[name="csrfmiddlewaretoken"]').val());

        $.ajax({
            url: form.attr('action') || '/documental/guardar_documento_ajax/', // Usa el action del formulario o el fallback
            method: 'POST',
            data: formData,
            processData: false,
            contentType: false,
            success: function (response) {
                if (response.success) {
                    if (currentDocumentField) {
                        const select = $(currentDocumentField);
                        const option = new Option(response.titulo, response.id, true, true); 
                        
                        // Añade el nuevo documento al Select2 principal
                        if (!select.find(`option[value="${response.id}"]`).length) {
                            select.append(option);
                        }
                        // Actualiza la selección
                        if (select.prop('multiple')) {
                            select.val(select.val() ? [...select.val(), response.id] : [response.id]).trigger('change');
                        } else {
                            // Si el campo es de selección única, selecciona solo el nuevo documento
                            select.val(response.id).trigger('change');
                        }
                    }
                    $('#addDocumentoModal').modal('hide'); 
                } else {
                    $('#documento-modal-body').html(response.html); 
                    // ¡Importante! Reinicializar Select2 y datepickers en caso de errores de validación
                    $('#documento-modal-body').find('.select2').each(function() {
                        const $this = $(this);
                        if ($this.data('select2')) { $this.select2('destroy'); }
                        //$this.next('.select2-container').remove();
                        //$this.removeAttr('data-select2-id');
                        $this.select2({ 
                            dropdownParent: $('#addDocumentoModal')
                        });
                    });
                    // Si usas Flatpickr o similar
                    // $('#documento-modal-body').find('input[type="date"]').flatpickr();
                }
            },
            error: function () {
                $('#documento-modal-body').html('<p class="text-danger">Error al subir el documento. Intente nuevamente.</p>');
            }
        });
    });
}




// Ejecutar la función de inicialización cuando el DOM esté listo
$(document).ready(function () {
    // Asegurarse de que el contenedor principal del formulario existe
    if ($('#personal-main-form').length) {
        initPersonalForm();
    } else {
        console.warn("⚠️ Contenedor de formulario principal (#personal-main-form) no encontrado. No se inicializará la lógica del formulario.");
    }
});



//Script para la logicas de Pantalla LISTA PERSONAL 
function initPersonalListLogic() {
    // ⚙️ Inicializando la lógica de búsqueda, filtros y botones de acción.
    console.log("⚙️ Inicializando la lógica de la lista de personal.");

    // Selectores para los elementos de filtro y búsqueda
    const searchInput = $('#search-input');
    const statusFilter = $('#status-filter');
    const estamentoFilter = $('#estamento-filter');
    const unidadFilter = $('#unidad-filter'); 
    const downloadPdfBtn = $('#download-pdf-btn');
    const personalRows = $('#dataTable tbody tr');

    // Función principal para aplicar todos los filtros y la búsqueda
    function applyFilters() {
        // Obtenemos los valores de los filtros, convertimos a minúsculas y eliminamos espacios para una coincidencia precisa
        const searchText = searchInput.val().toLowerCase().trim();
        const selectedStatus = statusFilter.val().toLowerCase();
        const selectedEstamento = estamentoFilter.val().toLowerCase();
        // El valor del filtro de unidad también se convierte a minúsculas y se limpia para coincidir con la plantilla
        const selectedUnidad = unidadFilter.val().toLowerCase().replace(/\s/g, ''); 

        console.log(`🔍 Filtros aplicados:
        Texto: "${searchText}", Estado: "${selectedStatus}", 
        Estamento: "${selectedEstamento}", Unidad: "${selectedUnidad}"`);

        personalRows.each(function() {
            const row = $(this);
            const rowData = {
                // Obtenemos los datos de la fila de la tabla
                nombre: row.find('td:eq(2)').text().toLowerCase().trim(),
                dni: row.find('td:eq(3)').text().toLowerCase().trim(),
                legajo: row.find('td:eq(1)').text().toLowerCase().trim(),
                status: row.data('status'), // 'activo' o 'baja'
                estamentos: row.data('estamentos') ? row.data('estamentos').toLowerCase() : '', 
                unidades: row.data('unidades') ? row.data('unidades').toLowerCase() : ''
            };
            
            // 1. Condición de búsqueda (nombre, DNI o legajo)
            const matchesSearch = searchText === '' || 
                                    rowData.nombre.includes(searchText) ||
                                    rowData.dni.includes(searchText) ||
                                    rowData.legajo.includes(searchText);

            // 2. Condición de filtro por estado (activo/baja)
            const matchesStatus = (selectedStatus === 'all' || rowData.status === selectedStatus);

            // 3. Condición de filtro por estamento
            // Usamos .includes() porque un personal puede tener varios estamentos
            const matchesEstamento = (selectedEstamento === 'all' || rowData.estamentos.includes(selectedEstamento));

            // 4. Condición de filtro por unidad de asignación
            // Usamos .includes() porque un personal puede tener varias unidades
            const matchesUnidad = (selectedUnidad === 'all' || rowData.unidades.includes(selectedUnidad));
            
            // Verificamos si la fila cumple con todas las condiciones
            if (matchesSearch && matchesStatus && matchesEstamento && matchesUnidad) {
                row.show();
            } else {
                row.hide();
            }
        });
    }

    /**
     * Maneja el evento de click en el botón de descarga.
     * Recoge los valores de los filtros y genera una URL para la vista de descarga.
     */
    function handleDownload() {
        console.log("📥 Generando descarga de la lista de personal en PDF...");
        const searchText = searchInput.val().toLowerCase().trim();
        const selectedStatus = statusFilter.val().toLowerCase();
        const selectedEstamento = estamentoFilter.val().toLowerCase();
        const selectedUnidad = unidadFilter.val().toLowerCase();

        // Construimos la URL con los parámetros de los filtros
        const downloadUrl = `/gestion_personal/download_personal_list_pdf/?search=${searchText}&status=${selectedStatus}&estamento=${selectedEstamento}&unidad=${selectedUnidad}`;
        
        // Abre una nueva pestaña o ventana para iniciar la descarga
        window.open(downloadUrl, '_blank');
    }

    // Vinculamos los eventos a los elementos de filtro y búsqueda
    searchInput.on('keyup', applyFilters);
    statusFilter.on('change', applyFilters);
    estamentoFilter.on('change', applyFilters);
    unidadFilter.on('change', applyFilters);
    downloadPdfBtn.on('click', handleDownload);


    // Asigna el evento para el modal de confirmación de eliminación
    $(document).on('click', '.delete-btn', function(e) {
        e.preventDefault();
        const deleteUrl = $(this).data('delete-url');
        const redirectUrl = $(this).data('redirect-url');
        const itemName = $(this).data('item-name');
        
        showDeleteConfirmationModal(deleteUrl, redirectUrl, itemName);
    });
    
    // Asigna el evento de cerrar el modal
    $(document).on('click', '#deleteConfirmationModal [data-bs-dismiss="modal"]', function() {
        $('#deleteConfirmationModal').modal('hide');
    });
}

/**
 * Muestra un modal de confirmación y maneja la eliminación con AJAX.
 *
 * @param {string} deleteUrl La URL de la vista de Django para eliminar el registro.
 * @param {string} redirectUrl La URL a la que redirigir después de la eliminación.
 * @param {string} itemName El nombre del elemento a eliminar.
 */
function showDeleteConfirmationModal(deleteUrl, redirectUrl, itemName) {
    const modal = $('#deleteConfirmationModal');
    modal.find('#deleteItemName').text(itemName);
    modal.modal('show');

    modal.find('#confirmDeleteBtn').off('click').on('click', function() {
        $.ajax({
            url: deleteUrl,
            method: 'POST',
            data: {
                'csrfmiddlewaretoken': $('input[name="csrfmiddlewaretoken"]').val()
            },
            success: function(response) {
                if (response.success) {
                    showCustomAlert("Eliminación exitosa.");
                    $('#main-content').load(redirectUrl, function() {
                        initPersonalListLogic();
                    });
                } else {
                    showCustomAlert("Error al eliminar: " + (response.error || ""));
                }
                modal.modal('hide');
            },
            error: function(xhr, status, error) {
                showCustomAlert("Error al eliminar el registro.");
                console.error("Error al eliminar:", error);
                modal.modal('hide');
            }
        });
    });
}

/**
 * Muestra una notificación personalizada en lugar de alert().
 * @param {string} message El mensaje a mostrar.
 */
function showCustomAlert(message) {
    console.log(`🔔 NOTIFICACIÓN: ${message}`);
}





