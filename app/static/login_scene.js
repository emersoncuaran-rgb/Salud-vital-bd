(() => {
  // 1. 2.5D Mouse-Driven Depth Parallax (lerped at 60fps)
  const bgLayer = document.querySelector(".bg-layer");
  const leftSubject = document.querySelector(".subject-left");
  const rightSubject = document.querySelector(".subject-right");
  const prop3d = document.querySelector(".prop-3d-layer");
  const frame = document.querySelector(".editorial-frame");

  let targetX = 0;
  let targetY = 0;
  let currentX = 0;
  let currentY = 0;

  window.addEventListener("mousemove", (e) => {
    targetX = (e.clientX / window.innerWidth - 0.5) * 2;
    targetY = (e.clientY / window.innerHeight - 0.5) * 2;
  });

  window.addEventListener("mouseleave", () => {
    targetX = 0;
    targetY = 0;
  });

  function animateParallax() {
    currentX += (targetX - currentX) * 0.065;
    currentY += (targetY - currentY) * 0.065;

    if (bgLayer) {
      bgLayer.style.transform = `translate3d(${-currentX * 14}px, ${-currentY * 10}px, 0) scale(1.06)`;
    }
    if (leftSubject) {
      leftSubject.style.transform = `translate3d(${currentX * 26}px, ${currentY * 18}px, 0) rotateY(${currentX * 4}deg) rotateX(${-currentY * 3}deg)`;
    }
    if (rightSubject) {
      rightSubject.style.transform = `translate3d(${currentX * 30}px, ${currentY * 20}px, 0) rotateY(${currentX * 4.5}deg) rotateX(${-currentY * 3}deg)`;
    }
    if (prop3d) {
      prop3d.style.transform = `translate3d(${currentX * 42}px, ${currentY * 28}px, 0)`;
    }
    if (frame) {
      frame.style.transform = `translate3d(${currentX * 6}px, ${currentY * 5}px, 0)`;
    }

    requestAnimationFrame(animateParallax);
  }
  requestAnimationFrame(animateParallax);

  // 2. Role Index Selector -> smooth prefill for login demo
  const roleItems = document.querySelectorAll(".role-item");
  const userInput = document.getElementById("usuario");
  const passInput = document.getElementById("clave");

  roleItems.forEach((item) => {
    item.addEventListener("click", () => {
      roleItems.forEach((el) => el.classList.remove("is-selected"));
      item.classList.add("is-selected");
      const userVal = item.getAttribute("data-user");
      if (userInput && userVal) {
        userInput.value = userVal;
      }
      if (passInput && !passInput.value) {
        passInput.focus();
      }
    });
  });

  const quickBtn = document.getElementById("focus-login");
  if (quickBtn && userInput) {
    quickBtn.addEventListener("click", () => userInput.focus());
  }

  // 3. Ambient Floating Dust & Luminous Pollen Motes
  const pCanvas = document.getElementById("particles-canvas");
  if (pCanvas) {
    const pCtx = pCanvas.getContext("2d");
    let pw = 0;
    let ph = 0;

    function resizeParticles() {
      pw = pCanvas.width = window.innerWidth;
      ph = pCanvas.height = window.innerHeight;
    }
    resizeParticles();
    window.addEventListener("resize", resizeParticles);

    const motes = Array.from({ length: 42 }, (_, i) => ({
      x: Math.random() * pw,
      y: Math.random() * ph,
      r: Math.random() * 1.9 + 0.6,
      vx: (Math.random() - 0.5) * 0.25,
      vy: -(Math.random() * 0.35 + 0.12),
      alpha: Math.random() * 0.45 + 0.18,
      emerald: i % 4 === 0,
      phase: Math.random() * Math.PI * 2,
    }));

    function drawParticles(t) {
      pCtx.clearRect(0, 0, pw, ph);
      for (const m of motes) {
        m.x += m.vx + Math.sin(t * 0.0007 + m.phase) * 0.15;
        m.y += m.vy;
        if (m.y < -10) {
          m.y = ph + 10;
          m.x = Math.random() * pw;
        }
        if (m.x < -10) m.x = pw + 10;
        if (m.x > pw + 10) m.x = -10;

        const twinkle = 0.65 + 0.35 * Math.sin(t * 0.002 + m.phase);
        pCtx.beginPath();
        pCtx.arc(m.x, m.y, m.r, 0, Math.PI * 2);
        pCtx.fillStyle = m.emerald
          ? `rgba(0, 229, 160, ${(m.alpha * twinkle).toFixed(3)})`
          : `rgba(255, 245, 224, ${(m.alpha * twinkle).toFixed(3)})`;
        pCtx.fill();
      }
      requestAnimationFrame(drawParticles);
    }
    requestAnimationFrame(drawParticles);
  }

  // 4. Real-Time 3D Rotating Clinical Glass Cross + Renaissance Astrolabe Rings
  const eCanvas = document.getElementById("emblem-3d");
  if (eCanvas) {
    const ctx = eCanvas.getContext("2d");
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const size = 240;
    eCanvas.width = size * dpr;
    eCanvas.height = size * dpr;
    ctx.scale(dpr, dpr);

    // 3D Cross Prism Geometry (2 intersecting cuboids)
    function makeBox(w, h, d) {
      const hw = w / 2, hh = h / 2, hd = d / 2;
      const verts = [
        [-hw, -hh, -hd], [hw, -hh, -hd], [hw, hh, -hd], [-hw, hh, -hd],
        [-hw, -hh, hd],  [hw, -hh, hd],  [hw, hh, hd],  [-hw, hh, hd],
      ];
      const faces = [
        [0, 1, 2, 3], [4, 5, 6, 7],
        [0, 1, 5, 4], [2, 3, 7, 6],
        [1, 2, 6, 5], [0, 3, 7, 4],
      ];
      return { verts, faces };
    }

    const bars = [makeBox(26, 86, 22), makeBox(86, 26, 22)];

    function rot3d([x, y, z], ax, ay, az) {
      let y1 = y * Math.cos(ax) - z * Math.sin(ax);
      let z1 = y * Math.sin(ax) + z * Math.cos(ax);
      let x2 = x * Math.cos(ay) + z1 * Math.sin(ay);
      let z2 = -x * Math.sin(ay) + z1 * Math.cos(ay);
      let x3 = x2 * Math.cos(az) - y1 * Math.sin(az);
      let y3 = x2 * Math.sin(az) + y1 * Math.cos(az);
      return [x3, y3, z2];
    }

    function project([x, y, z]) {
      const fov = 320;
      const scale = fov / (fov + z + 110);
      return [size / 2 + x * scale, size / 2 + y * scale, z, scale];
    }

    function drawRing(radius, ax, ay, az, color, lineWidth) {
      const steps = 64;
      ctx.beginPath();
      for (let i = 0; i <= steps; i++) {
        const theta = (i / steps) * Math.PI * 2;
        const p = rot3d([Math.cos(theta) * radius, Math.sin(theta) * radius, 0], ax, ay, az);
        const [px, py] = project(p);
        if (i === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }
      ctx.strokeStyle = color;
      ctx.lineWidth = lineWidth;
      ctx.stroke();
    }

    function draw3dEmblem(t) {
      ctx.clearRect(0, 0, size, size);
      const ax = 0.42 + Math.sin(t * 0.0008) * 0.18 + currentY * 0.35;
      const ay = t * 0.00075 + currentX * 0.55;
      const az = -0.28 + Math.cos(t * 0.0006) * 0.08;

      // Soft ambient emerald halo behind prism
      const glow = ctx.createRadialGradient(size / 2, size / 2, 10, size / 2, size / 2, 92);
      glow.addColorStop(0, "rgba(0, 229, 160, 0.28)");
      glow.addColorStop(1, "rgba(0, 229, 160, 0)");
      ctx.fillStyle = glow;
      ctx.fillRect(0, 0, size, size);

      // Outer Renaissance golden-brass orbital rings
      drawRing(82, ax + 0.55, ay * 0.7, az, "rgba(243, 221, 174, 0.55)", 1.3);
      drawRing(68, -ax * 0.8, ay * 1.15, az + 0.6, "rgba(0, 229, 160, 0.5)", 1.1);

      // Collect and depth-sort all prism faces
      const polys = [];
      for (const bar of bars) {
        const transformed = bar.verts.map((v) => rot3d(v, ax, ay, az));
        for (const f of bar.faces) {
          const pts = f.map((idx) => transformed[idx]);
          const avgZ = pts.reduce((acc, p) => acc + p[2], 0) / 4;
          // Simple directional light dot product
          const u = [pts[1][0] - pts[0][0], pts[1][1] - pts[0][1], pts[1][2] - pts[0][2]];
          const v = [pts[2][0] - pts[0][0], pts[2][1] - pts[0][1], pts[2][2] - pts[0][2]];
          const nx = u[1] * v[2] - u[2] * v[1];
          const ny = u[2] * v[0] - u[0] * v[2];
          const nz = u[0] * v[1] - u[1] * v[0];
          const len = Math.hypot(nx, ny, nz) || 1;
          const light = Math.abs((nx * -0.35 + ny * -0.55 + nz * 0.75) / len);
          polys.push({ pts: pts.map(project), avgZ, light });
        }
      }

      polys.sort((a, b) => b.avgZ - a.avgZ);

      for (const poly of polys) {
        ctx.beginPath();
        poly.pts.forEach(([px, py], i) => {
          if (i === 0) ctx.moveTo(px, py);
          else ctx.lineTo(px, py);
        });
        ctx.closePath();

        const g = Math.round(165 + poly.light * 78);
        const b = Math.round(125 + poly.light * 55);
        const r = Math.round(8 + poly.light * 55);
        ctx.fillStyle = `rgba(${r}, ${g}, ${b}, 0.76)`;
        ctx.fill();
        ctx.strokeStyle = "rgba(230, 255, 246, 0.65)";
        ctx.lineWidth = 1;
        ctx.stroke();
      }

      requestAnimationFrame(draw3dEmblem);
    }
    requestAnimationFrame(draw3dEmblem);
  }
})();
