(function () {
  const flakes = document.getElementById('flakes');
  if (!flakes) return;

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) return;

  const frag = document.createDocumentFragment();
  const COUNT = 36;
  const palette = [
    { bg: 'rgba(167, 243, 208, 0.90)', shadow: '0 0 9px rgba(52, 211, 153, 0.78)' },
    { bg: 'rgba(253, 186, 116, 0.88)', shadow: '0 0 9px rgba(234, 88, 12, 0.74)' },
    { bg: 'rgba(255, 251, 245, 0.94)', shadow: '0 0 7px rgba(251, 146, 60, 0.60)' }
  ];

  for (let i = 0; i < COUNT; i++) {
    const s = document.createElement('span');
    const isDash = i % 3 === 0;
    const h = (1.5 + Math.random() * 1.5).toFixed(1);
    const w = isDash ? (7 + Math.random() * 9).toFixed(1) : h;
    const dur = 10 + Math.random() * 12;
    const y = (4 + Math.random() * 92).toFixed(2);
    const dy = ((Math.random() - 0.5) * 10).toFixed(2);
    const tone = palette[i % palette.length];

    s.style.left = '0';
    s.style.top = '0';
    s.style.width = w + 'px';
    s.style.height = h + 'px';
    s.style.background = tone.bg;
    s.style.boxShadow = tone.shadow;
    s.style.setProperty('--y', y + 'vh');
    s.style.setProperty('--dy', dy + 'vh');
    s.style.animationDuration = dur.toFixed(2) + 's';
    s.style.animationDelay = '-' + (Math.random() * dur).toFixed(2) + 's';
    s.style.opacity = (0.45 + Math.random() * 0.5).toFixed(2);

    frag.appendChild(s);
  }

  flakes.appendChild(frag);
})();
