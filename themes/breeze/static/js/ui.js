(function () {
  const btn = document.getElementById("nav-toggle");
  const sidebar = document.querySelector(".sidebar");
  if (!btn || !sidebar) return;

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
})();
