(function () {
  const flow = document.getElementById('flow');
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) return;

  const frag = document.createDocumentFragment();
  const H_COUNT = 7;
  const V_COUNT = 6;

  for (let i = 0; i < H_COUNT; i++) {
    const s = document.createElement('span');
    const top = 8 + Math.random() * 84;
    const dur = 7 + Math.random() * 9;
    const delay = Math.random() * dur;
    const w = 18 + Math.random() * 32;
    s.style.top = top + 'vh';
    s.style.width = w + 'vw';
    s.style.left = '0';
    s.style.animationDuration = dur + 's';
    s.style.animationDelay = '-' + delay + 's';
    s.style.opacity = (0.4 + Math.random() * 0.5).toFixed(2);
    frag.appendChild(s);
  }

  for (let i = 0; i < V_COUNT; i++) {
    const s = document.createElement('span');
    s.className = 'v';
    const left = 6 + Math.random() * 88;
    const dur = 9 + Math.random() * 10;
    const delay = Math.random() * dur;
    const h = 20 + Math.random() * 30;
    s.style.left = left + 'vw';
    s.style.height = h + 'vh';
    s.style.top = '0';
    s.style.animationDuration = dur + 's';
    s.style.animationDelay = '-' + delay + 's';
    s.style.opacity = (0.35 + Math.random() * 0.45).toFixed(2);
    frag.appendChild(s);
  }

  flow.appendChild(frag);
})();