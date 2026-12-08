(() => {
  const root = document.documentElement;
  const button = document.querySelector("[data-theme-toggle]");
  const saved = localStorage.getItem("faith-fellowship-theme");
  if (saved === "dark" || saved === "light") root.dataset.theme = saved;
  if (!button) return;
  const render = () => {
    const dark = root.dataset.theme === "dark";
    button.setAttribute("aria-pressed", String(dark));
    button.setAttribute("aria-label", `Switch to ${dark ? "light" : "dark"} theme`);
    button.querySelector(".theme-label").textContent = dark ? "Light" : "Dark";
    button.querySelector("[aria-hidden]").textContent = dark ? "☼" : "◐";
  };
  render();
  button.addEventListener("click", () => {
    root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
    localStorage.setItem("faith-fellowship-theme", root.dataset.theme);
    render();
  });
})();
