(function () {
  const flakes = document.getElementById('flakes');
  if (!flakes) return;

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) return;

  const frag = document.createDocumentFragment();
  const COUNT = 38;
  const palette = [
    { bg: 'rgba(252, 165, 165, 0.90)', shadow: '0 0 9px rgba(220, 38, 38, 0.80)' },
    { bg: 'rgba(253, 224, 71, 0.88)', shadow: '0 0 9px rgba(245, 158, 11, 0.74)' },
    { bg: 'rgba(255, 251, 235, 0.95)', shadow: '0 0 7px rgba(251, 191, 36, 0.64)' }
  ];

  for (let i = 0; i < COUNT; i++) {
    const s = document.createElement('span');
    const isVerticalSpark = i % 4 === 0;
    const w = (1.6 + Math.random() * 1.8).toFixed(1);
    const h = isVerticalSpark ? (5 + Math.random() * 6).toFixed(1) : w;
    const dur = 10 + Math.random() * 11;

    const sx = 12 + Math.random() * 76;
    const helix = (i % 2 === 0 ? 1 : -1) * (10 + Math.random() * 14);
    const mx = Math.min(96, Math.max(4, sx + helix));
    const ex = Math.min(96, Math.max(4, sx - helix * 0.85));
    const tone = palette[i % palette.length];

    s.style.left = '0';
    s.style.top = '0';
    s.style.width = w + 'px';
    s.style.height = h + 'px';
    s.style.background = tone.bg;
    s.style.boxShadow = tone.shadow;
    s.style.setProperty('--sx', sx.toFixed(2) + 'vw');
    s.style.setProperty('--mx', mx.toFixed(2) + 'vw');
    s.style.setProperty('--ex', ex.toFixed(2) + 'vw');
    s.style.animationDuration = dur.toFixed(2) + 's';
    s.style.animationDelay = '-' + (Math.random() * dur).toFixed(2) + 's';
    s.style.opacity = (0.45 + Math.random() * 0.5).toFixed(2);

    frag.appendChild(s);
  }

  flakes.appendChild(frag);
})();
