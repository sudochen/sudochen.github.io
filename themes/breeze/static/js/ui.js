(function () {
  const btn = document.getElementById("nav-toggle");
  const sidebar = document.querySelector(".sidebar");
  if (btn && sidebar) {
    btn.addEventListener("click", function () {
      document.body.classList.toggle("nav-open");
      btn.setAttribute(
        "aria-label",
        document.body.classList.contains("nav-open") ? "关闭菜单" : "打开菜单"
      );
    });

    sidebar.addEventListener("click", function (e) {
      if (e.target === sidebar) document.body.classList.remove("nav-open");
    });
  }

  const root = document.documentElement;
  const themeBtn = document.getElementById("theme-toggle");

  function currentTheme() {
    return root.getAttribute("data-theme") === "dark" ? "dark" : "light";
  }

  function applyTheme(theme) {
    if (theme === "dark") {
      root.setAttribute("data-theme", "dark");
    } else {
      root.removeAttribute("data-theme");
    }
    try {
      localStorage.setItem("theme", theme);
    } catch (e) {}
    if (themeBtn) {
      themeBtn.setAttribute(
        "aria-label",
        theme === "dark" ? "切换到白天模式" : "切换到黑夜模式"
      );
    }
  }

  if (themeBtn) {
    applyTheme(currentTheme());
    themeBtn.addEventListener("click", function () {
      applyTheme(currentTheme() === "dark" ? "light" : "dark");
    });
  }
})();
