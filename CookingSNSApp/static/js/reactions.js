const buttons = document.querySelectorAll(".reaction-btn");

buttons.forEach((btn) => {
    btn.addEventListener("click", () => {
        const group = btn.closest(".reactions, .reaction-list");
        const wasActive = btn.classList.contains("is-active");
        group.querySelectorAll(".reaction-btn").forEach((b) => b.classList.remove("is-active"));
        if (!wasActive) {
            btn.classList.add("is-active");
        }
    });
});