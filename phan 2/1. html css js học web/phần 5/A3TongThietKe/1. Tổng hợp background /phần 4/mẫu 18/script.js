(function () {
  const flakes = document.getElementById('flakes');
  if (!flakes) return;

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) return;

  const frag = document.createDocumentFragment();
  const COUNT = 42;
  const palette = [
    { bg: 'rgba(253, 164, 175, 0.90)', shadow: '0 0 9px rgba(225, 29, 72, 0.80)' },
    { bg: 'rgba(226, 232, 240, 0.90)', shadow: '0 0 9px rgba(148, 163, 184, 0.74)' },
    { bg: 'rgba(255, 255, 255, 0.95)', shadow: '0 0 7px rgba(244, 63, 94, 0.62)' }
  ];

  for (let i = 0; i < COUNT; i++) {
    const s = document.createElement('span');
    const isDiamond = i % 3 === 0;
    const size = (1.6 + Math.random() * 2.2).toFixed(1);
    const dur = 11 + Math.random() * 11;

    const a1 = (i / COUNT) * Math.PI * 2;
    const a2 = a1 + Math.PI * 0.45;
    const a3 = a1 + Math.PI * 0.9;
    const rx = 14 + Math.random() * 36;
    const ry = 10 + Math.random() * 32;
    const tone = palette[i % palette.length];

    s.style.left = '0';
    s.style.top = '0';
    s.style.width = size + 'px';
    s.style.height = size + 'px';
    s.style.borderRadius = isDiamond ? '1px' : '50%';
    s.style.background = tone.bg;
    s.style.boxShadow = tone.shadow;
    s.style.setProperty('--x1', (50 + Math.cos(a1) * rx).toFixed(2) + 'vw');
    s.style.setProperty('--y1', (50 + Math.sin(a1) * ry).toFixed(2) + 'vh');
    s.style.setProperty('--x2', (50 + Math.cos(a2) * rx).toFixed(2) + 'vw');
    s.style.setProperty('--y2', (50 + Math.sin(a2) * ry).toFixed(2) + 'vh');
    s.style.setProperty('--x3', (50 + Math.cos(a3) * rx).toFixed(2) + 'vw');
    s.style.setProperty('--y3', (50 + Math.sin(a3) * ry).toFixed(2) + 'vh');
    s.style.animationDuration = dur.toFixed(2) + 's';
    s.style.animationDelay = '-' + (Math.random() * dur).toFixed(2) + 's';
    s.style.opacity = (0.45 + Math.random() * 0.5).toFixed(2);

    frag.appendChild(s);
  }

  flakes.appendChild(frag);
})();
