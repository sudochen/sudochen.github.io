(function () {
  const input = document.getElementById("site-search-input");
  const panel = document.getElementById("site-search-results");
  if (!input || !panel) return;

  const indexURL = input.getAttribute("data-index") || "/index.json";
  let items = null;
  let loading = null;

  function loadIndex() {
    if (items) return Promise.resolve(items);
    if (loading) return loading;
    loading = fetch(indexURL)
      .then(function (res) {
        if (!res.ok) throw new Error("index fetch failed");
        return res.json();
      })
      .then(function (data) {
        items = Array.isArray(data) ? data : [];
        return items;
      })
      .catch(function () {
        items = [];
        return items;
      });
    return loading;
  }

  function normalize(text) {
    return String(text || "").toLowerCase();
  }

  function matchItem(item, q) {
    const hay = normalize(item.title + " " + (item.summary || "") + " " + (item.content || ""));
    return hay.indexOf(q) !== -1;
  }

  function escapeHtml(text) {
    return String(text || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function render(results, q) {
    if (!q) {
      panel.innerHTML = "";
      panel.hidden = true;
      return;
    }
    if (!results.length) {
      panel.innerHTML = '<div class="search-empty">无匹配结果</div>';
      panel.hidden = false;
      return;
    }
    panel.innerHTML = results
      .slice(0, 12)
      .map(function (item) {
        const title = escapeHtml(item.title || "");
        const date = escapeHtml(item.date || "");
        const href = escapeHtml(item.permalink || "#");
        return (
          '<a class="search-item" href="' +
          href +
          '"><span class="search-item-title">' +
          title +
          '</span><span class="search-item-date">' +
          date +
          "</span></a>"
        );
      })
      .join("");
    panel.hidden = false;
  }

  function runSearch(raw) {
    const q = normalize(raw.trim());
    if (!q) {
      render([], "");
      return;
    }
    loadIndex().then(function (list) {
      const results = list.filter(function (item) {
        return matchItem(item, q);
      });
      render(results, q);
    });
  }

  let timer = null;
  function scheduleSearch() {
    clearTimeout(timer);
    timer = setTimeout(function () {
      runSearch(input.value);
    }, 120);
  }

  input.addEventListener("input", scheduleSearch);
  input.addEventListener("compositionend", scheduleSearch);

  input.addEventListener("focus", function () {
    loadIndex();
    if (input.value.trim()) runSearch(input.value);
  });

  document.addEventListener("click", function (e) {
    if (!panel.contains(e.target) && e.target !== input) {
      panel.hidden = true;
    }
  });

  input.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      panel.hidden = true;
      input.blur();
    }
  });

  document.addEventListener("keydown", function (e) {
    if (e.key !== "/" || e.ctrlKey || e.metaKey || e.altKey) return;
    const tag = (e.target && e.target.tagName) || "";
    if (/^(INPUT|TEXTAREA|SELECT)$/.test(tag) || (e.target && e.target.isContentEditable)) {
      return;
    }
    e.preventDefault();
    document.body.classList.add("nav-open");
    input.focus();
    input.select();
  });
})();
