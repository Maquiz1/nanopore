// Zonal Lab 1(a)-(c): No hides every question below it, and shows only why (nanopore/sample_receipt.py)
document.addEventListener("DOMContentLoaded", function () {
    const box = document.querySelector("[data-receipt-box]");
    if (!box) return;
    const received = box.querySelector("[data-receipt='received']");
    const reason = box.querySelector("[data-receipt='reason']");
    function toggle() {
        const no = received && received.value === box.dataset.no;
        box.querySelectorAll("[data-receipt-when='no']").forEach(el => { el.hidden = !no; });
        box.querySelectorAll("[data-receipt-when='other']").forEach(el => {
            el.hidden = !(no && reason && reason.value && reason.value === String(box.dataset.other));
        });
        document.querySelectorAll("[data-receipt-results]").forEach(el => { el.hidden = no; });
    }
    if (received) received.addEventListener("change", toggle);
    if (reason) reason.addEventListener("change", toggle);
    toggle();
});
