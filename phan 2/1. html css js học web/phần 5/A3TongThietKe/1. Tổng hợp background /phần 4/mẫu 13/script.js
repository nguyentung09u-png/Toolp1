(function () {
  const flakes = document.getElementById('flakes');
  if (!flakes) return;

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) return;

  const frag = document.createDocumentFragment();
  const COUNT = 36;
  const palette = [
    { bg: 'rgba(254, 240, 138, 0.90)', shadow: '0 0 9px rgba(250, 204, 21, 0.78)' },
    { bg: 'rgba(199, 210, 254, 0.88)', shadow: '0 0 9px rgba(129, 140, 248, 0.74)' },
    { bg: 'rgba(255, 253, 245, 0.94)', shadow: '0 0 7px rgba(253, 230, 138, 0.62)' }
  ];

  for (let i = 0; i < COUNT; i++) {
    const s = document.createElement('span');
    const size = (1.6 + Math.random() * 2.2).toFixed(1);
    const dur = 12 + Math.random() * 12;

    const baseX = Math.random() * 100;
    const swing = (Math.random() - 0.5) * 14;
    const x1 = baseX;
    const x2 = baseX + swing;
    const x3 = baseX - swing * 0.5;
    const tone = palette[i % palette.length];

    s.style.left = '0';
    s.style.top = '0';
    s.style.width = size + 'px';
    s.style.height = size + 'px';
    s.style.background = tone.bg;
    s.style.boxShadow = tone.shadow;
    s.style.setProperty('--x1', x1.toFixed(2) + 'vw');
    s.style.setProperty('--x2', x2.toFixed(2) + 'vw');
    s.style.setProperty('--x3', x3.toFixed(2) + 'vw');
    s.style.animationDuration = dur.toFixed(2) + 's';
    s.style.animationDelay = '-' + (Math.random() * dur).toFixed(2) + 's';
    s.style.opacity = (0.45 + Math.random() * 0.5).toFixed(2);

    frag.appendChild(s);
  }

  flakes.appendChild(frag);
})();
