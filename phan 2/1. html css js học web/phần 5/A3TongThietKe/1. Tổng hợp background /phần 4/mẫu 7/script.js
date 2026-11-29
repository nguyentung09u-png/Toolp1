(function () {
  const flakes = document.getElementById('flakes');
  if (!flakes) return;

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) return;

  const frag = document.createDocumentFragment();
  const COUNT = 34;
  const palette = [
    { bg: 'rgba(252, 165, 165, 0.90)', shadow: '0 0 9px rgba(239, 68, 68, 0.78)' },
    { bg: 'rgba(254, 240, 138, 0.88)', shadow: '0 0 9px rgba(234, 179, 8, 0.72)' },
    { bg: 'rgba(255, 251, 245, 0.94)', shadow: '0 0 7px rgba(251, 191, 36, 0.62)' }
  ];

  for (let i = 0; i < COUNT; i++) {
    const s = document.createElement('span');
    const isStreak = i % 3 === 0;
    const h = (1.6 + Math.random() * 1.6).toFixed(1);
    const w = isStreak ? (6 + Math.random() * 8).toFixed(1) : h;
    const dur = 10 + Math.random() * 11;
    const startY = (10 + Math.random() * 95).toFixed(2);
    const endY = (parseFloat(startY) - (18 + Math.random() * 24)).toFixed(2);
    const tone = palette[i % palette.length];

    s.style.left = '0';
    s.style.top = '0';
    s.style.width = w + 'px';
    s.style.height = h + 'px';
    s.style.background = tone.bg;
    s.style.boxShadow = tone.shadow;
    s.style.setProperty('--startY', startY + 'vh');
    s.style.setProperty('--endY', endY + 'vh');
    s.style.animationDuration = dur.toFixed(2) + 's';
    s.style.animationDelay = '-' + (Math.random() * dur).toFixed(2) + 's';
    s.style.opacity = (0.45 + Math.random() * 0.5).toFixed(2);

    frag.appendChild(s);
  }

  flakes.appendChild(frag);
})();
