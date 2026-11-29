(function () {
  const syn = document.getElementById('synapses');
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduceMotion) return;

  const frag = document.createDocumentFragment();
  const COUNT = 14;

  for (let i = 0; i < COUNT; i++) {
    const el = document.createElement('i');
    el.style.left = (Math.random() * 100) + 'vw';
    el.style.top = (Math.random() * 100) + 'vh';
    el.style.animationDelay = (Math.random() * 3.6) + 's';
    el.style.animationDuration = (2.8 + Math.random() * 2.6) + 's';
    frag.appendChild(el);
  }

  syn.appendChild(frag);
})();