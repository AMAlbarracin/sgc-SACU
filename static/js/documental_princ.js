// static/js/documental_princ.js

// Función de inicialización específica para la página de listado de documentos
function initDocumentalPage() {
    console.log("🚀 Inicializando la página del Centro de Documentos.");

    // Inicializar Select2 para los filtros de la página principal
    $('.select2').select2({
        theme: "bootstrap4" // Asegúrate de que este tema sea consistente con tu CSS
    });

    // Lógica del modal de documentos
    initModalDocumento();
}

// Función para inicializar el modal de documentos (movida aquí)
function initModalDocumento() {
    console.log("📁 Inicializando lógica del modal de Documento (desde documental_princ.js)");

    const addDocumentoModal = $('#addDocumentoModal');
    const modalBody = $('#documento-modal-body');
    const saveDocumentoBtn = $('#saveDocumentoBtn');

    if (!addDocumentoModal.length) {
        console.warn("⚠️ Modal 'addDocumentoModal' no encontrado en el DOM para inicialización.");
        return;
    }

    addDocumentoModal.off('show.bs.modal').on('show.bs.modal', function () {
        console.log("➡️ Mostrando modal de Documento...");
        modalBody.html('<p>Cargando formulario...</p>');

        $.get('/documental/crear_documento_modal_ajax/') // Usar URL hardcodeada o pasarla desde la plantilla
            .done(function (html) {
                modalBody.html(html);
                modalBody.find('.select2').each(function() {
                    const $this = $(this);
                    if ($this.data('select2')) {
                        $this.select2('destroy');
                    }
                    $this.next('.select2-container').remove();
                    $this.removeAttr('data-select2-id');
                    $this.select2({
                        dropdownParent: modalBody
                    });
                });
            })
            .fail(function (jqXHR, textStatus, errorThrown) {
                console.error("Error al cargar el formulario de documento:", textStatus, errorThrown, jqXHR.responseText);
                modalBody.html('<p class="text-danger">Error al cargar el formulario. Consulte la consola para más detalles.</p>');
            });
    });

    saveDocumentoBtn.off('click').on('click', function () {
        const form = modalBody.find('form');
        if (!form.length) {
            console.error("No se encontró el formulario de documento en el modal.");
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
                    addDocumentoModal.modal('hide');
                    window.location.reload(); 
                } else {
                    modalBody.html(response.html);
                    modalBody.find('.select2').each(function() {
                        const $this = $(this);
                        if ($this.data('select2')) { $this.select2('destroy'); }
                        $this.next('.select2-container').remove();
                        $this.removeAttr('data-select2-id');
                        $this.select2({ dropdownParent: modalBody });
                    });
                }
            },
            error: function (xhr, status, error) {
                console.error("Error al guardar el documento:", error, xhr.responseText);
                modalBody.html('<p class="text-danger">Error al subir el documento. Intente nuevamente.</p>');
            }
        });
    });
}

// Exponer la función de inicialización globalmente para que base.js pueda llamarla
window.initDocumentalPage = initDocumentalPage;
