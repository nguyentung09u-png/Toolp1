(function () {
  const canvas = document.getElementById('fx');
  const ctx = canvas.getContext('2d');
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  let W = 0, H = 0, DPR = 1;
  let particles = [];
  let last = performance.now();
  let rafId = null;

  /* -------- glow sprite factory -------- */
  function makeSprite(core, mid, edge) {
    const S = 64;
    const c = document.createElement('canvas');
    c.width = c.height = S;
    const x = c.getContext('2d');
    const g = x.createRadialGradient(S / 2, S / 2, 0, S / 2, S / 2, S / 2);
    g.addColorStop(0.00, 'rgba(255,255,255,0.96)');
    g.addColorStop(0.16, core);
    g.addColorStop(0.52, mid);
    g.addColorStop(1.00, edge);
    x.fillStyle = g;
    x.fillRect(0, 0, S, S);
    return c;
  }

  const SPRITES = {
    cyan: makeSprite('rgba(228,228,231,0.82)', 'rgba(161,161,170,0.22)', 'rgba(161,161,170,0)'),
    violet: makeSprite('rgba(148,163,184,0.80)', 'rgba(100,116,139,0.22)', 'rgba(100,116,139,0)'),
    ice: makeSprite('rgba(250,250,249,0.88)', 'rgba(214,211,209,0.20)', 'rgba(214,211,209,0)')
  };

  function buildParticles() {
    const count = Math.max(42, Math.min(130, Math.round((W * H) / 16000)));
    particles = [];
    for (let i = 0; i < count; i++) {
      const r = Math.random();
      const sprite = r < 0.55 ? SPRITES.cyan : (r < 0.85 ? SPRITES.violet : SPRITES.ice);
      particles.push({
        x: Math.random(),
        y: Math.random(),
        r: 0.55 + Math.random() * 1.55,
        speed: 0.006 + Math.random() * 0.018,
        phase: Math.random() * Math.PI * 2,
        sway: 6 + Math.random() * 16,
        alpha: 0.22 + Math.random() * 0.55,
        sp: sprite
      });
    }
  }

  function resize() {
    DPR = Math.min(window.devicePixelRatio || 1, 2);
    W = canvas.clientWidth || window.innerWidth;
    H = canvas.clientHeight || window.innerHeight;
    canvas.width = Math.round(W * DPR);
    canvas.height = Math.round(H * DPR);
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
    buildParticles();
  }

  function frame(now) {
    const dt = Math.min((now - last) / 1000, 0.05);
    last = now;
    const t = now / 1000;

    ctx.clearRect(0, 0, W, H);
    ctx.globalCompositeOperation = 'lighter';

    for (let i = 0; i < particles.length; i++) {
      const p = particles[i];

      p.y -= p.speed * dt;
      if (p.y < -0.07) {
        p.y = 1.07;
        p.x = Math.random();
      }

      const px = p.x * W + Math.sin(t * 0.55 + p.phase) * p.sway;
      const py = p.y * H;
      const d = p.r * 7;

      const flick = 0.55 + 0.45 * Math.sin(t * 1.15 + p.phase);
      ctx.globalAlpha = p.alpha * flick;

      ctx.drawImage(p.sp, px - d / 2, py - d / 2, d, d);
    }

    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';

    rafId = requestAnimationFrame(frame);
  }

  function start() {
    if (rafId !== null) cancelAnimationFrame(rafId);
    last = performance.now();
    rafId = requestAnimationFrame(frame);
  }

  let resizeTimer = null;
  window.addEventListener('resize', function () {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(function () {
      resize();
    }, 150);
  });

  window.addEventListener('orientationchange', function () {
    setTimeout(resize, 220);
  });

  document.addEventListener('visibilitychange', function () {
    if (document.hidden) {
      if (rafId !== null) { cancelAnimationFrame(rafId); rafId = null; }
    } else {
      start();
    }
  });

  resize();
  start();
})();
