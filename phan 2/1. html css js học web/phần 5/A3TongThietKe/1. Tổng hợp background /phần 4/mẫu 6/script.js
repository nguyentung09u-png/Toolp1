(function () {
  const flakes = document.getElementById('flakes');
  if (!flakes) return;

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) return;

  const frag = document.createDocumentFragment();
  const COUNT = 32;
  const palette = [
    { bg: 'rgba(253, 212, 198, 0.90)', shadow: '0 0 9px rgba(244, 162, 140, 0.76)' },
    { bg: 'rgba(199, 210, 254, 0.88)', shadow: '0 0 9px rgba(129, 140, 248, 0.72)' },
    { bg: 'rgba(255, 248, 245, 0.94)', shadow: '0 0 7px rgba(251, 207, 192, 0.64)' }
  ];

  for (let i = 0; i < COUNT; i++) {
    const s = document.createElement('span');
    const size = (2.0 + Math.random() * 2.4).toFixed(1);
    const dur = 12 + Math.random() * 13;
    const drift = (8 + Math.random() * 16).toFixed(2) + 'vw';
    const tone = palette[i % palette.length];

    s.style.left = (Math.random() * 105 - 5).toFixed(2) + 'vw';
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
