(function () {
  const flakes = document.getElementById('flakes');
  if (!flakes) return;

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) return;

  const frag = document.createDocumentFragment();
  const COUNT = 36;
  const palette = [
    { bg: 'rgba(233, 213, 255, 0.90)', shadow: '0 0 9px rgba(168, 85, 247, 0.78)' },
    { bg: 'rgba(226, 232, 240, 0.88)', shadow: '0 0 9px rgba(148, 163, 184, 0.72)' },
    { bg: 'rgba(248, 250, 252, 0.94)', shadow: '0 0 7px rgba(192, 132, 252, 0.62)' }
  ];

  for (let i = 0; i < COUNT; i++) {
    const s = document.createElement('span');
    const size = (1.6 + Math.random() * 2.2).toFixed(1);
    const dur = 10 + Math.random() * 11;

    const angle = (i / COUNT) * Math.PI * 2 + (Math.random() - 0.5) * 0.25;
    const outerR = 54 + Math.random() * 18;
    const innerR = 3 + Math.random() * 8;
    const sx = 50 + Math.cos(angle) * outerR;
    const sy = 50 + Math.sin(angle) * outerR;
    const ex = 50 + Math.cos(angle + 0.18) * innerR;
    const ey = 50 + Math.sin(angle + 0.18) * innerR;
    const tone = palette[i % palette.length];

    s.style.left = '0';
    s.style.top = '0';
    s.style.width = size + 'px';
    s.style.height = size + 'px';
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
