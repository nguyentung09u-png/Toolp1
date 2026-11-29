(function () {
  const flakes = document.getElementById('flakes');
  if (!flakes) return;

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) return;

  const frag = document.createDocumentFragment();
  const COUNT = 35;
  const palette = [
    { bg: 'rgba(254, 240, 138, 0.90)', shadow: '0 0 9px rgba(234, 179, 8, 0.78)' },
    { bg: 'rgba(167, 243, 208, 0.88)', shadow: '0 0 9px rgba(52, 211, 153, 0.72)' },
    { bg: 'rgba(255, 252, 240, 0.94)', shadow: '0 0 7px rgba(250, 204, 21, 0.62)' }
  ];

  for (let i = 0; i < COUNT; i++) {
    const s = document.createElement('span');
    const size = (1.6 + Math.random() * 2.2).toFixed(1);
    const dur = 12 + Math.random() * 12;

    const baseX = Math.random() * 100;
    const waveAmp = (Math.random() - 0.5) * 16;
    const sx = baseX;
    const mx = baseX + waveAmp;
    const ex = baseX - waveAmp * 0.6;
    const tone = palette[i % palette.length];

    s.style.left = '0';
    s.style.top = '0';
    s.style.width = size + 'px';
    s.style.height = size + 'px';
    s.style.background = tone.bg;
    s.style.boxShadow = tone.shadow;
    s.style.setProperty('--sx', sx.toFixed(2) + 'vw');
    s.style.setProperty('--sy', '108vh');
    s.style.setProperty('--mx', mx.toFixed(2) + 'vw');
    s.style.setProperty('--my', (44 + Math.random() * 12).toFixed(2) + 'vh');
    s.style.setProperty('--ex', ex.toFixed(2) + 'vw');
    s.style.setProperty('--ey', '-10vh');
    s.style.animationDuration = dur.toFixed(2) + 's';
    s.style.animationDelay = '-' + (Math.random() * dur).toFixed(2) + 's';
    s.style.opacity = (0.45 + Math.random() * 0.5).toFixed(2);

    frag.appendChild(s);
  }

  flakes.appendChild(frag);
})();
