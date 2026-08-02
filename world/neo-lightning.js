/* Lightning-speed data particle overlay for the Neo Governance scroll world. */
(function (global) {
  function mount(canvas) {
    if (!canvas) return;
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduce) {
      canvas.style.display = 'none';
      return;
    }
    const ctx = canvas.getContext('2d');
    let w = 0;
    let h = 0;
    const packets = [];
    const agents = [];

    function resize() {
      w = canvas.width = window.innerWidth * devicePixelRatio;
      h = canvas.height = window.innerHeight * devicePixelRatio;
      canvas.style.width = `${window.innerWidth}px`;
      canvas.style.height = `${window.innerHeight}px`;
    }

    function spawn() {
      while (packets.length < 70) {
        packets.push({
          x: Math.random() * w,
          y: Math.random() * h,
          vx: (2.5 + Math.random() * 7) * devicePixelRatio,
          vy: (Math.random() - 0.5) * 1.4 * devicePixelRatio,
          len: (8 + Math.random() * 28) * devicePixelRatio,
          a: 0.15 + Math.random() * 0.55,
          hue: Math.random() > 0.72 ? 72 : 168,
        });
      }
      while (agents.length < 5) {
        agents.push({
          x: Math.random() * w,
          y: Math.random() * h,
          tx: Math.random() * w,
          ty: Math.random() * h,
          r: (3 + Math.random() * 4) * devicePixelRatio,
        });
      }
    }

    function tick() {
      ctx.clearRect(0, 0, w, h);
      const scroll = window.scrollY || 0;
      const boost = 1 + Math.min(2.2, scroll / (window.innerHeight * 4));

      for (const p of packets) {
        p.x += p.vx * boost;
        p.y += p.vy;
        if (p.x > w + 40) {
          p.x = -40;
          p.y = Math.random() * h;
        }
        ctx.strokeStyle = `hsla(${p.hue}, 90%, 65%, ${p.a})`;
        ctx.lineWidth = Math.max(1, 1.2 * devicePixelRatio);
        ctx.beginPath();
        ctx.moveTo(p.x, p.y);
        ctx.lineTo(p.x - p.len, p.y - p.vy * 2);
        ctx.stroke();
      }

      for (const a of agents) {
        a.x += (a.tx - a.x) * 0.02;
        a.y += (a.ty - a.y) * 0.02;
        if (Math.hypot(a.tx - a.x, a.ty - a.y) < 12) {
          a.tx = Math.random() * w;
          a.ty = Math.random() * h;
        }
        ctx.fillStyle = 'rgba(216, 255, 62, 0.75)';
        ctx.beginPath();
        ctx.arc(a.x, a.y, a.r, 0, Math.PI * 2);
        ctx.fill();
        // weave links between nearby agents
        for (const b of agents) {
          const d = Math.hypot(a.x - b.x, a.y - b.y);
          if (d > 0 && d < 180 * devicePixelRatio) {
            ctx.strokeStyle = `rgba(45, 212, 191, ${0.18 * (1 - d / (180 * devicePixelRatio))})`;
            ctx.beginPath();
            ctx.moveTo(a.x, a.y);
            ctx.lineTo(b.x, b.y);
            ctx.stroke();
          }
        }
      }

      requestAnimationFrame(tick);
    }

    resize();
    spawn();
    window.addEventListener('resize', () => {
      resize();
      packets.length = 0;
      agents.length = 0;
      spawn();
    });
    requestAnimationFrame(tick);
  }

  global.NeoLightning = { mount };
})(window);
