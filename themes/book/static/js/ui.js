(function () {
  try {
    localStorage.setItem("theme", "light");
  } catch (e) {}
  document.documentElement.removeAttribute("data-theme");
})();
