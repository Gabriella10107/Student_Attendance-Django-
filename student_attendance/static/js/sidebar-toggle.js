document.addEventListener('DOMContentLoaded', function () {
  var SIDEBAR_KEY = 'student_attendance.sidebarState';
  var sidebar = document.getElementById('sidebar');
  var main = document.getElementById('mainContent');
  var btn = document.getElementById('sidebarToggle');

  if (!sidebar || !main || !btn) return;

  function applyState(state) {
    sidebar.classList.remove('sidebar-collapsed','sidebar-hidden');
    main.classList.remove('main-expanded','main-full');

    if (state === 'collapsed') {
      sidebar.classList.add('sidebar-collapsed');
      main.classList.add('main-expanded');
      btn.setAttribute('aria-pressed', 'true');
      btn.setAttribute('title', 'Expand sidebar');
      btn.setAttribute('aria-label', 'Expand sidebar');
    } else if (state === 'hidden') {
      sidebar.classList.add('sidebar-hidden');
      main.classList.add('main-expanded');
      btn.setAttribute('aria-pressed', 'true');
      btn.setAttribute('title', 'Show sidebar');
      btn.setAttribute('aria-label', 'Show sidebar');
    } else {
      // expanded
      main.classList.add('main-full');
      btn.setAttribute('aria-pressed', 'false');
      btn.setAttribute('title', 'Minimize sidebar');
      btn.setAttribute('aria-label', 'Minimize sidebar');
    }
  }

  // Initialize from localStorage
  var state = localStorage.getItem(SIDEBAR_KEY) || 'expanded';
  applyState(state);

  btn.addEventListener('click', function () {
    state = state === 'expanded' ? 'collapsed' : 'expanded';
    localStorage.setItem(SIDEBAR_KEY, state);
    applyState(state);
  });

  // Double-click hides completely (optional)
  btn.addEventListener('dblclick', function () {
    state = 'hidden';
    localStorage.setItem(SIDEBAR_KEY, state);
    applyState(state);
  });

  // Keyboard shortcut: 'm' toggles minimize (ignore when typing)
  document.addEventListener('keydown', function (e) {
    var active = document.activeElement && (document.activeElement.tagName === 'INPUT' || document.activeElement.tagName === 'TEXTAREA' || document.activeElement.isContentEditable);
    if (active) return;
    if (e.key === 'm' || e.key === 'M') {
      btn.click();
    }
  });
});
