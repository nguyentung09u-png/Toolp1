(function () {
  const flakes = document.getElementById('flakes');
  if (!flakes) return;

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) return;

  const frag = document.createDocumentFragment();
  const COUNT = 36;
  const palette = [
    { bg: 'rgba(186, 230, 253, 0.90)', shadow: '0 0 9px rgba(56, 189, 248, 0.78)' },
    { bg: 'rgba(254, 240, 138, 0.88)', shadow: '0 0 9px rgba(251, 191, 36, 0.72)' },
    { bg: 'rgba(255, 253, 245, 0.94)', shadow: '0 0 7px rgba(253, 230, 138, 0.64)' }
  ];

  for (let i = 0; i < COUNT; i++) {
    const s = document.createElement('span');
    const size = (1.6 + Math.random() * 2.2).toFixed(1);
    const dur = 11 + Math.random() * 12;

    const angle = (i / COUNT) * Math.PI * 2 + Math.random() * 0.4;
    const radius = 14 + Math.random() * 44;
    const startX = 50 + Math.cos(angle) * radius;
    const startY = 50 + Math.sin(angle) * radius;
    const endX = 50 + Math.cos(angle + 0.42) * (radius + 6);
    const endY = 50 + Math.sin(angle + 0.42) * (radius + 6);
    const tone = palette[i % palette.length];

    s.style.left = '0';
    s.style.top = '0';
    s.style.width = size + 'px';
    s.style.height = size + 'px';
    s.style.background = tone.bg;
    s.style.boxShadow = tone.shadow;
    s.style.setProperty('--sx', startX.toFixed(2) + 'vw');
    s.style.setProperty('--sy', startY.toFixed(2) + 'vh');
    s.style.setProperty('--ex', endX.toFixed(2) + 'vw');
    s.style.setProperty('--ey', endY.toFixed(2) + 'vh');
    s.style.animationDuration = dur.toFixed(2) + 's';
    s.style.animationDelay = '-' + (Math.random() * dur).toFixed(2) + 's';
    s.style.opacity = (0.45 + Math.random() * 0.5).toFixed(2);

    frag.appendChild(s);
  }

  flakes.appendChild(frag);
})();
