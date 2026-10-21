(function () {
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Ambient background: soft sunlit glows drifting behind the page. */
  function ambient() {
    var canvas = document.getElementById("ambient");
    if (!canvas || !canvas.getContext) return;
    var ctx = canvas.getContext("2d");
    var styles = getComputedStyle(document.documentElement);
    var colors = ["--sky", "--coral", "--mint", "--butter", "--lilac"].map(function (name) {
      return styles.getPropertyValue(name).trim();
    });
    var w = 0, h = 0, blobs = [];

    function rgba(hex, a) {
      var n = parseInt(hex.replace("#", ""), 16);
      return "rgba(" + (n >> 16 & 255) + "," + (n >> 8 & 255) + "," + (n & 255) + "," + a + ")";
    }
    function resize() {
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      w = window.innerWidth;
      h = window.innerHeight;
      canvas.width = w * dpr;
      canvas.height = h * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      blobs = colors.map(function (c) {
        return {
          x: Math.random() * w,
          y: Math.random() * h,
          r: 220 + Math.random() * 200,
          c: c,
          a: Math.random() * Math.PI * 2,
          s: 0.0015 + Math.random() * 0.0015
        };
      });
    }
    function draw() {
      ctx.clearRect(0, 0, w, h);
      blobs.forEach(function (b) {
        b.a += b.s;
        var x = b.x + Math.cos(b.a) * 80;
        var y = b.y + Math.sin(b.a * 1.3) * 60;
        var g = ctx.createRadialGradient(x, y, 0, x, y, b.r);
        g.addColorStop(0, rgba(b.c, 0.26));
        g.addColorStop(1, rgba(b.c, 0));
        ctx.fillStyle = g;
        ctx.fillRect(x - b.r, y - b.r, b.r * 2, b.r * 2);
      });
    }
    function loop() {
      if (!document.hidden) draw();
      window.requestAnimationFrame(loop);
    }

    resize();
    window.addEventListener("resize", function () { resize(); draw(); });
    if (reduced) draw(); else loop();
  }

  /* Stack legend: highlight the tools a chosen product uses. */
  function stackFilter() {
    var legend = document.querySelector("[data-stack-legend]");
    var grid = document.querySelector("[data-stack-grid]");
    if (!legend || !grid) return;
    legend.addEventListener("click", function (e) {
      var button = e.target.closest("button");
      if (!button) return;
      var slug = button.dataset.project;
      legend.querySelectorAll("button").forEach(function (b) {
        b.setAttribute("aria-pressed", String(b === button));
      });
      grid.classList.toggle("is-filtering", slug !== "all");
      grid.querySelectorAll(".chip").forEach(function (chip) {
        var users = chip.dataset.projects.trim().split(/\s+/);
        chip.classList.toggle("is-on", slug !== "all" && users.indexOf(slug) !== -1);
      });
    });
  }

  /* Copy email to clipboard. */
  function copyEmail() {
    var button = document.querySelector("[data-copy-email]");
    var email = document.querySelector("[data-email]");
    if (!button || !email) return;
    button.addEventListener("click", function () {
      var label = button.textContent;
      function show(text) {
        button.textContent = text;
        setTimeout(function () { button.textContent = label; }, 1800);
      }
      if (!navigator.clipboard) return show("Copy not supported");
      navigator.clipboard.writeText(email.textContent.trim()).then(
        function () { show("Copied"); },
        function () { show("Copy failed"); }
      );
    });
  }

  ambient();
  stackFilter();
  copyEmail();
})();
