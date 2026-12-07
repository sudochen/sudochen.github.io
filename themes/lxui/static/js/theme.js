(function () {
  const root = document.documentElement;
  const btn = document.getElementById("theme-toggle");
  if (!btn) return;

  function current() {
    return root.getAttribute("data-theme") === "dark" ? "dark" : "light";
  }

  function apply(theme) {
    if (theme === "dark") root.setAttribute("data-theme", "dark");
    else root.removeAttribute("data-theme");
    btn.setAttribute("aria-label", theme === "dark" ? "切换到浅色" : "切换到深色");
    btn.setAttribute("title", theme === "dark" ? "切换到浅色" : "切换到深色");
  }

  let theme = "light";
  try {
    theme = localStorage.getItem("theme") === "dark" ? "dark" : "light";
  } catch (e) {}
  apply(theme);

  btn.addEventListener("click", function () {
    theme = current() === "dark" ? "light" : "dark";
    try {
      localStorage.setItem("theme", theme);
    } catch (e) {}
    apply(theme);
  });
})();