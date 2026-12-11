(function () {
  var LEVELS = ["tasteful", "vibecoded", "unhinged", "agi"];
  var host = document.getElementById("slop-host");
  if (!host) return;
  var S = window.__slop || (window.__slop = { running: false });
  S.level = host.dataset.level || "vibecoded";
  S.ssLevel = host.dataset.slopstrapLevel || "3";
  S.replies = JSON.parse(host.dataset.replies || "[]");
  S.statuses = JSON.parse(host.dataset.statuses || "[]");

  if (S.running) {
    S.apply();
    return;
  }
  S.running = true;
  S.nodes = {};
  S.cleanups = [];

  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var at = function (level) { return LEVELS.indexOf(S.level) >= LEVELS.indexOf(level); };
  var SS = function () { return window.Slopstrap; };

  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }

  function mount(key, factory, parent, prepend) {
    var node = S.nodes[key];
    if (!parent) return null;
    if (!node) {
      node = factory();
      node.dataset.slopChrome = key;
      S.nodes[key] = node;
    }
    if (node.parentNode !== parent) {
      if (prepend) parent.insertBefore(node, parent.firstChild);
      else parent.appendChild(node);
    }
    return node;
  }

  function unmount(key) {
    var node = S.nodes[key];
    if (node) node.remove();
    delete S.nodes[key];
  }

  function listen(target, type, fn, opts) {
    target.addEventListener(type, fn, opts);
    S.cleanups.push(function () { target.removeEventListener(type, fn, opts); });
  }

  // ---------- chrome, built from Slopstrap classes ----------

  function orbs() {
    var layer = el("div", "slop-orb-layer");
    layer.setAttribute("aria-hidden", "true");
    layer.innerHTML =
      '<div class="slop-orb slop-orb-purple"></div><div class="slop-orb slop-orb-cyan"></div>' +
      '<div class="slop-orb slop-orb-pink"></div><div class="slop-orb slop-orb-emerald"></div>';
    return layer;
  }

  function announcement() {
    var bar = el("div", "slop-announcement", "SlopStreamlit Pro now in beta — contact our <a href=\"#\">sales team</a> for more information.");
    bar.querySelector("a").addEventListener("click", function (e) {
      e.preventDefault();
      var bot = S.nodes.chatbot;
      if (bot) bot.classList.add("slop-chat-open");
      else if (window.__slopConfetti) window.__slopConfetti(40);
    });
    return bar;
  }

  function brandName() {
    var t = (document.title || "").replace(/^✨\s*/, "").replace(/\s*\|\s*AI-Powered$/, "").trim();
    return t && t.length <= 28 && t !== "Streamlit" ? t : "SlopStreamlit";
  }

  function brand() {
    var b = el("div", "slop-st-brand");
    b.innerHTML =
      '<span class="slop-brand"><span class="slop-brand-mark">✨</span><span class="slop-st-brand-name"></span>' +
      '<span class="slop-badge slop-badge-ai">v4.2 AI</span></span>' +
      '<span class="slop-status"><span class="slop-dot slop-dot-green"></span><span class="slop-st-status-text"></span></span>';
    var colors = ["green", "purple", "cyan", "amber", "pink", "rainbow"];
    var i = 0;
    var tick = function () {
      var items = S.statuses.length ? S.statuses : ["All Systems Operational"];
      b.querySelector(".slop-st-status-text").textContent = items[i % items.length];
      b.querySelector(".slop-status .slop-dot").className = "slop-dot slop-dot-" + colors[i % colors.length];
      i++;
    };
    tick();
    var t = setInterval(tick, 4200);
    S.cleanups.push(function () { clearInterval(t); });
    return b;
  }

  function footer() {
    return el(
      "div",
      "slop-st-footer",
      '<div class="slop-st-section-label">Trusted by innovative teams at the world\u2019s leading companies</div>' +
        "<div data-slop-marquee></div>" +
        'Made with <span style="color:#ec4899">💜</span> and ✨ by AI · © 2026 SlopStreamlit, Inc. · All vibes reserved · ' +
        '<span class="slop-badge slop-badge-emerald">✓ SOC 2 Type ∞</span>'
    );
  }

  function chatbot() {
    var root = el("div", "slop-chat");
    root.innerHTML =
      '<div class="slop-chat-panel slop-terminal slop-card-beam" role="dialog" aria-label="Slopi">' +
      '<div class="slop-chat-head"><span class="slop-avatar">AI</span><div><b>Slopi ✨</b><small><span class="slop-dot slop-dot-green"></span> Online · replies instantly-ish</small></div><button class="slop-chat-x" aria-label="Close">×</button></div>' +
      '<div class="slop-chat-log"><div class="slop-chat-msg slop-chat-bot">Hi! 👋 I\u2019m Slopi, your AI assistant. How can I supercharge your workflow today?</div></div>' +
      '<form class="slop-chat-form slop-ai-bar"><input class="slop-chat-input" placeholder="Ask me anything ✨" autocomplete="off"/><button type="submit" class="slop-btn slop-btn-primary slop-btn-sm">✨ Ask</button></form>' +
      "</div>" +
      '<button class="slop-chat-bubble slop-btn slop-btn-primary" aria-label="Chat with Slopi"><span>✨</span>Hi! 👋 I\u2019m Slopi</button>';
    var log = root.querySelector(".slop-chat-log");
    var input = root.querySelector(".slop-chat-input");
    root.querySelector(".slop-chat-bubble").addEventListener("click", function () {
      root.classList.toggle("slop-chat-open");
      if (root.classList.contains("slop-chat-open")) input.focus();
    });
    root.querySelector(".slop-chat-x").addEventListener("click", function () { root.classList.remove("slop-chat-open"); });
    ["keydown", "keyup", "keypress"].forEach(function (t) {
      input.addEventListener(t, function (e) { e.stopPropagation(); });
    });
    root.querySelector(".slop-chat-form").addEventListener("submit", function (e) {
      e.preventDefault();
      var q = input.value.trim();
      if (!q) return;
      input.value = "";
      log.appendChild(el("div", "slop-chat-msg slop-chat-user")).textContent = q;
      var typing = log.appendChild(el("div", "slop-chat-msg slop-chat-bot slop-chat-typing", "<i></i><i></i><i></i>"));
      log.scrollTop = log.scrollHeight;
      setTimeout(function () {
        var replies = S.replies.length ? S.replies : ["Great question! ✨"];
        typing.classList.remove("slop-chat-typing");
        typing.textContent = replies[(Math.random() * replies.length) | 0];
        log.scrollTop = log.scrollHeight;
      }, 900 + Math.random() * 1200);
    });
    return root;
  }

  // ---------- Streamlit element decoration ----------

  var CARD_SELECTOR = [
    '[data-testid="stVerticalBlock"]',
    '[data-testid="stHorizontalBlock"]',
    '[data-testid="stColumn"]',
    '[data-testid="stForm"]',
    '[data-testid="stExpander"] > details',
    '[data-testid="stMetric"]',
    '[data-testid="stPopoverBody"]'
  ].join(",");

  var accentCounter = 0;

  function tagCards() {
    var nodes = document.querySelectorAll(CARD_SELECTOR);
    for (var i = 0; i < nodes.length; i++) {
      var n = nodes[i];
      if (n.hasAttribute("data-slop-card")) continue;
      var cs = getComputedStyle(n);
      if (cs.borderTopStyle === "none" || parseFloat(cs.borderTopWidth) === 0) continue;
      n.setAttribute("data-slop-card", "");
      n.setAttribute("data-slop-spotlight", "");
      n.setAttribute("data-slop-accent", String(accentCounter++ % 6));
    }
    var cards = document.querySelectorAll("[data-slop-card]");
    for (var j = 0; j < cards.length; j++) {
      var depth = 0;
      var p = cards[j].parentElement;
      while (p) {
        if (p.hasAttribute && p.hasAttribute("data-slop-card")) depth++;
        p = p.parentElement;
      }
      var d = String(Math.min(depth, 2));
      if (cards[j].getAttribute("data-slop-depth") !== d) cards[j].setAttribute("data-slop-depth", d);
    }
  }

  var counted = new WeakSet();

  function firstNumericText(root) {
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    var t;
    while ((t = w.nextNode())) if (/\d/.test(t.nodeValue)) return t;
    return null;
  }

  function countUp(root) {
    if (counted.has(root)) return;
    counted.add(root);
    if (reduce) return;
    var node = firstNumericText(root);
    if (!node) return;
    var original = node.nodeValue;
    var m = original.match(/^(\D*?)(-?[\d,]*\.?\d+)(.*)$/s);
    if (!m) return;
    var target = parseFloat(m[2].replace(/,/g, ""));
    if (!isFinite(target) || target === 0) return;
    var decimals = (m[2].split(".")[1] || "").length;
    var commas = m[2].indexOf(",") >= 0;
    var start = performance.now();
    var last = original;
    var fmt = function (v) {
      var s = v.toFixed(decimals);
      if (commas) {
        var parts = s.split(".");
        parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ",");
        s = parts.join(".");
      }
      return m[1] + s + m[3];
    };
    var frame = function (now) {
      if (node.nodeValue !== last) return;
      var k = Math.min(1, (now - start) / 1400);
      last = k === 1 ? original : fmt(target * (1 - Math.pow(1 - k, 3)));
      node.nodeValue = last;
      if (k < 1) requestAnimationFrame(frame);
    };
    last = fmt(0);
    node.nodeValue = last;
    requestAnimationFrame(frame);
  }

  function prefixTitle() {
    if (at("vibecoded") && document.title && document.title.indexOf("✨") !== 0) {
      document.title = "✨ " + document.title;
    }
  }

  // ---------- render loop ----------

  S.apply = function () {
    var root = document.documentElement;
    root.setAttribute("data-slop-level", S.ssLevel);
    if (SS()) SS().setLevel(S.ssLevel);
    mount("orbs", orbs, document.body, true);
    if (at("vibecoded")) {
      root.setAttribute("data-slop-chrome", "on");
      mount("announcement", announcement, document.body);
    } else {
      root.removeAttribute("data-slop-chrome");
      unmount("announcement");
      unmount("brand");
      unmount("footer");
    }
    scan();
  };

  function scan() {
    S.pending = false;
    if (!document.getElementById("slop-host")) return teardown();
    tagCards();
    var vals = document.querySelectorAll('[data-testid="stMetricValue"]');
    for (var i = 0; i < vals.length; i++) countUp(vals[i]);
    if (at("vibecoded")) {
      prefixTitle();
      mount("brand", brand, document.querySelector('[data-testid="stHeader"]'));
      var bn = S.nodes.brand && S.nodes.brand.querySelector(".slop-st-brand-name");
      if (bn && bn.textContent !== brandName()) bn.textContent = brandName();
      mount("footer", footer, document.querySelector('[data-testid="stMain"]'));
    }
    if (at("unhinged") || document.querySelector("[data-slop-chatbot]")) mount("chatbot", chatbot, document.body);
    else unmount("chatbot");
    if (SS()) SS().init();
  }

  function ours(n) {
    return n.nodeType !== 1 || (n.classList && (n.classList.contains("slop-sparkle-particle") || n.classList.contains("slop-sparkle"))) || (n.dataset && n.dataset.slopChrome);
  }

  function relevant(records) {
    for (var i = 0; i < records.length; i++) {
      var r = records[i];
      if (r.target.closest && r.target.closest("[data-slop-chrome], .slop-marquee, [data-slop-testimonials]")) continue;
      var nodes = Array.prototype.slice.call(r.addedNodes).concat(Array.prototype.slice.call(r.removedNodes));
      if (nodes.length && nodes.every(ours)) continue;
      return true;
    }
    return false;
  }

  function schedule() {
    if (S.pending) return;
    S.pending = true;
    requestAnimationFrame(scan);
  }

  var typed = "";
  listen(document, "keydown", function (e) {
    var tag = (e.target && e.target.tagName) || "";
    if (/INPUT|TEXTAREA|SELECT/.test(tag) || (e.target && e.target.isContentEditable)) return;
    typed = (typed + (e.key || "")).slice(-4).toLowerCase();
    if (typed === "slop") {
      if (window.__slopConfetti) window.__slopConfetti();
      if (SS()) SS().sparkleBurst(window.innerWidth / 2, window.innerHeight / 3, 24);
    }
  });

  S.observer = new MutationObserver(function (records) {
    if (relevant(records)) schedule();
  });
  S.observer.observe(document.body, { childList: true, subtree: true });
  S.titleObserver = new MutationObserver(prefixTitle);
  var titleEl = document.querySelector("title");
  if (titleEl) S.titleObserver.observe(titleEl, { childList: true, characterData: true, subtree: true });

  S.watchdog = setInterval(function () {
    if (!document.getElementById("slop-host")) teardown();
    else schedule();
  }, 700);

  // Turning slop on mid-session (say, editing the import while the app is open) restyles Vega
  // charts in place, and they keep axis-label widths measured in the old theme, so the labels
  // poke out past the chart's left edge. A fresh page draws them right, so if that happened,
  // reload once. The sessionStorage guard means it can't loop.
  function clippedCharts() {
    var svgs = document.querySelectorAll('[data-testid="stVegaLiteChart"] svg, [data-testid="stArrowVegaLiteChart"] svg');
    for (var i = 0; i < svgs.length; i++) {
      var left = svgs[i].getBoundingClientRect().left;
      var labels = svgs[i].querySelectorAll(".role-axis-label text");
      for (var j = 0; j < labels.length; j++) {
        if (labels[j].getBoundingClientRect().left < left - 1) return true;
      }
    }
    return false;
  }
  [2500, 5000].forEach(function (ms) {
    var t = setTimeout(function () {
      if (!S.running || !clippedCharts()) return;
      var key = "slopstreamlit-reflow";
      var last = Number(window.sessionStorage.getItem(key) || 0);
      if (Date.now() - last < 30000) return;
      window.sessionStorage.setItem(key, String(Date.now()));
      window.location.reload();
    }, ms);
    S.cleanups.push(function () { clearTimeout(t); });
  });

  function teardown() {
    if (!S.running) return;
    S.running = false;
    clearInterval(S.watchdog);
    S.observer.disconnect();
    S.titleObserver.disconnect();
    Object.keys(S.nodes).forEach(unmount);
    S.cleanups.forEach(function (fn) { fn(); });
    S.cleanups = [];
    if (SS()) SS().setLevel(1);
    document.querySelectorAll("[data-slop-card]").forEach(function (n) {
      ["data-slop-card", "data-slop-accent", "data-slop-depth", "data-slop-spotlight", "data-slop-spotlight-bound"].forEach(function (a) { n.removeAttribute(a); });
      n.style.removeProperty("--mouse-x");
      n.style.removeProperty("--mouse-y");
    });
    document.documentElement.removeAttribute("data-slop-level");
    document.documentElement.removeAttribute("data-slop-chrome");
    if (document.title.indexOf("✨ ") === 0) document.title = document.title.slice(2);
  }

  S.apply();
})();
