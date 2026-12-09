(() => {
  const root = document.documentElement;
  const button = document.querySelector("[data-theme-toggle]");
  let saved = null;
  try { saved = localStorage.getItem("faith-fellowship-theme"); } catch (_) {}
  if (saved === "dark" || saved === "light") root.dataset.theme = saved;
  if (!button) return;
  const render = () => {
    const dark = root.dataset.theme === "dark";
    button.setAttribute("aria-pressed", String(dark));
    button.setAttribute("aria-label", `Switch to ${dark ? "light" : "dark"} theme`);
    const label = button.querySelector(".theme-label");
    if (label) label.textContent = dark ? "Light" : "Dark";
    const icon = button.querySelector("[aria-hidden]");
    if (icon) icon.textContent = dark ? "☼" : "◐";
  };
  render();
  button.addEventListener("click", () => {
    const next = root.dataset.theme === "dark" ? "light" : "dark";
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (!reduced) {
      root.classList.add("theme-transitioning");
      window.setTimeout(() => root.classList.remove("theme-transitioning"), 1250);
    }
    root.dataset.theme = next;
    try { localStorage.setItem("faith-fellowship-theme", next); } catch (_) {}
    render();
  });
})();
