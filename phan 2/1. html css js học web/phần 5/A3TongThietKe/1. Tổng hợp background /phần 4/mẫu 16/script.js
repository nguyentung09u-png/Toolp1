(function () {
  const flakes = document.getElementById('flakes');
  if (!flakes) return;

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) return;

  const frag = document.createDocumentFragment();
  const COUNT = 38;
  const palette = [
    { bg: 'rgba(254, 215, 190, 0.92)', shadow: '0 0 9px rgba(251, 146, 120, 0.78)' },
    { bg: 'rgba(153, 246, 228, 0.88)', shadow: '0 0 9px rgba(45, 212, 191, 0.74)' },
    { bg: 'rgba(255, 251, 245, 0.95)', shadow: '0 0 7px rgba(253, 186, 140, 0.62)' }
  ];

  for (let i = 0; i < COUNT; i++) {
    const s = document.createElement('span');
    const size = (1.6 + Math.random() * 2.3).toFixed(1);
    const dur = 7 + Math.random() * 9;

    const cx = 6 + Math.random() * 88;
    const cy = 6 + Math.random() * 88;
    const dx = (Math.random() - 0.5) * 9;
    const dy = (Math.random() - 0.5) * 9;
    const tone = palette[i % palette.length];

    s.style.left = '0';
    s.style.top = '0';
    s.style.width = size + 'px';
    s.style.height = size + 'px';
    s.style.background = tone.bg;
    s.style.boxShadow = tone.shadow;
    s.style.setProperty('--x1', (cx - dx).toFixed(2) + 'vw');
    s.style.setProperty('--y1', (cy - dy).toFixed(2) + 'vh');
    s.style.setProperty('--x2', (cx + dx * 0.8).toFixed(2) + 'vw');
    s.style.setProperty('--y2', (cy - dy * 1.1).toFixed(2) + 'vh');
    s.style.setProperty('--x3', (cx + dx * 0.5).toFixed(2) + 'vw');
    s.style.setProperty('--y3', (cy + dy).toFixed(2) + 'vh');
    s.style.animationDuration = dur.toFixed(2) + 's';
    s.style.animationDelay = '-' + (Math.random() * dur).toFixed(2) + 's';

    frag.appendChild(s);
  }

  flakes.appendChild(frag);
})();
