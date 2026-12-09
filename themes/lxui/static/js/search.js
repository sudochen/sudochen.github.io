(function () {
  const inputs = Array.prototype.slice.call(document.querySelectorAll(".js-site-search"));
  if (!inputs.length) return;

  const indexURL = inputs[0].getAttribute("data-index") || "/index.json";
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

  function getPanel(input) {
    const box = input.closest(".head-search-box");
    return box ? box.querySelector(".search-results") : null;
  }

  function hideAllPanels(except) {
    document.querySelectorAll(".search-results").forEach(function (panel) {
      if (panel !== except) {
        panel.innerHTML = "";
        panel.hidden = true;
      }
    });
  }

  function render(panel, results, q) {
    if (!panel) return;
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

  function runSearch(input, raw) {
    const panel = getPanel(input);
    const q = normalize(raw.trim());
    if (!q) {
      render(panel, [], "");
      return;
    }
    loadIndex().then(function (list) {
      const results = list.filter(function (item) {
        return matchItem(item, q);
      });
      hideAllPanels(panel);
      render(panel, results, q);
    });
  }

  function bindInput(input) {
    let timer = null;
    function scheduleSearch() {
      clearTimeout(timer);
      timer = setTimeout(function () {
        runSearch(input, input.value);
      }, 120);
    }

    input.addEventListener("input", scheduleSearch);
    input.addEventListener("compositionend", scheduleSearch);
    input.addEventListener("focus", function () {
      loadIndex();
      if (input.value.trim()) runSearch(input, input.value);
    });
    input.addEventListener("keydown", function (e) {
      if (e.key === "Escape") {
        const panel = getPanel(input);
        if (panel) panel.hidden = true;
        input.blur();
      }
    });
  }

  inputs.forEach(bindInput);

  document.addEventListener("click", function (e) {
    const inSearch = e.target.closest && e.target.closest(".head-search-box");
    if (!inSearch) hideAllPanels(null);
  });

  document.addEventListener("keydown", function (e) {
    if (e.key !== "/" || e.ctrlKey || e.metaKey || e.altKey) return;
    const tag = (e.target && e.target.tagName) || "";
    if (/^(INPUT|TEXTAREA|SELECT)$/.test(tag) || (e.target && e.target.isContentEditable)) {
      return;
    }
    e.preventDefault();
    const visible = inputs.find(function (el) {
      return el.offsetParent !== null;
    }) || inputs[0];
    if (!visible) return;
    visible.focus();
    visible.select();
  });
})();
