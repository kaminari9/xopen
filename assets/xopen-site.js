(function () {
  const ANALYTICS_ENDPOINT = "/api/site-event";
  const THEME_KEY = "xopen-theme";
  const VIEW_KEY = "xopen-view";
  const SAVED_KEY = "xopen-saved";
  const normalize = (value) => String(value || "").trim().toLowerCase();
  const prefersReducedMotion = () => window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function currentLocale() {
    const lang = normalize(document.documentElement.lang);
    if (lang.startsWith("zh")) return "zh";
    if (lang.startsWith("ja")) return "ja";
    return "en";
  }

  function analyticsAllowed() {
    if (location.pathname === "/admin-feedback.html") return false;
    if (location.hostname === "127.0.0.1" || location.hostname === "localhost") return false;
    return navigator.doNotTrack !== "1" && window.doNotTrack !== "1";
  }

  function sendSiteEvent(type, details) {
    if (!analyticsAllowed()) return;

    const payload = JSON.stringify(Object.assign({
      type,
      path: location.pathname,
      referrer: document.referrer || "",
      language: navigator.language || "",
      viewport: `${window.innerWidth}x${window.innerHeight}`
    }, details || {}));

    try {
      if (navigator.sendBeacon) {
        const blob = new Blob([payload], { type: "application/json" });
        navigator.sendBeacon(ANALYTICS_ENDPOINT, blob);
        return;
      }
    } catch {
      // Fall back to fetch below.
    }

    fetch(ANALYTICS_ENDPOINT, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: payload,
      keepalive: true
    }).catch(() => {});
  }

  /* ============================ Theme Switcher ============================ */
  function applyTheme(theme) {
    const resolved = theme === "dark" ? "dark" : "light";
    document.documentElement.dataset.theme = resolved;
    const meta = document.querySelector('meta[name="theme-color"]:not([media])') || document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", resolved === "dark" ? "#0b0e14" : "#f6f7f9");
    document.querySelectorAll("[data-theme-toggle]").forEach((btn) => {
      btn.setAttribute("aria-pressed", String(resolved === "dark"));
    });
    window.dispatchEvent(new CustomEvent("xopen:themechange", { detail: { theme: resolved } }));
  }

  function initTheme() {
    const saved = (() => {
      try { return localStorage.getItem(THEME_KEY); } catch { return null; }
    })();
    const initial = saved || document.documentElement.dataset.theme || "light";
    applyTheme(initial);

    document.addEventListener("click", (event) => {
      const btn = event.target.closest("[data-theme-toggle]");
      if (!btn) return;
      const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      try { localStorage.setItem(THEME_KEY, next); } catch {}
      applyTheme(next);
    });
  }

  /* ============================ Saved Shortlist Storage ============================ */
  function loadSaved() {
    try {
      const raw = JSON.parse(localStorage.getItem(SAVED_KEY) || "[]");
      return new Set(Array.isArray(raw) ? raw.map(String) : []);
    } catch {
      return new Set();
    }
  }

  function persistSaved(set) {
    try { localStorage.setItem(SAVED_KEY, JSON.stringify(Array.from(set))); } catch {}
  }

  /* ============================ Orbital Constellation ============================ */
  function initConstellation() {
    const canvas = document.querySelector("[data-constellation]");
    const ledger = document.querySelector("[data-ledger]");
    if (!canvas || !ledger) return;

    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const hud = document.querySelector("[data-orbital-hud]");
    const hudTitle = hud ? hud.querySelector("[data-hud-title]") : null;
    const hudMeta = hud ? hud.querySelector("[data-hud-meta]") : null;

    const rows = Array.from(ledger.querySelectorAll("[data-row]"));
    const items = rows.map((row, idx) => {
      const nameEl = row.querySelector(".name a");
      const catEl = row.querySelector(".meta .cat");
      const starsEl = row.querySelector(".meta .stars");
      const licEl = row.querySelector(".meta .lic");
      return {
        id: row.id,
        name: nameEl ? nameEl.textContent.trim() : row.id,
        category: row.dataset.category || "ai",
        catLabel: catEl ? catEl.textContent.trim() : row.dataset.category || "",
        stars: Number(row.dataset.stars || 0),
        starsLabel: starsEl ? starsEl.textContent.trim() : "—",
        licLabel: licEl ? licEl.textContent.trim() : "—",
        idx
      };
    });

    const catRing = { ai: 0, devtools: 1, infra: 2, security: 1, observability: 2, knowledge: 0 };
    const ringCounts = [0, 0, 0];
    const ringTotals = [0, 0, 0];
    items.forEach((item) => { ringTotals[catRing[item.category] ?? 1] += 1; });

    const nodes = items.map((item) => {
      const ring = catRing[item.category] ?? 1;
      const pos = ringCounts[ring]++;
      const total = Math.max(1, ringTotals[ring]);
      const angle = (pos / total) * Math.PI * 2 + ring * 0.55;
      const starScore = item.stars > 0 ? Math.min(1, Math.log10(item.stars + 10) / 5.7) : 0.15;
      return Object.assign({}, item, {
        ring,
        baseAngle: angle,
        radiusPx: 3.2 + starScore * 4.4,
        speed: (ring === 0 ? 0.00014 : ring === 1 ? -0.0001 : 0.00007),
        x: 0,
        y: 0
      });
    });

    let activeFilter = "all";
    let hovered = null;
    let width = 0;
    let height = 0;
    let dpr = 1;
    let startTime = performance.now();

    function palette() {
      const cs = getComputedStyle(document.documentElement);
      const val = (name, fallback) => cs.getPropertyValue(name).trim() || fallback;
      return {
        isDark: document.documentElement.dataset.theme === "dark",
        accent: val("--accent", "#0b6e56"),
        ink: val("--ink", "#0f141c"),
        muted: val("--muted", "#5a6578"),
        cats: {
          ai: val("--cat-ai", "#0b6e56"),
          devtools: val("--cat-devtools", "#0369a1"),
          infra: val("--cat-infra", "#6d28d9"),
          security: val("--cat-security", "#be123c"),
          observability: val("--cat-observability", "#b45309"),
          knowledge: val("--cat-knowledge", "#0f766e")
        }
      };
    }

    function resize() {
      const rect = canvas.parentElement.getBoundingClientRect();
      width = Math.max(260, rect.width);
      height = Math.max(260, rect.height);
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.round(width * dpr);
      canvas.height = Math.round(height * dpr);
      canvas.style.width = `${width}px`;
      canvas.style.height = `${height}px`;
    }

    function draw(now) {
      const elapsed = prefersReducedMotion() ? 0 : (now - startTime);
      const pal = palette();
      ctx.save();
      ctx.scale(dpr, dpr);
      ctx.clearRect(0, 0, width, height);

      const cx = width * 0.5;
      const cy = height * 0.5;
      const maxR = Math.min(width, height) * 0.43;
      const rings = [maxR * 0.44, maxR * 0.72, maxR];

      ctx.strokeStyle = pal.isDark ? "rgba(241,245,249,0.05)" : "rgba(15,20,28,0.055)";
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(cx - maxR * 1.08, cy);
      ctx.lineTo(cx + maxR * 1.08, cy);
      ctx.moveTo(cx, cy - maxR * 1.08);
      ctx.lineTo(cx, cy + maxR * 1.08);
      ctx.stroke();

      rings.forEach((r, idx) => {
        ctx.beginPath();
        ctx.arc(cx, cy, r, 0, Math.PI * 2);
        ctx.strokeStyle = pal.isDark
          ? `rgba(241,245,249,${0.12 - idx * 0.02})`
          : `rgba(15,20,28,${0.11 - idx * 0.02})`;
        ctx.setLineDash(idx === 1 ? [3, 5] : []);
        ctx.stroke();
      });
      ctx.setLineDash([]);

      nodes.forEach((node) => {
        const a = node.baseAngle + elapsed * node.speed;
        const r = rings[node.ring];
        node.x = cx + Math.cos(a) * r;
        node.y = cy + Math.sin(a) * r;
      });

      if (hovered) {
        const col = pal.cats[hovered.category] || pal.accent;
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.lineTo(hovered.x, hovered.y);
        ctx.strokeStyle = col;
        ctx.globalAlpha = 0.5;
        ctx.lineWidth = 1.4;
        ctx.stroke();
        ctx.globalAlpha = 1;
      }

      nodes.forEach((node) => {
        const match = activeFilter === "all" || activeFilter === "saved" || node.category === activeFilter;
        const isHover = hovered && hovered.id === node.id;
        const col = pal.cats[node.category] || pal.accent;
        ctx.globalAlpha = isHover ? 1 : match ? 0.92 : 0.16;

        if (isHover || (match && node.stars > 60000)) {
          ctx.beginPath();
          ctx.arc(node.x, node.y, node.radiusPx + (isHover ? 6 : 3.5), 0, Math.PI * 2);
          ctx.fillStyle = col;
          ctx.globalAlpha = isHover ? 0.24 : 0.12;
          ctx.fill();
          ctx.globalAlpha = isHover ? 1 : 0.94;
        }

        ctx.beginPath();
        ctx.arc(node.x, node.y, isHover ? node.radiusPx + 2 : node.radiusPx, 0, Math.PI * 2);
        ctx.fillStyle = col;
        ctx.fill();

        if (isHover) {
          ctx.lineWidth = 2;
          ctx.strokeStyle = pal.ink;
          ctx.stroke();
        }
      });

      ctx.globalAlpha = 1;
      ctx.beginPath();
      ctx.arc(cx, cy, 17, 0, Math.PI * 2);
      ctx.fillStyle = pal.isDark ? "#121722" : "#ffffff";
      ctx.fill();
      ctx.lineWidth = 1.5;
      ctx.strokeStyle = pal.accent;
      ctx.stroke();

      ctx.strokeStyle = pal.ink;
      ctx.lineWidth = 1.8;
      ctx.beginPath();
      ctx.moveTo(cx - 5, cy - 5);
      ctx.lineTo(cx + 5, cy + 5);
      ctx.moveTo(cx + 5, cy - 5);
      ctx.lineTo(cx - 5, cy + 5);
      ctx.stroke();

      ctx.restore();
      if (!prefersReducedMotion()) {
        requestAnimationFrame(draw);
      }
    }

    function pickNode(clientX, clientY) {
      const rect = canvas.getBoundingClientRect();
      const x = clientX - rect.left;
      const y = clientY - rect.top;
      let best = null;
      let bestDist = 20;
      nodes.forEach((node) => {
        if (activeFilter !== "all" && activeFilter !== "saved" && node.category !== activeFilter) return;
        const d = Math.hypot(node.x - x, node.y - y);
        if (d < bestDist) {
          bestDist = d;
          best = node;
        }
      });
      return best;
    }

    function updateHud(node) {
      if (!hud || !hudTitle || !hudMeta) return;
      if (!node) {
        hud.classList.remove("is-visible");
        canvas.style.cursor = "crosshair";
        return;
      }
      canvas.style.cursor = "pointer";
      hudTitle.innerHTML = `<span class="cat-dot" data-cat="${node.category}"></span><span>${escapeHtml(node.name)}</span>`;
      const parts = [node.catLabel];
      if (node.starsLabel && node.starsLabel !== "—") parts.push(`★ ${node.starsLabel}`);
      if (node.licLabel && node.licLabel !== "—") parts.push(node.licLabel);
      hudMeta.textContent = parts.join(" · ");
      hud.classList.add("is-visible");
    }

    canvas.addEventListener("mousemove", (event) => {
      hovered = pickNode(event.clientX, event.clientY);
      updateHud(hovered);
      if (prefersReducedMotion()) draw(performance.now());
    });
    canvas.addEventListener("mouseleave", () => {
      hovered = null;
      updateHud(null);
      if (prefersReducedMotion()) draw(performance.now());
    });
    canvas.addEventListener("click", (event) => {
      const node = pickNode(event.clientX, event.clientY);
      if (!node) return;
      location.hash = `#${encodeURIComponent(node.id)}`;
    });

    window.addEventListener("xopen:filterchange", (event) => {
      activeFilter = (event.detail && event.detail.filter) || "all";
      if (prefersReducedMotion()) draw(performance.now());
    });
    window.addEventListener("xopen:themechange", () => {
      if (prefersReducedMotion()) draw(performance.now());
    });
    window.addEventListener("resize", () => {
      resize();
      if (prefersReducedMotion()) draw(performance.now());
    });

    resize();
    if (prefersReducedMotion()) {
      draw(performance.now());
    } else {
      requestAnimationFrame(draw);
    }
  }

  function escapeHtml(value) {
    return String(value || "").replace(/[&<>"']/g, (ch) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", "\"": "&quot;", "'": "&#39;"
    }[ch]));
  }

  /* ============================ Command Palette (⌘K) ============================ */
  function initCommandPalette() {
    const loc = currentLocale();
    const base = loc === "en" ? "/" : `/${loc}/`;
    const copy = {
      en: {
        ph: "Search Open Family, paid alternatives, or jump…",
        gFam: "Open Family",
        gAlt: "Open Alternatives",
        gAct: "Quick Actions",
        empty: "No matching projects or actions.",
        foot: "↑↓ navigate · ↵ open · esc close",
        actions: [
          { title: "Toggle Light / Dark Theme", sub: "Switch between gallery light and obsidian dark", meta: "Theme", run: () => document.querySelector("[data-theme-toggle]")?.click() },
          { title: "Browse Alternatives Matrix", sub: "Replace paid tools with open software", meta: "Page", url: `${base}alternatives.html` },
          { title: "Radar & Changelog", sub: "Auto-discovered signals every 3 days", meta: "Page", url: `${base}radar.html` },
          { title: "Guestbook", sub: "Leave a public note on the wall", meta: "Page", url: `${base}guestbook.html` },
          { title: "Suggest a Project", sub: "Recommend an entry or correction", meta: "Page", url: `${base}feedback.html` },
          { title: "About & Editorial Policy", sub: "How xopen curates and verifies links", meta: "Page", url: `${base}about.html` }
        ]
      },
      zh: {
        ph: "搜索 Open Family 项目、闭源替代，或快速跳转…",
        gFam: "Open Family 目录",
        gAlt: "开放替代品",
        gAct: "快捷操作",
        empty: "没有找到匹配的项目或页面。",
        foot: "↑↓ 选择 · ↵ 打开 · esc 关闭",
        actions: [
          { title: "切换浅色 / 深色主题", sub: "在纸墨白昼与暗夜模式间切换", meta: "主题", run: () => document.querySelector("[data-theme-toggle]")?.click() },
          { title: "开放替代品矩阵", sub: "从你正在付费的闭源工具出发", meta: "页面", url: `${base}alternatives.html` },
          { title: "雷达与公开日志", sub: "每 3 天自动巡检与新信号发现", meta: "页面", url: `${base}radar.html` },
          { title: "访客留言板", sub: "在公开墙留一句话或推荐项目", meta: "页面", url: `${base}guestbook.html` },
          { title: "提交项目 / 纠错", sub: "向 xopen 推荐或反馈", meta: "页面", url: `${base}feedback.html` },
          { title: "关于与收录标准", sub: "了解策展原则与利益披露", meta: "页面", url: `${base}about.html` }
        ]
      },
      ja: {
        ph: "Open Family・代替候補・ページを検索…",
        gFam: "Open Family",
        gAlt: "オープンな代替",
        gAct: "クイックアクション",
        empty: "一致する項目がありません。",
        foot: "↑↓ 移動 · ↵ 開く · esc 閉じる",
        actions: [
          { title: "ライト / ダークテーマ切替", sub: "外観テーマを切り替える", meta: "テーマ", run: () => document.querySelector("[data-theme-toggle]")?.click() },
          { title: "代替候補マトリクス", sub: "有償ツールのオープンな代替を探す", meta: "ページ", url: `${base}alternatives.html` },
          { title: "レーダーとログ", sub: "3日ごとの自動巡回シグナル", meta: "ページ", url: `${base}radar.html` },
          { title: "ゲストブック", sub: "公開ウォールにひとこと残す", meta: "ページ", url: `${base}guestbook.html` },
          { title: "プロジェクトを提案", sub: "掲載リクエストや訂正を送る", meta: "ページ", url: `${base}feedback.html` },
          { title: "このサイトと収録基準", sub: "キュレーション方針と開示", meta: "ページ", url: `${base}about.html` }
        ]
      }
    }[loc];

    const backdrop = document.createElement("div");
    backdrop.className = "cmdk-backdrop";
    backdrop.setAttribute("role", "dialog");
    backdrop.setAttribute("aria-modal", "true");
    backdrop.setAttribute("aria-label", "Command palette");
    backdrop.innerHTML = `
      <div class="cmdk-modal">
        <div class="cmdk-head">
          <svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="11" cy="11" r="7" stroke="currentColor" stroke-width="2"/><path d="M20 20l-3.5-3.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
          <input id="xopen-cmdk-input" name="cmdk" type="search" data-cmdk-input placeholder="${escapeHtml(copy.ph)}" aria-label="${escapeHtml(copy.ph)}" autocomplete="off" spellcheck="false">
          <span class="cmdk-esc">ESC</span>
        </div>
        <div class="cmdk-results" data-cmdk-results></div>
        <div class="cmdk-foot"><span>${escapeHtml(copy.foot)}</span><span>xopen.io</span></div>
      </div>
    `;
    document.body.appendChild(backdrop);

    const input = backdrop.querySelector("[data-cmdk-input]");
    const results = backdrop.querySelector("[data-cmdk-results]");
    let dataLoaded = false;
    let familyData = [];
    let altsData = [];
    let flatItems = [];
    let activeIdx = 0;

    function formatStars(n) {
      if (!n) return "";
      return n >= 1000 ? `★ ${(n / 1000).toFixed(1).replace(".0", "")}k` : `★ ${n}`;
    }

    async function ensureData() {
      if (dataLoaded) return;
      dataLoaded = true;
      try {
        const [famRes, altRes] = await Promise.all([
          fetch("/data/open-family.json"),
          fetch("/data/alternatives.json")
        ]);
        if (famRes.ok) {
          const fam = await famRes.json();
          familyData = (fam.entries || []).filter((e) => !e.hidden).map((e) => {
            const locText = (e.i18n && (e.i18n[loc] || e.i18n.en)) || {};
            return {
              id: e.id,
              name: e.name,
              category: e.category,
              desc: locText.desc || "",
              stars: Number(e.stars || 0),
              tags: (locText.chips || []).join(" "),
              url: `${base}p/${e.id}.html`
            };
          });
        }
        if (altRes.ok) {
          const alts = await altRes.json();
          altsData = (alts.items || []).map((item) => ({
            id: item.id,
            name: item.proprietary,
            desc: (item.alternatives || []).map((a) => a.name).join(" · "),
            count: (item.alternatives || []).length,
            url: loc === "en" ? `/alternatives/${item.id}.html` : `${base}alternatives.html#${item.id}`
          }));
        }
      } catch {
        familyData = Array.from(document.querySelectorAll("[data-ledger] [data-row]")).map((row) => ({
          id: row.id,
          name: (row.querySelector(".name a")?.textContent || row.id).trim(),
          category: row.dataset.category || "ai",
          desc: (row.querySelector(".desc")?.textContent || "").trim(),
          stars: Number(row.dataset.stars || 0),
          tags: "",
          url: `${base}p/${row.id}.html`
        }));
      }
      renderList();
    }

    function renderList() {
      const q = normalize(input.value);
      const words = q.split(/\s+/).filter(Boolean);
      const match = (str) => words.every((w) => normalize(str).includes(w));

      const famMatches = familyData
        .filter((e) => !words.length || match(`${e.name} ${e.desc} ${e.category} ${e.tags}`))
        .sort((a, b) => b.stars - a.stars)
        .slice(0, words.length ? 8 : 6);

      const altMatches = altsData
        .filter((a) => !words.length || match(`${a.name} ${a.desc}`))
        .slice(0, words.length ? 6 : 4);

      const actMatches = copy.actions.filter((a) => !words.length || match(`${a.title} ${a.sub}`));

      results.textContent = "";
      flatItems = [];

      function addGroup(title, list, renderRow) {
        if (!list.length) return;
        const head = document.createElement("div");
        head.className = "cmdk-group-title";
        head.textContent = title;
        results.appendChild(head);
        list.forEach((entry) => {
          const el = renderRow(entry);
          const idx = flatItems.length;
          el.dataset.cmdkIdx = String(idx);
          el.addEventListener("mouseenter", () => setActive(idx));
          results.appendChild(el);
          flatItems.push({ el, entry });
        });
      }

      addGroup(copy.gFam, famMatches, (e) => {
        const a = document.createElement("a");
        a.className = "cmdk-item";
        a.href = e.url;
        a.innerHTML = `<span class="cmdk-item-main"><span class="cat-dot" data-cat="${escapeHtml(e.category)}"></span><span class="cmdk-item-title">${escapeHtml(e.name)}</span><span class="cmdk-item-sub">${escapeHtml(e.desc)}</span></span><span class="cmdk-item-meta">${escapeHtml(formatStars(e.stars) || e.category)}</span>`;
        return a;
      });

      addGroup(copy.gAlt, altMatches, (aItem) => {
        const a = document.createElement("a");
        a.className = "cmdk-item";
        a.href = aItem.url;
        a.innerHTML = `<span class="cmdk-item-main"><span class="cmdk-item-title">${escapeHtml(aItem.name)} →</span><span class="cmdk-item-sub">${escapeHtml(aItem.desc)}</span></span><span class="cmdk-item-meta">${aItem.count} open</span>`;
        return a;
      });

      addGroup(copy.gAct, actMatches, (act) => {
        const btn = document.createElement(act.url ? "a" : "button");
        btn.className = "cmdk-item";
        if (act.url) btn.href = act.url;
        else {
          btn.type = "button";
          btn.addEventListener("click", () => { close(); act.run(); });
        }
        btn.innerHTML = `<span class="cmdk-item-main"><span class="cmdk-item-title">${escapeHtml(act.title)}</span><span class="cmdk-item-sub">${escapeHtml(act.sub)}</span></span><span class="cmdk-item-meta">${escapeHtml(act.meta)}</span>`;
        return btn;
      });

      if (!flatItems.length) {
        const empty = document.createElement("div");
        empty.className = "cmdk-empty";
        empty.textContent = copy.empty;
        results.appendChild(empty);
      } else {
        setActive(0);
      }
    }

    function setActive(index) {
      if (!flatItems.length) return;
      activeIdx = (index + flatItems.length) % flatItems.length;
      flatItems.forEach((item, i) => {
        item.el.classList.toggle("is-active", i === activeIdx);
      });
      flatItems[activeIdx].el.scrollIntoView({ block: "nearest" });
    }

    function open() {
      backdrop.classList.add("is-open");
      ensureData();
      renderList();
      requestAnimationFrame(() => input.focus());
    }

    function close() {
      backdrop.classList.remove("is-open");
    }

    document.addEventListener("click", (event) => {
      if (event.target.closest("[data-cmd-open]")) {
        event.preventDefault();
        open();
      } else if (event.target === backdrop) {
        close();
      }
    });

    document.addEventListener("keydown", (event) => {
      if ((event.metaKey || event.ctrlKey) && normalize(event.key) === "k") {
        event.preventDefault();
        backdrop.classList.contains("is-open") ? close() : open();
        return;
      }
      if (!backdrop.classList.contains("is-open")) return;
      if (event.key === "Escape") {
        event.preventDefault();
        close();
      } else if (event.key === "ArrowDown") {
        event.preventDefault();
        setActive(activeIdx + 1);
      } else if (event.key === "ArrowUp") {
        event.preventDefault();
        setActive(activeIdx - 1);
      } else if (event.key === "Enter" && flatItems[activeIdx]) {
        event.preventDefault();
        flatItems[activeIdx].el.click();
      }
    });

    input.addEventListener("input", renderList);
  }

  /* ============================ Directory, Shortlist & Dual View ============================ */
  function initDirectory() {
    const ledger = document.querySelector("[data-ledger]");
    if (!ledger) return;

    const rows = Array.from(ledger.querySelectorAll("[data-row]"));
    const haystacks = new Map(rows.map((row) => [row, normalize(row.textContent)]));
    const search = document.querySelector("[data-directory-search]");
    const resetBtn = document.querySelector("[data-filter-reset]");
    const buttons = Array.from(document.querySelectorAll("[data-filter]"));
    const savedCountEl = document.querySelector("[data-saved-count]");
    const sortButtons = Array.from(document.querySelectorAll("[data-sort]:not([data-ledger])"));
    const viewButtons = Array.from(document.querySelectorAll("[data-view-btn]"));
    const empty = document.querySelector("[data-empty]");
    const shown = document.querySelector("[data-shown]");
    const savedSet = loadSaved();
    let filter = "all";
    let sort = "az";

    const order = {
      az: (a, b) => a.dataset.key.localeCompare(b.dataset.key),
      new: (a, b) => b.dataset.added.localeCompare(a.dataset.added) || a.dataset.key.localeCompare(b.dataset.key),
      stars: (a, b) => b.dataset.stars - a.dataset.stars || a.dataset.key.localeCompare(b.dataset.key)
    };

    function syncSavedUi() {
      if (savedCountEl) savedCountEl.textContent = String(savedSet.size);
      rows.forEach((row) => {
        const btn = row.querySelector("[data-save]");
        if (btn) btn.setAttribute("aria-pressed", String(savedSet.has(row.id)));
      });
    }

    function setView(view) {
      const resolved = view === "list" ? "list" : "grid";
      ledger.dataset.view = resolved;
      viewButtons.forEach((btn) => btn.setAttribute("aria-pressed", String(btn.dataset.viewBtn === resolved)));
      try { localStorage.setItem(VIEW_KEY, resolved); } catch {}
    }

    const savedView = (() => {
      try { return localStorage.getItem(VIEW_KEY); } catch { return null; }
    })();
    if (savedView) setView(savedView);
    viewButtons.forEach((btn) => {
      btn.addEventListener("click", () => setView(btn.dataset.viewBtn));
    });

    let searchTimer = null;
    let lastReported = "";

    function reportSearch(immediate) {
      const query = normalize(search ? search.value : "");
      window.clearTimeout(searchTimer);
      if (query.length < 2 || query === lastReported) return;

      const send = () => {
        lastReported = query;
        const visible = rows.filter((row) => !row.hidden).length;
        sendSiteEvent("search", {
          target: location.pathname,
          label: "directory filter",
          meta: { query, query_length: query.length, results: visible }
        });
      };
      if (immediate) send();
      else searchTimer = window.setTimeout(send, 900);
    }

    function apply() {
      const query = normalize(search ? search.value : "");
      const words = query.split(/\s+/).filter(Boolean);
      let visible = 0;
      let letter = "";

      rows.slice().sort(order[sort]).forEach((row) => {
        const matchesFilter = filter === "all"
          || (filter === "saved" ? savedSet.has(row.id) : row.dataset.category === filter);
        const matchesQuery = words.every((word) => haystacks.get(row).includes(word));
        const show = matchesFilter && matchesQuery;
        row.hidden = !show;
        if (show) {
          visible += 1;
          const current = row.querySelector(".idx").dataset.l;
          row.classList.toggle("first", current !== letter);
          letter = current;
        }
        ledger.appendChild(row);
      });

      ledger.dataset.sort = sort;
      if (shown) shown.textContent = String(visible);
      if (resetBtn) resetBtn.classList.toggle("is-visible", Boolean(query || filter !== "all" || sort !== "az"));
      if (empty) {
        empty.classList.toggle("visible", visible === 0);
        if (visible === 0) renderEmpty(empty, search ? search.value.trim() : "");
      }
      syncUrl(query);
      window.dispatchEvent(new CustomEvent("xopen:filterchange", { detail: { filter } }));
    }

    function renderEmpty(node, rawQuery) {
      if (filter === "saved" && !rawQuery) {
        const savedEmpty = node.dataset.savedEmpty;
        if (savedEmpty) {
          node.textContent = savedEmpty;
          return;
        }
      }
      const template = node.dataset.emptyTemplate;
      const cta = node.dataset.emptyCta;
      const feedbackUrl = node.dataset.feedbackUrl;
      if (!template || !cta || !feedbackUrl || !rawQuery) return;

      node.textContent = template.replace("{q}", rawQuery) + " ";
      const link = document.createElement("a");
      link.href = `${feedbackUrl}?type=project&message=${encodeURIComponent(rawQuery)}`;
      link.className = "card-link";
      link.textContent = cta;
      node.appendChild(link);
    }

    function syncUrl(query) {
      if (!window.history || !history.replaceState) return;
      const params = new URLSearchParams(location.search);
      query ? params.set("q", search.value.trim()) : params.delete("q");
      filter && filter !== "all" ? params.set("cat", filter) : params.delete("cat");
      sort !== "az" ? params.set("sort", sort) : params.delete("sort");
      const search_ = params.toString();
      history.replaceState(null, "", location.pathname + (search_ ? `?${search_}` : "") + location.hash);
    }

    function setFilter(value) {
      const match = buttons.find((button) => button.dataset.filter === value);
      if (!match) return false;
      filter = value;
      buttons.forEach((item) => item.setAttribute("aria-pressed", String(item === match)));
      return true;
    }

    function setSort(value) {
      if (!order[value]) return false;
      sort = value;
      sortButtons.forEach((item) => item.setAttribute("aria-pressed", String(item.dataset.sort === value)));
      return true;
    }

    function toggleRow(row, force) {
      const button = row.querySelector(".tog");
      const open = force === undefined ? button.getAttribute("aria-expanded") !== "true" : force;
      row.classList.toggle("open", open);
      row.querySelector(".more").hidden = !open;
      button.setAttribute("aria-expanded", String(open));
      button.textContent = open ? "–" : "+";
    }

    buttons.forEach((button) => {
      button.addEventListener("click", () => {
        setFilter(button.dataset.filter);
        apply();
      });
    });

    if (resetBtn) {
      resetBtn.addEventListener("click", () => {
        if (search) search.value = "";
        setFilter("all");
        setSort("az");
        apply();
      });
    }

    document.querySelectorAll("[data-filter-jump]").forEach((el) => {
      el.addEventListener("click", () => {
        const cat = el.dataset.filterJump;
        if (setFilter(cat)) apply();
        document.getElementById("index")?.scrollIntoView({ behavior: "instant", block: "start" });
      });
    });

    sortButtons.forEach((button) => {
      button.addEventListener("click", () => {
        setSort(button.dataset.sort);
        apply();
      });
    });

    ledger.addEventListener("click", (event) => {
      const saveBtn = event.target.closest("[data-save]");
      if (saveBtn) {
        const id = saveBtn.dataset.save;
        if (savedSet.has(id)) savedSet.delete(id);
        else savedSet.add(id);
        persistSaved(savedSet);
        syncSavedUi();
        if (filter === "saved") apply();
        return;
      }
      const tagBtn = event.target.closest("[data-tag]");
      if (tagBtn && search) {
        search.value = tagBtn.dataset.tag;
        apply();
        reportSearch(true);
        return;
      }
      const copy = event.target.closest("[data-copy]");
      if (copy) {
        const url = `${location.origin}${location.pathname}#${copy.dataset.copy}`;
        if (navigator.clipboard) navigator.clipboard.writeText(url).catch(() => {});
        const label = copy.textContent;
        copy.textContent = copy.dataset.done;
        window.setTimeout(() => { copy.textContent = label; }, 1400);
        return;
      }
      const toggle = event.target.closest(".tog");
      if (toggle) toggleRow(toggle.closest("[data-row]"));
    });

    document.addEventListener("keydown", (event) => {
      if (!search) return;
      const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName);
      if (event.key === "/" && !typing && !event.metaKey && !event.ctrlKey) {
        event.preventDefault();
        search.focus();
      }
      if (event.key === "Escape" && document.activeElement === search && search.value) {
        search.value = "";
        apply();
      }
    });

    const initial = new URLSearchParams(location.search);
    if (initial.get("cat")) setFilter(initial.get("cat"));
    if (initial.get("sort")) setSort(initial.get("sort"));

    function focusHashRow() {
      const id = decodeURIComponent(location.hash.slice(1));
      if (!id) return;
      const row = ledger.querySelector(`[data-row]#${CSS.escape(id)}`);
      if (!row) return;
      setFilter("all");
      if (search) search.value = "";
      apply();
      toggleRow(row, true);
      const scrollToRow = () => row.scrollIntoView({ block: "center", behavior: "instant" });
      requestAnimationFrame(() => requestAnimationFrame(scrollToRow));
      if (document.readyState !== "complete") {
        window.addEventListener("load", scrollToRow, { once: true });
      }
    }
    window.addEventListener("hashchange", focusHashRow);

    if (search) {
      const query = initial.get("q");
      if (query) search.value = query;
      search.addEventListener("input", () => {
        apply();
        reportSearch();
      });
    }
    syncSavedUi();
    apply();
    if (search && search.value) reportSearch(true);
    focusHashRow();
  }

  /* ============================ Alternatives Filter ============================ */
  function initAlternativesFilter() {
    const grid = document.querySelector("[data-alt-grid]");
    if (!grid) return;

    const cards = Array.from(grid.querySelectorAll(".alt-card"));
    const search = document.querySelector("[data-alt-search]");
    const buttons = Array.from(document.querySelectorAll("[data-alt-filter]"));
    const shown = document.querySelector("[data-alt-shown]");
    const empty = document.querySelector("[data-alt-empty]");
    let cat = "all";

    function applyAlt() {
      const q = normalize(search ? search.value : "");
      const words = q.split(/\s+/).filter(Boolean);
      let visible = 0;

      cards.forEach((card) => {
        const matchCat = cat === "all" || card.dataset.category === cat;
        const matchQuery = !words.length || words.every((w) => normalize(card.textContent).includes(w));
        const show = matchCat && matchQuery;
        card.hidden = !show;
        if (show) visible += 1;
      });

      if (shown) shown.textContent = String(visible);
      if (empty) empty.classList.toggle("visible", visible === 0);
    }

    buttons.forEach((btn) => {
      btn.addEventListener("click", () => {
        cat = btn.dataset.altFilter;
        buttons.forEach((item) => item.setAttribute("aria-pressed", String(item === btn)));
        applyAlt();
      });
    });

    if (search) search.addEventListener("input", applyAlt);
  }

  /* ============================ Copyable Code Blocks ============================ */
  function initCopyBlocks() {
    document.addEventListener("click", (event) => {
      const btn = event.target.closest("[data-copy-code]");
      if (!btn) return;
      const code = btn.parentElement?.querySelector("code");
      if (!code) return;
      if (navigator.clipboard) navigator.clipboard.writeText(code.textContent).catch(() => {});
      const prev = btn.textContent;
      btn.textContent = btn.dataset.done || "Copied";
      window.setTimeout(() => { btn.textContent = prev; }, 1400);
    });
  }

  /* ============================ Feedback Form ============================ */
  function initFeedback() {
    const form = document.querySelector("[data-feedback-form]");
    if (!form) return;

    const status = document.querySelector("[data-feedback-status]");
    const sendingMessage = form.dataset.sendingMessage || "Sending...";
    const successMessage = form.dataset.successMessage || "Thank you. Your feedback has been received.";
    const errorMessage = form.dataset.errorMessage || "Unable to send feedback.";
    const params = new URLSearchParams(location.search);
    const presetType = params.get("type");
    const presetMessage = params.get("message");
    const typeField = form.querySelector("[name='type']");
    const messageField = form.querySelector("[name='message']");
    if (typeField && presetType && [...typeField.options].some((o) => o.value === presetType)) {
      typeField.value = presetType;
    }
    if (messageField && presetMessage && !messageField.value) {
      messageField.value = presetMessage;
      messageField.focus();
    }

    const pageField = form.querySelector("[name='page']");
    if (pageField && !pageField.value) {
      try {
        pageField.value = document.referrer ? new URL(document.referrer).pathname : location.pathname;
      } catch {
        pageField.value = location.pathname;
      }
    }

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      if (status) status.textContent = sendingMessage;

      const data = new FormData(form);
      const payload = Object.fromEntries(data.entries());

      try {
        const response = await fetch("/api/feedback", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload)
        });
        const json = await response.json();
        if (!response.ok || !json.success) throw new Error(json.error || errorMessage);
        sendSiteEvent("feedback_submit", {
          target: location.pathname,
          label: payload.type || "general"
        });
        form.reset();
        if (pageField) pageField.value = location.pathname;
        if (status) status.textContent = successMessage;
      } catch (error) {
        if (status) status.textContent = error.message || errorMessage;
      }
    });
  }

  /* ============================ Guestbook ============================ */
  function initGuestbook() {
    const root = document.querySelector("[data-guestbook]");
    if (!root) return;

    const list = root.querySelector("[data-guestbook-list]");
    const form = root.querySelector("[data-guestbook-form]");
    const status = root.querySelector("[data-guestbook-status]");
    const count = root.querySelector("[data-guestbook-count]");
    const loadErrorFallback = {
      en: "Could not load messages.",
      zh: "暂时无法加载留言。",
      ja: "メッセージを読み込めませんでした。"
    }[currentLocale()];
    const text = {
      sending: root.dataset.sendingMessage || "Posting…",
      success: root.dataset.successMessage || "Posted. Thanks for stopping by.",
      error: root.dataset.errorMessage || "Could not post your message.",
      loadError: root.dataset.loadErrorMessage || loadErrorFallback,
      loading: root.dataset.loadingMessage || "Loading messages…",
      empty: root.dataset.emptyMessage || "No messages yet. Be the first.",
      countLabel: root.dataset.countLabel || "{n} messages",
      replyLabel: root.dataset.replyLabel || "xopen replied",
      justNow: root.dataset.justNowLabel || "just now"
    };
    const locale = document.documentElement.lang || "en";

    function timeAgo(seconds) {
      const diff = Math.max(0, Math.floor(Date.now() / 1000) - Number(seconds || 0));
      if (diff < 60) return text.justNow;
      const date = new Date(Number(seconds) * 1000);
      try {
        return date.toLocaleDateString(locale, { year: "numeric", month: "short", day: "numeric" });
      } catch {
        return date.toISOString().slice(0, 10);
      }
    }

    function render(items) {
      list.textContent = "";
      if (!items.length) {
        const empty = document.createElement("li");
        empty.className = "guestbook-entry empty-note";
        empty.textContent = text.empty;
        list.appendChild(empty);
        return;
      }

      items.forEach((item) => {
        const li = document.createElement("li");
        li.className = "guestbook-entry";

        const head = document.createElement("div");
        head.className = "guestbook-head";

        const whoWrap = document.createElement("div");
        whoWrap.className = "guestbook-who";

        const avatar = document.createElement("span");
        avatar.className = "guestbook-avatar";
        avatar.setAttribute("aria-hidden", "true");
        avatar.textContent = (String(item.name || "A").trim().charAt(0) || "A").toUpperCase();

        const who = document.createElement("span");
        who.className = "guestbook-name";
        if (item.link) {
          const anchor = document.createElement("a");
          anchor.href = item.link;
          anchor.target = "_blank";
          anchor.rel = "noopener nofollow ugc";
          anchor.textContent = item.name;
          who.appendChild(anchor);
        } else {
          who.textContent = item.name;
        }
        whoWrap.append(avatar, who);

        const when = document.createElement("time");
        when.className = "guestbook-time";
        when.dateTime = new Date(Number(item.created_at) * 1000).toISOString();
        when.textContent = timeAgo(item.created_at);

        head.append(whoWrap, when);

        const body = document.createElement("p");
        body.className = "guestbook-message";
        body.textContent = item.message;

        li.append(head, body);

        if (item.reply) {
          const reply = document.createElement("div");
          reply.className = "guestbook-reply";
          const label = document.createElement("span");
          label.className = "guestbook-reply-label";
          label.textContent = text.replyLabel;
          const replyBody = document.createElement("p");
          replyBody.textContent = item.reply;
          reply.append(label, replyBody);
          li.appendChild(reply);
        }

        list.appendChild(li);
      });
    }

    async function load() {
      try {
        const response = await fetch("/api/guestbook?limit=60", { cache: "no-store" });
        const json = await response.json();
        if (!response.ok || !json.success) throw new Error("load failed");
        render(json.items || []);
        if (count) count.textContent = text.countLabel.replace("{n}", json.total || 0);
      } catch {
        list.textContent = "";
        const failed = document.createElement("li");
        failed.className = "guestbook-entry empty-note";
        failed.textContent = text.loadError;
        list.appendChild(failed);
      }
    }

    if (list) {
      list.textContent = "";
      const loading = document.createElement("li");
      loading.className = "guestbook-entry empty-note";
      loading.textContent = text.loading;
      list.appendChild(loading);
      load();
    }

    if (form) {
      form.addEventListener("submit", async (event) => {
        event.preventDefault();
        const payload = Object.fromEntries(new FormData(form).entries());
        payload.lang = locale;
        if (status) status.textContent = text.sending;

        try {
          const response = await fetch("/api/guestbook", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
          });
          const json = await response.json();
          if (!response.ok || !json.success) throw new Error(json.error || text.error);
          form.reset();
          if (status) status.textContent = text.success;
          sendSiteEvent("guestbook_submit", { target: location.pathname, label: "guestbook" });
          load();
        } catch (error) {
          if (status) status.textContent = error.message || text.error;
        }
      });
    }

    document.addEventListener("visibilitychange", () => {
      if (document.visibilityState === "visible") load();
    });
  }

  function initOwnerEntry() {
    if (location.pathname === "/admin-feedback.html") return;
    if (document.querySelector("[data-owner-entry]")) return;

    const entry = document.createElement("a");
    entry.className = "owner-entry";
    entry.href = "/admin-feedback.html";
    entry.setAttribute("aria-label", "Open feedback admin");
    entry.setAttribute("data-owner-entry", "");
    entry.innerHTML = '<span aria-hidden="true"></span>';
    document.body.appendChild(entry);
  }

  function initSiteEvents() {
    sendSiteEvent("page_view");

    document.addEventListener("click", (event) => {
      const link = event.target.closest("a[href]");
      if (!link) return;

      const href = link.getAttribute("href") || "";
      const label = normalize(link.textContent).slice(0, 120);
      const isOutbound = /^https?:\/\//i.test(href) && !href.includes(location.hostname);
      const isPrimaryRoute = Boolean(link.closest(".nav-links, .nav-side, .run-chips, .action-row, .footer-links"));
      if (!isOutbound && !isPrimaryRoute) return;

      sendSiteEvent(isOutbound ? "outbound_click" : "nav_click", {
        target: href,
        label
      });
    }, { capture: true });

    document.querySelectorAll("form[role='search'], .home-search").forEach((form) => {
      form.addEventListener("submit", () => {
        const input = form.querySelector("input[type='search'], input[name='q']");
        const query = input ? input.value.trim() : "";
        sendSiteEvent("search", {
          target: form.getAttribute("action") || location.pathname,
          label: "site search",
          meta: {
            query,
            query_length: query.length
          }
        });
      });
    });

    document.querySelectorAll(".button, .ghost, .card-link").forEach((button) => {
      button.addEventListener("click", () => {
        const href = button.getAttribute("href") || "";
        if (!href) return;
        if (button.closest(".nav-links, .nav-side, .run-chips, .action-row, .footer-links")) return;
        sendSiteEvent("cta_click", {
          target: href,
          label: normalize(button.textContent).slice(0, 120)
        });
      });
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    initTheme();
    initSiteEvents();
    initDirectory();
    initConstellation();
    initCommandPalette();
    initAlternativesFilter();
    initCopyBlocks();
    initFeedback();
    initGuestbook();
    initOwnerEntry();
  });
})();
