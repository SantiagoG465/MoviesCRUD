document.addEventListener("DOMContentLoaded", () => {
    const burgers = Array.from(document.querySelectorAll(".navbar-burger"));
    burgers.forEach((burger) => {
        burger.addEventListener("click", () => {
            const targetId = burger.dataset.target;
            const target = document.getElementById(targetId);
            burger.classList.toggle("is-active");
            if (target) {
                target.classList.toggle("is-active");
            }
        });
    });

    const fileInputs = Array.from(document.querySelectorAll(".file-input"));
    fileInputs.forEach((input) => {
        input.addEventListener("change", () => {
            const container = input.closest(".file");
            if (!container) return;
            const fileNameSpan = container.querySelector(".file-name");
            if (!fileNameSpan) return;
            fileNameSpan.textContent =
                input.files && input.files.length > 0
                    ? input.files[0].name
                    : "Ningún archivo seleccionado";
        });
    });
});
