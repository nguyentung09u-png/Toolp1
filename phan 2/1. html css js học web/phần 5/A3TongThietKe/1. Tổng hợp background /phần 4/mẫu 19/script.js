(function () {
  const flakes = document.getElementById('flakes');
  if (!flakes) return;

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) return;

  const frag = document.createDocumentFragment();
  const COUNT = 40;
  const palette = [
    { bg: 'rgba(199, 210, 254, 0.90)', shadow: '0 0 9px rgba(99, 102, 241, 0.78)' },
    { bg: 'rgba(253, 224, 71, 0.88)', shadow: '0 0 9px rgba(245, 158, 11, 0.74)' },
    { bg: 'rgba(248, 250, 252, 0.94)', shadow: '0 0 7px rgba(129, 140, 248, 0.62)' }
  ];

  for (let i = 0; i < COUNT; i++) {
    const s = document.createElement('span');
    const isStreak = i % 3 === 0;
    const h = (1.5 + Math.random() * 1.6).toFixed(1);
    const w = isStreak ? (6.5 + Math.random() * 7.5).toFixed(1) : h;
    const dur = 10 + Math.random() * 11;

    const sx = -10 + Math.random() * 120;
    const sy = 106 + Math.random() * 10;
    const ex = sx - (30 + Math.random() * 22);
    const ey = -10 - Math.random() * 8;
    const tone = palette[i % palette.length];

    s.style.left = '0';
    s.style.top = '0';
    s.style.width = w + 'px';
    s.style.height = h + 'px';
    s.style.borderRadius = isStreak ? '999px' : '50%';
    s.style.background = tone.bg;
    s.style.boxShadow = tone.shadow;
    s.style.setProperty('--sx', sx.toFixed(2) + 'vw');
    s.style.setProperty('--sy', sy.toFixed(2) + 'vh');
    s.style.setProperty('--ex', ex.toFixed(2) + 'vw');
    s.style.setProperty('--ey', ey.toFixed(2) + 'vh');
    s.style.animationDuration = dur.toFixed(2) + 's';
    s.style.animationDelay = '-' + (Math.random() * dur).toFixed(2) + 's';
    s.style.opacity = (0.45 + Math.random() * 0.5).toFixed(2);

    frag.appendChild(s);
  }

  flakes.appendChild(frag);
})();
