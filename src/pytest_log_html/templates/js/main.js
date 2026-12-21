document.querySelectorAll(".metadata-toggle").forEach(button => {
    button.addEventListener("click", event => {
        event.preventDefault();
        event.stopPropagation();

        const collapsed = button.getAttribute("aria-expanded") === "true";
        const panelMetadata = button.nextElementSibling;

        button.setAttribute("aria-expanded", String(!collapsed));
        button.setAttribute("aria-label", collapsed ? "Show metadata" : "Hide metadata");
        panelMetadata.classList.toggle("metadata-collapsed", collapsed);
    });
});

document.querySelectorAll(".content-toggle").forEach(button => {
    button.addEventListener("click", event => {
        event.preventDefault();
        event.stopPropagation();

        const collapsed = button.getAttribute("aria-expanded") === "true";
        const section = button.closest(".section");
        const content = section.querySelector(":scope > .content");

        button.setAttribute("aria-expanded", String(!collapsed));
        button.setAttribute("aria-label", collapsed ? "Show content" : "Hide content");
        content.classList.toggle("content-collapsed", collapsed);
    });
});
