(function () {
  const flakes = document.getElementById('flakes');
  if (!flakes) return;

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) return;

  const frag = document.createDocumentFragment();
  const COUNT = 36;
  const palette = [
    { bg: 'rgba(253, 224, 71, 0.90)', shadow: '0 0 9px rgba(217, 119, 6, 0.78)' },
    { bg: 'rgba(167, 243, 208, 0.88)', shadow: '0 0 9px rgba(16, 185, 129, 0.74)' },
    { bg: 'rgba(255, 253, 245, 0.94)', shadow: '0 0 7px rgba(251, 191, 36, 0.62)' }
  ];

  for (let i = 0; i < COUNT; i++) {
    const s = document.createElement('span');
    const isDiamond = i % 3 === 0;
    const size = (1.7 + Math.random() * 2.1).toFixed(1);
    const dur = 11 + Math.random() * 12;

    const sx = -15 + Math.random() * 95;
    const sy = 104 + Math.random() * 10;
    const ex = sx + 28 + Math.random() * 22;
    const ey = -10 - Math.random() * 8;
    const tone = palette[i % palette.length];

    s.style.left = '0';
    s.style.top = '0';
    s.style.width = size + 'px';
    s.style.height = size + 'px';
    s.style.borderRadius = isDiamond ? '1px' : '50%';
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
