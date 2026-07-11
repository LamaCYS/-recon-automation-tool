// Recon Automation Tool — front-end helper scripts

document.addEventListener("DOMContentLoaded", () => {
    // Toggle module result panels on the results page.
    document.querySelectorAll(".module-header").forEach((header) => {
        header.addEventListener("click", () => {
            const body = header.nextElementSibling;
            if (!body) return;
            body.classList.toggle("d-none");
            const icon = header.querySelector(".toggle-icon");
            if (icon) icon.classList.toggle("bi-chevron-down");
            if (icon) icon.classList.toggle("bi-chevron-up");
        });
    });

    // Disable submit button + show loading state while scan runs.
    const scanForm = document.getElementById("scanForm");
    if (scanForm) {
        scanForm.addEventListener("submit", () => {
            const btn = document.getElementById("scanSubmitBtn");
            if (btn) {
                btn.disabled = true;
                btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span> جارِ تنفيذ الفحص...';
            }
        });
    }
});
