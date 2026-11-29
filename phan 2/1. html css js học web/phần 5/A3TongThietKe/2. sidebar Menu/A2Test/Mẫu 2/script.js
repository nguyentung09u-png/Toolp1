(function() {
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('overlay');
  const hamburger = document.getElementById('hamburger');
  const btnCollapse = document.getElementById('btnCollapse');
  const navItems = document.querySelectorAll('.nav-item');
// === Mở sidebar ===
function openSidebar() {
  sidebar.classList.add('open');
  overlay.classList.add('visible');
  hamburger.classList.add('hidden');
  hamburger.setAttribute('aria-expanded', 'true');
}

// === Đóng sidebar ===
function closeSidebar() {
  sidebar.classList.remove('open');
  overlay.classList.remove('visible');
  hamburger.classList.remove('hidden');
  hamburger.setAttribute('aria-expanded', 'false');
}
  // Hamburger click → toggle
  hamburger.addEventListener('click', () => {
    if (sidebar.classList.contains('open')) {
      closeSidebar();
    } else {
      openSidebar();
    }
  });

  // Nút collapse < → đóng sidebar
  btnCollapse.addEventListener('click', closeSidebar);

  // Overlay click → đóng sidebar
  overlay.addEventListener('click', closeSidebar);

  // Escape → đóng sidebar
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && sidebar.classList.contains('open')) {
      closeSidebar();
    }
  });

  // === Active nav item ===
  navItems.forEach(item => {
    item.addEventListener('click', (e) => {
      e.stopPropagation();

      navItems.forEach(n => {
        n.classList.remove('active');
        n.removeAttribute('aria-current');
      });

      item.classList.add('active');
      item.setAttribute('aria-current', 'page');

      // Đóng sidebar sau khi chọn (tuỳ chọn)
      closeSidebar();
    });

    item.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        item.click();
      }
    });
  });
})();