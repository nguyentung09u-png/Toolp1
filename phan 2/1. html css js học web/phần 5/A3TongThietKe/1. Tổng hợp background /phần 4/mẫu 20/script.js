(function () {
  const flakes = document.getElementById('flakes');
  if (!flakes) return;

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) return;

  const frag = document.createDocumentFragment();
  const COUNT = 40;
  const palette = [
    { bg: 'rgba(254, 215, 170, 0.90)', shadow: '0 0 9px rgba(249, 115, 22, 0.78)' },
    { bg: 'rgba(167, 243, 208, 0.88)', shadow: '0 0 9px rgba(16, 185, 129, 0.74)' },
    { bg: 'rgba(255, 253, 245, 0.95)', shadow: '0 0 7px rgba(251, 146, 60, 0.62)' }
  ];

  for (let i = 0; i < COUNT; i++) {
    const s = document.createElement('span');
    const isDiamond = i % 2 === 0;
    const size = (1.6 + Math.random() * 2.2).toFixed(1);
    const dur = 11 + Math.random() * 11;

    const baseX = 4 + Math.random() * 92;
    const sway = (i % 2 === 0 ? 1 : -1) * (4 + Math.random() * 8);
    const sx = baseX;
    const mx = Math.min(97, Math.max(3, baseX + sway));
    const ex = Math.min(97, Math.max(3, baseX - sway * 0.7));
    const tone = palette[i % palette.length];

    s.style.left = '0';
    s.style.top = '0';
    s.style.width = size + 'px';
    s.style.height = size + 'px';
    s.style.borderRadius = isDiamond ? '1px' : '50%';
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
