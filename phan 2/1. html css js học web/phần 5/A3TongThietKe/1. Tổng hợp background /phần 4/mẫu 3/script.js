(function () {
  const flakes = document.getElementById('flakes');
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) return;

  const frag = document.createDocumentFragment();
  const COUNT = 24;

  for (let i = 0; i < COUNT; i++) {
    const s = document.createElement('span');
    s.style.left = (Math.random() * 100) + 'vw';
    const dur = 9 + Math.random() * 10;
    s.style.animationDuration = dur + 's';
    s.style.animationDelay = '-' + (Math.random() * dur) + 's';
    s.style.opacity = (0.4 + Math.random() * 0.5).toFixed(2);
    frag.appendChild(s);
  }

  flakes.appendChild(frag);
})();