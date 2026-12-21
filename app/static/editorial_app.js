(() => {
  // 1. Subtle 2.5D Mouse Parallax on each page's Renaissance oil painting backdrop
  const pageBg = document.querySelector(".page-bg");
  if (pageBg) {
    let tx = 0, ty = 0, cx = 0, cy = 0;
    window.addEventListener("mousemove", (e) => {
      tx = (e.clientX / window.innerWidth - 0.5) * 2;
      ty = (e.clientY / window.innerHeight - 0.5) * 2;
    });
    function tickBg() {
      cx += (tx - cx) * 0.05;
      cy += (ty - cy) * 0.05;
      pageBg.style.transform = `translate3d(${-cx * 12}px, ${-cy * 9}px, 0) scale(1.055)`;
      requestAnimationFrame(tickBg);
    }
    requestAnimationFrame(tickBg);
  }

  // 2. Staggered reveal on page enter + scroll
  const reveals = document.querySelectorAll(".reveal");
  reveals.forEach((el, idx) => {
    const customDelay = el.getAttribute("data-delay");
    const ms = customDelay !== null ? Number(customDelay) : Math.min(idx * 65, 420);
    el.style.transitionDelay = `${ms}ms`;
  });

  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            io.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.06 }
    );
    reveals.forEach((el) => io.observe(el));
  } else {
    reveals.forEach((el) => el.classList.add("is-visible"));
  }

  // 3. Animate width bars & radial gauges smoothly after enter
  requestAnimationFrame(() => {
    setTimeout(() => {
      document.querySelectorAll(".progress-fill[data-width]").forEach((bar) => {
        bar.style.width = `${bar.getAttribute("data-width")}%`;
      });

      document.querySelectorAll(".v4-bar-pillar[data-height]").forEach((col) => {
        col.style.height = `${col.getAttribute("data-height")}%`;
      });

      document.querySelectorAll(".ring-fg[data-pct]").forEach((circle) => {
        const pct = Math.min(Math.max(parseFloat(circle.getAttribute("data-pct")) || 0, 0), 100);
        const r = parseFloat(circle.getAttribute("r")) || 48;
        const circ = 2 * Math.PI * r;
        circle.style.strokeDasharray = `${circ}`;
        circle.style.strokeDashoffset = `${circ * (1 - pct / 100)}`;
      });
    }, 180);
  });

  // 4. Smooth KPI count-up for elements with data-count
  document.querySelectorAll("[data-count]").forEach((el) => {
    const target = parseFloat(el.getAttribute("data-count"));
    if (Number.isNaN(target)) return;
    const prefix = el.getAttribute("data-prefix") || "";
    const suffix = el.getAttribute("data-suffix") || "";
    const decimals = parseInt(el.getAttribute("data-decimals") || "0", 10);
    const duration = 700;
    const start = performance.now();

    function step(now) {
      const p = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - p, 3);
      const val = target * eased;
      el.textContent =
        prefix +
        val.toLocaleString("es-CO", {
          minimumFractionDigits: decimals,
          maximumFractionDigits: decimals,
        }) +
        suffix;
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  });

  // 5. Silky navigation transition between views (fallback when View Transitions API isn't active)
  const supportsViewTransitions = "startViewTransition" in document;
  if (!supportsViewTransitions) {
    document.querySelectorAll("a[href]").forEach((link) => {
      const href = link.getAttribute("href");
      if (!href || href.startsWith("#") || href.startsWith("http") || link.target === "_blank") {
        return;
      }
      link.addEventListener("click", (e) => {
        if (e.metaKey || e.ctrlKey || e.shiftKey) return;
        e.preventDefault();
        document.body.classList.add("is-leaving");
        setTimeout(() => {
          window.location.href = href;
        }, 190);
      });
    });
  }
})();
