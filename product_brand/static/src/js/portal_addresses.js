function initDeleteModal() {
    var modalEl = document.getElementById('deleteAddressModal');
    if (!modalEl) return;

    var pendingForm = null;

    function showModal() {
        var backdrop = document.createElement('div');
        backdrop.className = 'modal-backdrop fade show';
        backdrop.id = 'deleteModalBackdrop';
        document.body.appendChild(backdrop);
        document.body.classList.add('modal-open');
        modalEl.style.display = 'block';
        modalEl.classList.add('show');
        modalEl.setAttribute('aria-modal', 'true');
        modalEl.removeAttribute('aria-hidden');
    }

    function hideModal() {
        var backdrop = document.getElementById('deleteModalBackdrop');
        if (backdrop) backdrop.remove();
        document.body.classList.remove('modal-open');
        modalEl.style.display = '';
        modalEl.classList.remove('show');
        modalEl.removeAttribute('aria-modal');
        modalEl.setAttribute('aria-hidden', 'true');
        pendingForm = null;
    }

    document.querySelectorAll('.o-delete-address-btn').forEach(function (btn) {
        btn.addEventListener('click', function () {
            pendingForm = btn.closest('form');
            var msg = btn.dataset.msg || 'Are you sure you want to remove this address?';
            modalEl.querySelector('#deleteAddressMsg').textContent = msg;
            showModal();
        });
    });

    modalEl.querySelector('#deleteAddressConfirm').addEventListener('click', function () {
        if (pendingForm) {
            var form = pendingForm;
            hideModal();
            form.submit();
        }
    });

    modalEl.querySelectorAll('[data-bs-dismiss="modal"]').forEach(function (btn) {
        btn.addEventListener('click', hideModal);
    });

    modalEl.addEventListener('click', function (e) {
        if (e.target === modalEl) hideModal();
    });
}

if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initDeleteModal);
} else {
    initDeleteModal();
}
