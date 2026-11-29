(function () {
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('overlay');
  const hamburger = document.getElementById('hamburger');
  const btnCollapse = document.getElementById('btnCollapse');
  const navScroll = document.getElementById('navScroll');

  let isOpen = false;
  let activeItem = navScroll.querySelector('.nav-item.active');

  function handleEscape(e) {
    if (e.key === 'Escape') {
      closeSidebar();
    }
  }

  function openSidebar() {
    if (isOpen) return;
    isOpen = true;
    requestAnimationFrame(() => {
      sidebar.classList.add('open');
      overlay.classList.add('visible');
      hamburger.classList.add('hidden');
      hamburger.setAttribute('aria-expanded', 'true');
    });
    document.addEventListener('keydown', handleEscape);
  }

  function closeSidebar() {
    if (!isOpen) return;
    isOpen = false;
    requestAnimationFrame(() => {
      sidebar.classList.remove('open');
      overlay.classList.remove('visible');
      hamburger.classList.remove('hidden');
      hamburger.setAttribute('aria-expanded', 'false');
    });
    document.removeEventListener('keydown', handleEscape);
  }

  function activateNavItem(item) {
    if (!item) return;
    requestAnimationFrame(() => {
      if (activeItem && activeItem !== item) {
        activeItem.classList.remove('active');
        activeItem.removeAttribute('aria-current');
      }
      item.classList.add('active');
      item.setAttribute('aria-current', 'page');
      activeItem = item;
    });
    closeSidebar();
  }

  hamburger.addEventListener('click', () => {
    isOpen ? closeSidebar() : openSidebar();
  });

  btnCollapse.addEventListener('click', closeSidebar);
  overlay.addEventListener('click', closeSidebar);

  navScroll.addEventListener('click', (e) => {
    const item = e.target.closest('.nav-item');
    if (!item) return;
    e.stopPropagation();
    activateNavItem(item);
  });

  navScroll.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter' && e.key !== ' ') return;
    const item = e.target.closest('.nav-item');
    if (!item) return;
    e.preventDefault();
    activateNavItem(item);
  });
})();
