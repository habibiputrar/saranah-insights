/* Close the narrow-screen drawer without changing Streamlit's session or filters. */
(() => {
  if (window.__saranahSidebarBehavior) return;
  window.__saranahSidebarBehavior = true;

  const narrow = window.matchMedia("(max-width: 1150px)");
  function closeSidebar(restoreFocus = false) {
    if (!narrow.matches) return;
    const sidebar = document.querySelector('[data-testid="stSidebar"]');
    if (sidebar?.dataset.collapsed !== "false") return;
    const close = sidebar.querySelector('[data-testid="stSidebarHeader"] button');
    if (!close || close.getClientRects().length === 0) return;
    close.click();
    if (restoreFocus) {
      requestAnimationFrame(() => {
        document.querySelector('[data-testid="stExpandSidebarButton"]')?.focus();
      });
    }
  }

  document.addEventListener("click", (event) => {
    if (event.target instanceof Element && event.target.closest(".st-key-sidebar_menu button")) {
      closeSidebar();
    }
  }, true);
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") closeSidebar(true);
  });
  narrow.addEventListener("change", () => closeSidebar());
  requestAnimationFrame(() => closeSidebar());
})();
