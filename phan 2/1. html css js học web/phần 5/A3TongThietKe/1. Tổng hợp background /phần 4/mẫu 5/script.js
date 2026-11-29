(function () {
  const flakes = document.getElementById('flakes');
  if (!flakes) return;

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) return;

  const frag = document.createDocumentFragment();
  const COUNT = 30;
  const palette = [
    { bg: 'rgba(253, 224, 71, 0.88)', shadow: '0 0 8px rgba(245, 158, 11, 0.72)' },
    { bg: 'rgba(153, 246, 228, 0.86)', shadow: '0 0 8px rgba(45, 212, 191, 0.68)' },
    { bg: 'rgba(255, 251, 235, 0.92)', shadow: '0 0 6px rgba(251, 191, 36, 0.60)' }
  ];

  for (let i = 0; i < COUNT; i++) {
    const s = document.createElement('span');
    const size = (1.6 + Math.random() * 2.2).toFixed(1);
    const dur = 11 + Math.random() * 12;
    const drift = ((Math.random() - 0.5) * 14).toFixed(2) + 'vw';
    const tone = palette[i % palette.length];

    s.style.left = (Math.random() * 100).toFixed(2) + 'vw';
    s.style.width = size + 'px';
    s.style.height = size + 'px';
    s.style.background = tone.bg;
    s.style.boxShadow = tone.shadow;
    s.style.setProperty('--drift', drift);
    s.style.animationDuration = dur.toFixed(2) + 's';
    s.style.animationDelay = '-' + (Math.random() * dur).toFixed(2) + 's';
    s.style.opacity = (0.45 + Math.random() * 0.5).toFixed(2);

    frag.appendChild(s);
  }

  flakes.appendChild(frag);
})();
