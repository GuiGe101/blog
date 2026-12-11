/* 归舸的大窝 · 交互层
   首屏墨点 / 打字机 / 数字滚动 / 滚动进场 / 视差 / 主题 / 搜索 */

(function () {
  "use strict";

  var doc = document;
  var root = doc.documentElement;
  var body = doc.body;
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* 站点根路径 */
  var siteRoot = "";
  var scripts = doc.getElementsByTagName("script");
  for (var i = 0; i < scripts.length; i++) {
    if (scripts[i].src && scripts[i].src.indexOf("app.js") !== -1) {
      siteRoot = scripts[i].src.replace(/assets\/app\.js.*$/, "");
      break;
    }
  }

  /* ---------------- 首屏墨点 ---------------- */

  (function ink() {
    var canvas = doc.getElementById("ink");
    if (!canvas || reduceMotion) return;

    var ctx = canvas.getContext("2d");
    if (!ctx) return;

    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var w = 0;
    var h = 0;
    var dots = [];
    var mouse = { x: -9999, y: -9999 };
    var running = true;
    var raf = 0;

    function resize() {
      var rect = canvas.getBoundingClientRect();
      w = rect.width;
      h = rect.height;
      canvas.width = Math.floor(w * dpr);
      canvas.height = Math.floor(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      build();
    }

    function build() {
      var count = w < 720 ? 42 : w < 1200 ? 70 : 96;
      dots = [];
      for (var i = 0; i < count; i++) {
        var r = Math.random() * 2.4 + 0.6;
        dots.push({
          x: Math.random() * w,
          y: Math.random() * h,
          vx: (Math.random() - 0.5) * 0.16,
          vy: (Math.random() - 0.5) * 0.16,
          r: r,
          a: Math.random() * 0.4 + 0.12,
          hue: Math.random() < 0.22 ? 12 : 0
        });
      }
    }

    function frame() {
      if (!running) return;
      ctx.clearRect(0, 0, w, h);

      for (var i = 0; i < dots.length; i++) {
        var d = dots[i];

        d.x += d.vx;
        d.y += d.vy;

        if (d.x < -20) d.x = w + 20;
        if (d.x > w + 20) d.x = -20;
        if (d.y < -20) d.y = h + 20;
        if (d.y > h + 20) d.y = -20;

        var dx = d.x - mouse.x;
        var dy = d.y - mouse.y;
        var dist = Math.sqrt(dx * dx + dy * dy);
        if (dist < 150) {
          var push = (150 - dist) / 150;
          d.x += (dx / (dist || 1)) * push * 1.6;
          d.y += (dy / (dist || 1)) * push * 1.6;
        }

        ctx.beginPath();
        ctx.arc(d.x, d.y, d.r, 0, Math.PI * 2);
        if (d.hue === 12) {
          ctx.fillStyle = "rgba(212,85,61," + d.a * 0.9 + ")";
        } else {
          ctx.fillStyle = "rgba(237,234,228," + d.a + ")";
        }
        ctx.fill();
      }

      raf = window.requestAnimationFrame(frame);
    }

    window.addEventListener("resize", function () {
      window.clearTimeout(canvas._t);
      canvas._t = window.setTimeout(resize, 180);
    });

    window.addEventListener(
      "pointermove",
      function (event) {
        var rect = canvas.getBoundingClientRect();
        mouse.x = event.clientX - rect.left;
        mouse.y = event.clientY - rect.top;
      },
      { passive: true }
    );

    window.addEventListener("pointerleave", function () {
      mouse.x = -9999;
      mouse.y = -9999;
    });

    doc.addEventListener("visibilitychange", function () {
      if (doc.hidden) {
        running = false;
        window.cancelAnimationFrame(raf);
      } else if (!running) {
        running = true;
        frame();
      }
    });

    resize();
    frame();
  })();

  /* ---------------- 首屏入场 ---------------- */

  window.requestAnimationFrame(function () {
    doc.body.classList.add("is-ready");
  });

  /* ---------------- 打字机 ---------------- */

  (function typewriter() {
    var el = doc.querySelector("[data-typed]");
    if (!el) return;
    var text = el.getAttribute("data-typed") || "";
    if (reduceMotion) {
      el.textContent = text;
      return;
    }
    var index = 0;
    el.textContent = "";
    /* 几何缓存：只在滚动/尺寸变化时重算，绝不在每帧里读 */
    var rects = [];
    var rectDirty = true;

    function refreshRects() {
      rects.length = 0;
      var sy = window.scrollY || 0;
      for (var i = 0; i < titles.length; i++) {
        var r = titles[i].getBoundingClientRect();
        rects.push({ top: r.top + sy, bottom: r.bottom + sy, left: r.left, right: r.right });
      }
      rectDirty = false;
    }

    window.addEventListener("scroll", function () { rectDirty = true; }, { passive: true });
    window.addEventListener("resize", function () { rectDirty = true; });

    function tick() {
      needsFrame = false;

      var dx = tx - px;
      var dy = ty - py;
      var moving = Math.abs(dx) > 0.4 || Math.abs(dy) > 0.4;

      px += dx * 0.22;
      py += dy * 0.22;

      /* —— 先读：一次性把几何拿全 —— */
      if (rectDirty) refreshRects();
      var sy = window.scrollY || 0;
      var vh = window.innerHeight;
      var hits = [];

      for (var i = 0; i < rects.length; i++) {
        var c = rects[i];
        var top = c.top - sy;
        var bottom = c.bottom - sy;
        if (bottom < -80 || top > vh + 80) continue;
        /* 指针不在标题附近就不写 —— 那个高光本来也看不见 */
        if (px < c.left - 60 || px > c.right + 60 || py < top - 60 || py > bottom + 60) continue;
        hits.push({ el: titles[i], mx: (px - c.left).toFixed(1), my: (py - top).toFixed(1) });
      }

      /* —— 再写：集中写样式 —— */
      if (glow) {
        glow.style.transform = "translate3d(" + px.toFixed(1) + "px," + py.toFixed(1) + "px,0)";
      }
      for (var j = 0; j < hits.length; j++) {
        hits[j].el.style.setProperty("--mx", hits[j].mx + "px");
        hits[j].el.style.setProperty("--my", hits[j].my + "px");
      }

      if (moving) {
        frame = window.requestAnimationFrame(tick);
        needsFrame = true;
      }
    }

    function kick() {
      if (!needsFrame) {
        needsFrame = true;
        frame = window.requestAnimationFrame(tick);
      }
    }

    window.addEventListener(
      "pointermove",
      function (event) {
        tx = event.clientX;
        ty = event.clientY;
        if (!hasPointer) {
          hasPointer = true;
          px = tx;
          py = ty;
          if (glow) body.classList.add("has-cursor");
        }
        kick();
      },
      { passive: true }
    );

    doc.addEventListener("pointerleave", function () {
      hasPointer = false;
      if (glow) body.classList.remove("has-cursor");
      tx = -600;
      ty = -600;
      kick();
    });

    /* 首屏视差：同一帧里读一次 scrollY */
    var ticking = false;

    function onScroll() {
      var y = window.scrollY || 0;
      var h = window.innerHeight || 1;

      if (heroName && y < h * 1.1) {
        var p = Math.min(y / h, 1);
        heroName.style.transform = "translate3d(0," + (-p * 90).toFixed(1) + "px,0)";
        heroName.style.opacity = String(Math.max(0, 1 - p * 1.25));
        if (heroTop) {
          heroTop.style.transform = "translate3d(0," + (-p * 44).toFixed(1) + "px,0)";
          heroTop.style.opacity = String(Math.max(0, 1 - p * 1.6));
        }
        if (heroSub) {
          heroSub.style.transform = "translate3d(0," + (-p * 56).toFixed(1) + "px,0)";
          heroSub.style.opacity = String(Math.max(0, 1 - p * 1.5));
        }
        if (heroIntro) {
          heroIntro.style.transform = "translate3d(0," + (-p * 34).toFixed(1) + "px,0)";
          heroIntro.style.opacity = String(Math.max(0, 1 - p * 1.4));
        }
        if (heroRule) {
          heroRule.style.transform = "scaleX(" + Math.max(0, 1 - p * 0.9).toFixed(3) + ")";
        }
        if (heroLower) {
          heroLower.style.transform = "translate3d(0," + (p * 26).toFixed(1) + "px,0)";
          heroLower.style.opacity = String(Math.max(0, 1 - p * 0.9));
        }
      }

      for (var i = 0; i < beats.length; i++) {
        var el = beats[i];
        var card = el.closest("[data-beat]");
        if (!card) continue;
        var rect = card.getBoundingClientRect();
        if (rect.bottom < -200 || rect.top > h + 200) continue;
        var prog = (rect.top + rect.height / 2 - h / 2) / h;
        el.style.transform = "translate3d(0," + (prog * -34).toFixed(1) + "px,0)";
      }

      ticking = false;
    }

    window.addEventListener(
      "scroll",
      function () {
        if (!ticking) {
          ticking = true;
          window.requestAnimationFrame(onScroll);
        }
      },
      { passive: true }
    );

    onScroll();
  })();

  /* ---------------- 数字滚动 ---------------- */

  function countUp(el) {
    var target = parseInt(el.getAttribute("data-count"), 10) || 0;
    if (reduceMotion || !target) {
      el.textContent = String(target);
      return;
    }
    var began = performance.now();
    var dur = 1000;
    function step(now) {
      var raw = (now - began) / dur;
      var t = raw < 0 ? 0 : raw > 1 ? 1 : raw;
      var eased = 1 - Math.pow(1 - t, 3);
      el.textContent = String(Math.round(target * eased));
      if (t < 1) window.requestAnimationFrame(step);
    }
    window.requestAnimationFrame(step);
  }

  doc.querySelectorAll("[data-count]").forEach(function (el, i) {
    /* 先归零，再滚上去；否则会先看到目标值、再跳回 0 */
    el.textContent = "0";
    window.setTimeout(function () { countUp(el); }, 380 + i * 80);
  });

  ["days", "run-days"].forEach(function (id, index) {
    var el = doc.getElementById(id);
    if (!el) return;
    var startStr = el.getAttribute("data-start");
    if (!startStr) return;
    var begun = new Date(startStr + "T00:00:00");
    var days = Math.max(1, Math.floor((Date.now() - begun.getTime()) / 86400000) + 1);
    el.setAttribute("data-count", String(days));
    window.setTimeout(function () { countUp(el); }, 640 + index * 90);
  });

  /* ---------------- 指针与滚动：一个循环 ----------------
     指针移动只记坐标；每帧算一次插值，统一写样式。
     几何只在滚动/改尺寸时量一次，不在每帧里读。 */

  (function motionEngine() {
    if (reduceMotion) return;

    var glow = doc.getElementById("cursor-glow");
    var titles = Array.prototype.slice.call(
      doc.querySelectorAll(".hh-title, .read-title.shine, .h1.shine")
    );
    var hero = doc.querySelector(".hero");
    var heroName = hero ? hero.querySelector(".hero-name") : null;
    var heroTop = hero ? hero.querySelector(".hero-top") : null;
    var heroSub = hero ? hero.querySelector(".hero-sub") : null;
    var heroIntro = hero ? hero.querySelector(".hero-intro") : null;
    var heroRule = hero ? hero.querySelector(".hero-rule") : null;
    var heroLower = hero ? hero.querySelector(".hero-lower") : null;
    var beats = Array.prototype.slice.call(doc.querySelectorAll(".beat-dd"));

    var px = -600, py = -600;
    var tx = -600, ty = -600;
    var hasPointer = false;
    var needsFrame = false;

    var rects = [];
    var rectDirty = true;

    function refreshRects() {
      rects.length = 0;
      var sy = window.scrollY || 0;
      for (var i = 0; i < titles.length; i++) {
        var r = titles[i].getBoundingClientRect();
        rects.push({ top: r.top + sy, bottom: r.bottom + sy, left: r.left, right: r.right });
      }
      rectDirty = false;
    }

    function tick() {
      needsFrame = false;

      var dx = tx - px;
      var dy = ty - py;
      var moving = Math.abs(dx) > 0.4 || Math.abs(dy) > 0.4;

      px += dx * 0.22;
      py += dy * 0.22;

      /* 先读全，再写 */
      if (rectDirty) refreshRects();
      var sy = window.scrollY || 0;
      var vh = window.innerHeight;
      var hits = [];

      for (var i = 0; i < rects.length; i++) {
        var c = rects[i];
        var top = c.top - sy;
        var bottom = c.bottom - sy;
        if (bottom < -80 || top > vh + 80) continue;
        if (px < c.left - 60 || px > c.right + 60 || py < top - 60 || py > bottom + 60) continue;
        hits.push({ el: titles[i], mx: (px - c.left).toFixed(1), my: (py - top).toFixed(1) });
      }

      if (glow) {
        glow.style.transform = "translate3d(" + px.toFixed(1) + "px," + py.toFixed(1) + "px,0)";
      }
      for (var j = 0; j < hits.length; j++) {
        hits[j].el.style.setProperty("--mx", hits[j].mx + "px");
        hits[j].el.style.setProperty("--my", hits[j].my + "px");
      }

      if (moving) {
        window.requestAnimationFrame(tick);
        needsFrame = true;
      }
    }

    function kick() {
      if (!needsFrame) {
        needsFrame = true;
        window.requestAnimationFrame(tick);
      }
    }

    window.addEventListener(
      "pointermove",
      function (event) {
        tx = event.clientX;
        ty = event.clientY;
        if (!hasPointer) {
          hasPointer = true;
          px = tx;
          py = ty;
          if (glow) body.classList.add("has-cursor");
        }
        kick();
      },
      { passive: true }
    );

    doc.addEventListener("pointerleave", function () {
      hasPointer = false;
      if (glow) body.classList.remove("has-cursor");
      tx = -600;
      ty = -600;
      kick();
    });

    /* 首屏视差 */
    var ticking = false;

    function onScroll() {
      var y = window.scrollY || 0;
      var h = window.innerHeight || 1;

      if (heroName && y < h * 1.2) {
        var t = Math.min(y / h, 1);
        heroName.style.transform = "translate3d(0," + (-t * 88).toFixed(1) + "px,0)";
        heroName.style.opacity = String(Math.max(0, 1 - t * 1.2));
        if (heroTop) {
          heroTop.style.transform = "translate3d(0," + (-t * 42).toFixed(1) + "px,0)";
          heroTop.style.opacity = String(Math.max(0, 1 - t * 1.5));
        }
        if (heroSub) {
          heroSub.style.transform = "translate3d(0," + (-t * 54).toFixed(1) + "px,0)";
          heroSub.style.opacity = String(Math.max(0, 1 - t * 1.4));
        }
        if (heroIntro) {
          heroIntro.style.transform = "translate3d(0," + (-t * 32).toFixed(1) + "px,0)";
          heroIntro.style.opacity = String(Math.max(0, 1 - t * 1.3));
        }
        if (heroRule) {
          heroRule.style.transform = "scaleX(" + Math.max(0, 1 - t * 0.9).toFixed(3) + ")";
        }
        if (heroLower) {
          heroLower.style.transform = "translate3d(0," + (t * 24).toFixed(1) + "px,0)";
          heroLower.style.opacity = String(Math.max(0, 1 - t * 0.85));
        }
      }

      for (var i = 0; i < beats.length; i++) {
        var el = beats[i];
        var card = el.closest("[data-beat]");
        if (!card) continue;
        var rect = card.getBoundingClientRect();
        if (rect.bottom < -200 || rect.top > h + 200) continue;
        var prog = (rect.top + rect.height / 2 - h / 2) / h;
        el.style.transform = "translate3d(0," + (prog * -30).toFixed(1) + "px,0)";
      }

      rectDirty = true;
      ticking = false;
    }

    window.addEventListener(
      "scroll",
      function () {
        if (!ticking) {
          ticking = true;
          window.requestAnimationFrame(onScroll);
        }
      },
      { passive: true }
    );
    window.addEventListener("resize", function () { rectDirty = true; });

    onScroll();
  })();



  /* ---------------- 目录指示线 ---------------- */

  (function tocCursor() {
    var navs = doc.querySelectorAll(".read-rail .toc");
    if (!navs.length) return;

    Array.prototype.forEach.call(navs, function (nav) {
      var cursor = nav.querySelector(".toc-cursor");
      var links = Array.prototype.slice.call(nav.querySelectorAll(".toc-a"));
      if (!cursor || !links.length) return;

      function place(el, instant) {
        if (!el) return;
        var nr = nav.getBoundingClientRect();
        var lr = el.getBoundingClientRect();
        var y = lr.top - nr.top;

        if (instant) {
          cursor.style.transition = "none";
          cursor.style.height = lr.height + "px";
          cursor.style.transform = "translate3d(0," + y + "px,0)";
          void cursor.offsetWidth;
          cursor.style.transition = "";
        } else {
          cursor.style.height = lr.height + "px";
          cursor.style.transform = "translate3d(0," + y + "px,0)";
        }
      }

      place(links[0], true);
      cursor.classList.add("is-live");

      var hovered = null;

      links.forEach(function (link) {
        link.addEventListener("pointerenter", function () {
          hovered = link;
          place(link, false);
        });
      });

      nav.addEventListener("pointerleave", function () {
        hovered = null;
        var on = nav.querySelector(".toc-a.is-on") || links[0];
        place(on, false);
      });

      /* 滚动高亮变化时，线跟着走 */
      var syncTimer = 0;
      var mo = new MutationObserver(function () {
        if (hovered) return;
        window.clearTimeout(syncTimer);
        syncTimer = window.setTimeout(function () {
          var on = nav.querySelector(".toc-a.is-on");
          if (on) place(on, false);
        }, 40);
      });

      links.forEach(function (link) {
        mo.observe(link, { attributes: true, attributeFilter: ["class"] });
      });

      window.addEventListener("resize", function () {
        place(hovered || nav.querySelector(".toc-a.is-on") || links[0], true);
      });
    });
  })();

  /* ---------------- 时间轴游标 ---------------- */

  (function axisCursor() {
    var axis = doc.querySelector("[data-axis]");
    var dot = doc.getElementById("axis-dot");
    if (!axis || !dot) return;

    var nodes = Array.prototype.slice.call(axis.querySelectorAll(".node"));
    if (!nodes.length) return;

    var current = 0;

    function place(node, instant) {
      if (!node) return;
      var target = node.querySelector(".node-dot");
      if (!target) return;

      var ar = axis.getBoundingClientRect();
      var tr = target.getBoundingClientRect();
      var x = tr.left - ar.left + tr.width / 2;
      var y = tr.top - ar.top + tr.height / 2;

      if (instant) {
        dot.style.transition = "none";
        dot.style.transform = "translate3d(" + x + "px," + y + "px,0)";
        // 强制回流一次，让下面的过渡重新生效
        void dot.offsetWidth;
        dot.style.transition = "";
      } else {
        dot.style.transform = "translate3d(" + x + "px," + y + "px,0)";
      }
    }

    // 初始落在第一条上
    place(nodes[0], true);
    dot.classList.add("is-live");

    nodes.forEach(function (node, i) {
      node.addEventListener("pointerenter", function () {
        if (i === current) return;
        current = i;
        place(node, false);
      });
    });

    axis.addEventListener("pointerleave", function () {
      current = 0;
      place(nodes[0], false);
    });

    var rt;
    window.addEventListener("resize", function () {
      window.clearTimeout(rt);
      rt = window.setTimeout(function () {
        place(nodes[current] || nodes[0], true);
      }, 160);
    });
  })();

  /* ---------------- 卡片与侧栏交错入场 ---------------- */

  (function staggerReveal() {
    if (reduceMotion || !("IntersectionObserver" in window)) return;

    var targets = doc.querySelectorAll(".post-card, .widget");
    if (!targets.length) return;

    Array.prototype.forEach.call(targets, function (el, i) {
      el.style.animationDelay = Math.min(i * 45, 320) + "ms";
      el.addEventListener(
        "animationend",
        function () {
          el.style.animationDelay = "";
          el.style.animation = "";
        },
        { once: true }
      );
    });

    var obs = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-in");
            obs.unobserve(entry.target);
          }
        });
      },
      { rootMargin: "0px 0px -6% 0px", threshold: 0.05 }
    );

    Array.prototype.forEach.call(targets, function (el) {
      obs.observe(el);
    });
  })();

  /* ---------------- 滚动进场 ---------------- */

  /* 只有在脚本确实能接管时才打开「先隐藏再浮现」，
     否则内容保持可见 —— 脚本挂了页面也照常可读 */
  var canObserve = "IntersectionObserver" in window && !reduceMotion;

  if (canObserve) root.classList.add("motion");

  if (canObserve) {
    var beatObserver = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-in");
            beatObserver.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.18, rootMargin: "0px 0px -8% 0px" }
    );
    doc.querySelectorAll("[data-beat]").forEach(function (el) {
      beatObserver.observe(el);
    });

    var nodeObserver = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry, i) {
          if (entry.isIntersecting) {
            var el = entry.target;
            window.setTimeout(function () {
              el.classList.add("is-in");
            }, i * 45);
            nodeObserver.unobserve(el);
          }
        });
      },
      { threshold: 0.2, rootMargin: "0px 0px -6% 0px" }
    );
    doc.querySelectorAll("[data-axis] .node").forEach(function (el) {
      nodeObserver.observe(el);
    });
  } else {
    doc.querySelectorAll("[data-beat], [data-axis] .node").forEach(function (el) {
      el.classList.add("is-in");
    });
  }

  /* ---------------- 顶栏状态 ---------------- */

  var bar = doc.getElementById("bar");
  (function barState() {
    if (!bar) return;
    var ticking = false;
    var stuck = false;
    function update() {
      var y = window.scrollY || 0;
      if (!stuck && y > 12) { stuck = true; bar.classList.add("is-stuck"); }
      else if (stuck && y < 48) { stuck = false; bar.classList.remove("is-stuck"); }
      ticking = false;
    }
    window.addEventListener(
      "scroll",
      function () {
        if (!ticking) {
          ticking = true;
          window.requestAnimationFrame(update);
        }
      },
      { passive: true }
    );
    update();
  })();

  /* ---------------- 阅读进度 ---------------- */

  (function progress() {
    var line = doc.getElementById("progress");
    if (!line) return;
    var article = doc.querySelector(".prose-read");
    if (!article) return;

    var ticking = false;
    function update() {
      var rect = article.getBoundingClientRect();
      var total = rect.height - window.innerHeight * 0.5;
      var passed = -rect.top + window.innerHeight * 0.25;
      var pct = total > 0 ? (passed / total) * 100 : 0;
      line.style.transform = "scaleX(" + Math.min(1, Math.max(0, pct / 100)).toFixed(4) + ")";
      ticking = false;
    }

    window.addEventListener(
      "scroll",
      function () {
        if (!ticking) {
          ticking = true;
          window.requestAnimationFrame(update);
        }
      },
      { passive: true }
    );
    window.addEventListener("resize", update);
    update();
  })();

  /* ---------------- 目录高亮 ---------------- */

  (function tocHighlight() {
    var links = doc.querySelectorAll(".toc a[href^='#']");
    if (!links.length || !("IntersectionObserver" in window)) return;

    var map = {};
    links.forEach(function (link) {
      var id = decodeURIComponent(link.getAttribute("href").slice(1));
      if (!map[id]) map[id] = [];
      map[id].push(link);
    });

    var visible = new Map();
    var observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            visible.set(entry.target.id, entry.boundingClientRect.top);
          } else {
            visible.delete(entry.target.id);
          }
        });

        var best = null;
        var top = Infinity;
        visible.forEach(function (t, id) {
          if (t < top) {
            top = t;
            best = id;
          }
        });

        links.forEach(function (l) {
          l.classList.remove("is-on");
        });
        if (best && map[best]) {
          map[best].forEach(function (l) {
            l.classList.add("is-on");
          });
        }
      },
      { rootMargin: "-12% 0px -68% 0px", threshold: 0 }
    );

    Object.keys(map).forEach(function (id) {
      var target = doc.getElementById(id);
      if (target) observer.observe(target);
    });
  })();

  /* ---------------- 主题 ---------------- */

  var THEME_KEY = "theme";

  function applyTheme(mode) {
    var dark = mode === "dark";
    root.classList.toggle("dark", dark);
    root.classList.toggle("light", !dark);
    var meta = doc.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", dark ? "#08090a" : "#f6f2ea");
  }

  var themeBtn = doc.getElementById("theme-toggle");
  var pendingSwitch = false;

  if (themeBtn) {
    themeBtn.addEventListener("click", function (event) {
      var next = root.classList.contains("light") ? "dark" : "light";
      var commit = function () {
        applyTheme(next);
        themeBtn.setAttribute("aria-pressed", next === "dark" ? "true" : "false");
        try {
          localStorage.setItem(THEME_KEY, next);
        } catch (err) {}
      };

      var rect = themeBtn.getBoundingClientRect();
      var cx = rect.left + rect.width / 2 + (window.scrollX || 0);
      var cy = rect.top + rect.height / 2 + (window.scrollY || 0);

      if (reduceMotion) {
        commit();
        return;
      }

      /* 动画没播完：记下这次点击，等这一轮结束再执行。
         绝不在这里换色，否则圆还在扩、颜色已经翻回去，就是"闪白" */
      if (root.classList.contains("theme-wave")) {
        pendingSwitch = true;
        return;
      }

      root.style.background = getComputedStyle(body).backgroundColor;
      root.style.setProperty("--wave-x", Math.round(cx) + "px");
      root.style.setProperty("--wave-y", Math.round(cy) + "px");
      root.style.setProperty("--wave-r", "0px");

      root.classList.add("theme-wave");
      void root.offsetWidth;

      body.style.transition = "none";
      commit();
      void body.offsetWidth;
      body.style.transition = "";

      root.style.setProperty("--wave-r", "230vmax");

      window.setTimeout(function () {
        root.classList.remove("theme-wave");
        root.style.background = "";
        root.style.removeProperty("--wave-r");

        if (pendingSwitch) {
          pendingSwitch = false;
          themeBtn.click();
        }
      }, 760);
    });
  }

  /* ---------------- 分段控件 ---------------- */

  doc.querySelectorAll(".switch-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var key = btn.getAttribute("data-pane");
      doc.querySelectorAll(".switch-btn").forEach(function (other) {
        var on = other === btn;
        other.classList.toggle("is-on", on);
        other.setAttribute("aria-selected", on ? "true" : "false");
      });
      doc.querySelectorAll(".pane").forEach(function (pane) {
        pane.hidden = pane.id !== "pane-" + key;
      });
    });
  });


  /* ---------------- 回到顶部 ---------------- */

  (function toTop() {
    var btn = doc.getElementById("to-top");
    var ring = doc.getElementById("tt-ring");
    if (!btn) return;

    var CIRC = 2 * Math.PI * 19; /* 半径 19 的周长 */
    var ticking = false;

    function update() {
      var y = window.scrollY || 0;
      var docH = doc.documentElement.scrollHeight - window.innerHeight;
      var p = docH > 0 ? Math.min(1, y / docH) : 0;

      if (ring) {
        ring.style.strokeDashoffset = String(CIRC * (1 - p));
      }
      btn.classList.toggle("is-shown", y > 420);
      ticking = false;
    }

    window.addEventListener(
      "scroll",
      function () {
        if (!ticking) {
          ticking = true;
          window.requestAnimationFrame(update);
        }
      },
      { passive: true }
    );
    window.addEventListener("resize", update);
    update();

    btn.addEventListener("click", function () {
      window.scrollTo({
        top: 0,
        behavior: reduceMotion ? "auto" : "smooth"
      });
    });
  })();

  /* ---------------- 代码块复制 ---------------- */

  (function copyCode() {
    var pres = doc.querySelectorAll(".prose pre");
    if (!pres.length) return;

    Array.prototype.forEach.call(pres, function (pre) {
      var code = pre.querySelector("code") || pre;
      var btn = doc.createElement("button");
      btn.type = "button";
      btn.className = "copy-btn";
      btn.textContent = "复制";

      btn.addEventListener("click", function (event) {
        event.stopPropagation();
        var text = code.innerText || code.textContent || "";

        var done = function () {
          btn.textContent = "已复制";
          btn.classList.add("is-done");
          window.setTimeout(function () {
            btn.textContent = "复制";
            btn.classList.remove("is-done");
          }, 1500);
        };

        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(done, function () {
            btn.textContent = "失败";
          });
        } else {
          /* 老浏览器兜底 */
          var area = doc.createElement("textarea");
          area.value = text;
          area.style.position = "fixed";
          area.style.opacity = "0";
          body.appendChild(area);
          area.select();
          try {
            doc.execCommand("copy");
            done();
          } catch (err) {
            btn.textContent = "失败";
          }
          body.removeChild(area);
        }
      });

      pre.appendChild(btn);
    });
  })();

  /* ---------------- 手机抽屉 ---------------- */

  (function drawer() {
    var panel = doc.getElementById("drawer");
    var openBtn = doc.getElementById("menu-open");
    var closeBtn = doc.getElementById("menu-close");
    if (!panel || !openBtn) return;

    function open() {
      panel.hidden = false;
      openBtn.setAttribute("aria-expanded", "true");
      body.style.overflow = "hidden";
      /* 焦点给面板本身，别给第一个链接 —— 那会在"首页"外面套一个大框 */
      panel.setAttribute("tabindex", "-1");
      panel.focus({ preventScroll: true });
    }

    function close() {
      panel.hidden = true;
      openBtn.setAttribute("aria-expanded", "false");
      body.style.overflow = "";
      openBtn.focus({ preventScroll: true });
    }

    openBtn.addEventListener("click", open);
    if (closeBtn) closeBtn.addEventListener("click", close);

    panel.addEventListener("click", function (event) {
      if (event.target === panel) close();
    });

    doc.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && !panel.hidden) close();
    });

    window.matchMedia("(min-width: 721px)").addEventListener("change", function (e) {
      if (e.matches && !panel.hidden) close();
    });
  })();

  /* ---------------- 搜索 ---------------- */

  (function search() {
    var layer = doc.getElementById("search-modal");
    var input = doc.getElementById("search-input");
    var hits = doc.getElementById("search-results");
    var openBtn = doc.getElementById("search-open");
    if (!layer || !input || !hits) return;

    var index = null;
    var items = [];
    var active = -1;

    function esc(text) {
      return String(text).replace(/[&<>"']/g, function (c) {
        return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
      });
    }

    function hue(seed) {
      var n = 0;
      for (var i = 0; i < seed.length; i++) n = (n * 31 + seed.charCodeAt(i)) % 360;
      return n;
    }

    function load() {
      if (index) return Promise.resolve(index);
      return fetch(siteRoot + "search-index.json")
        .then(function (r) {
          return r.ok ? r.json() : [];
        })
        .then(function (data) {
          index = Array.isArray(data) ? data : [];
          return index;
        })
        .catch(function () {
          index = [];
          return index;
        });
    }

    function render(list, query) {
      items = list;
      active = list.length ? 0 : -1;
      if (!list.length) {
        hits.innerHTML = query
          ? '<p class="hit-none">没找到「' + esc(query) + "」</p>"
          : "";
        return;
      }
      hits.innerHTML = list
        .map(function (item, i) {
          var h = hue(item.slug || item.title);
          return (
            '<a class="hit' + (i === 0 ? " is-on" : "") + '" href="' + siteRoot + esc(item.url) + '">' +
            '<span class="hit-dot" style="background:hsl(' + h + ' 62% 58%)"></span>' +
            '<span class="hit-body">' +
            '<span class="hit-title">' + esc(item.title) + "</span>" +
            '<span class="hit-meta">' + esc(item.date + " · " + item.category) + "</span>" +
            "</span></a>"
          );
        })
        .join("");
    }

    function run(query) {
      var q = query.trim().toLowerCase();
      if (!q) {
        render([], "");
        return;
      }
      load().then(function (list) {
        var found = list
          .filter(function (item) {
            var hay = [item.title, item.summary, item.category]
              .concat(item.tags || [])
              .join(" ")
              .toLowerCase();
            return hay.indexOf(q) !== -1;
          })
          .slice(0, 10);
        render(found, query);
      });
    }

    function open() {
      layer.hidden = false;
      body.style.overflow = "hidden";
      load().then(function () {
        input.value = "";
        input.focus();
        render([], "");
      });
    }

    function close() {
      layer.hidden = true;
      body.style.overflow = "";
    }

    if (openBtn) openBtn.addEventListener("click", open);
    doc.querySelectorAll("[data-search-close]").forEach(function (el) {
      el.addEventListener("click", close);
    });

    input.addEventListener("input", function () {
      run(input.value);
    });

    input.addEventListener("keydown", function (event) {
      if (!items.length) return;
      if (event.key === "ArrowDown" || event.key === "ArrowUp") {
        event.preventDefault();
        var delta = event.key === "ArrowDown" ? 1 : -1;
        active = (active + delta + items.length) % items.length;
        Array.prototype.forEach.call(hits.querySelectorAll(".hit"), function (row, i) {
          row.classList.toggle("is-on", i === active);
          if (i === active) row.scrollIntoView({ block: "nearest" });
        });
      } else if (event.key === "Enter" && items[active]) {
        event.preventDefault();
        window.location.href = siteRoot + items[active].url;
      }
    });

    doc.addEventListener("keydown", function (event) {
      var meta = event.metaKey || event.ctrlKey;
      if (meta && event.key.toLowerCase() === "k") {
        event.preventDefault();
        if (layer.hidden) open();
        else close();
      } else if (event.key === "Escape" && !layer.hidden) {
        close();
      }
    });
  })();
})();
