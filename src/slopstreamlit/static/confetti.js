window.__slopConfetti = window.__slopConfetti || function (count) {
  var emojis = ["✨", "🚀", "💎", "🤖", "💜", "🌈", "⚡", "🔮", "🎉", "📈"];
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var n = reduce ? 12 : (count || 90);
  var layer = document.createElement("div");
  layer.setAttribute("aria-hidden", "true");
  layer.dataset.slopChrome = "confetti";
  layer.style.cssText = "position:fixed;inset:0;pointer-events:none;z-index:999999;overflow:hidden";
  document.body.appendChild(layer);
  var longest = 0;
  for (var i = 0; i < n; i++) {
    var s = document.createElement("span");
    var dur = 2200 + Math.random() * 2600;
    var delay = Math.random() * 700;
    longest = Math.max(longest, dur + delay);
    s.textContent = emojis[(Math.random() * emojis.length) | 0];
    s.style.cssText = "position:absolute;top:-8vh;left:" + (Math.random() * 100) + "vw;font-size:" + (16 + Math.random() * 22) + "px;will-change:transform";
    layer.appendChild(s);
    if (s.animate) {
      s.animate(
        [
          { transform: "translate3d(0,0,0) rotate(0deg)", opacity: 1 },
          { transform: "translate3d(" + ((Math.random() - 0.5) * 30) + "vw,118vh,0) rotate(" + ((Math.random() - 0.5) * 900) + "deg)", opacity: 0.9 }
        ],
        { duration: dur, delay: delay, easing: "cubic-bezier(.25,.6,.45,1)", fill: "both" }
      );
    }
  }
  setTimeout(function () { layer.remove(); }, longest + 200);
};
