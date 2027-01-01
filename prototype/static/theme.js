// Light or dark, for every page. Loaded in the head before any style, so the
// first paint is already right. The root element always carries the mode in use
// as data-theme, and the window fires "themechange" when it changes.
(() => {
  const root = document.documentElement;
  const device = matchMedia("(prefers-color-scheme: dark)");
  const valid = (v) => (v === "light" || v === "dark" ? v : "device");
  let choice = "device";
  try {
    choice = valid(localStorage.formaTheme);
  } catch {
    // Storage is blocked. The choice lasts until the page closes.
  }
  const mode = () =>
    choice === "device" ? (device.matches ? "dark" : "light") : choice;
  function paint() {
    root.dataset.theme = mode();
    document.querySelector('meta[name="theme-color"]').content =
      mode() === "dark" ? "#1a1c20" : "#ffffff";
  }
  function update() {
    if (root.dataset.theme !== mode()) paint();
    dispatchEvent(new Event("themechange"));
  }
  paint();
  device.addEventListener("change", update);
  addEventListener("storage", (e) => {
    // A null key means all storage was cleared.
    if (e.key !== "formaTheme" && e.key !== null) return;
    choice = valid(e.key && e.newValue);
    update();
  });
  window.theme = {
    get choice() {
      return choice;
    },
    get mode() {
      return mode();
    },
    set(next) {
      choice = valid(next);
      try {
        if (choice === "device") localStorage.removeItem("formaTheme");
        else localStorage.formaTheme = choice;
      } catch {
        // As above.
      }
      update();
    },
  };
})();
