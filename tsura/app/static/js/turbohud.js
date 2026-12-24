// TurboHUD pages: a clicked picture opens larger over the page. Esc or a click closes it.
document.addEventListener("DOMContentLoaded", () => {
    const dialog = document.createElement("dialog");
    if (!dialog.showModal) return; // the link opens the picture itself
    dialog.className = "turbohud-large";
    const image = document.createElement("img");
    const close = document.createElement("button");
    close.type = "button";
    close.className = "btn-close btn-close-white";
    close.setAttribute("aria-label", "Close");
    dialog.append(close, image);
    dialog.addEventListener("click", () => dialog.close());
    document.body.append(dialog);
    document.querySelectorAll(".turbohud-zoom").forEach((link) => {
        link.addEventListener("click", (event) => {
            if (event.ctrlKey || event.metaKey || event.shiftKey) return;
            event.preventDefault();
            image.src = link.href;
            image.alt = link.querySelector("img").alt;
            dialog.showModal();
        });
    });
});
