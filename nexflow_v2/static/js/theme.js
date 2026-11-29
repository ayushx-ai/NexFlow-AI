/* Theme Manager for Firelight Minimal */
(function() {
  // Check for saved theme preference or system preference
  const prefersDark = window.matchMedia('(prefers-color-scheme: dark)');
  const storedTheme = localStorage.getItem('nexflow-theme');
  const html = document.documentElement;

  // Theme constants
  const THEME_LIGHT = 'light';
  const THEME_DARK = 'dark';

  // Get the theme toggle button
  const themeToggle = document.getElementById('theme-toggle');
  const themeSun = document.getElementById('theme-sun');
  const themeMoon = document.getElementById('theme-moon');

  // Get mobile toggle
  const themeToggleMobile = document.getElementById('theme-toggle-mobile');

  // Set theme function
  function setTheme(theme) {
    if (theme === THEME_DARK) {
      html.setAttribute('data-theme', 'dark');
      themeSun.style.display = 'none';
      themeMoon.style.display = 'block';
      localStorage.setItem('nexflow-theme', 'dark');
    } else {
      html.setAttribute('data-theme', 'light');
      themeSun.style.display = 'block';
      themeMoon.style.display = 'none';
      localStorage.setItem('nexflow-theme', 'light');
    }
  }

  // Initialize theme on load
  function init() {
    // Check stored preference first
    if (storedTheme) {
      setTheme(storedTheme);
    } else {
      // Follow system preference
      if (prefersDark.matches) {
        setTheme(THEME_DARK);
      } else {
        setTheme(THEME_LIGHT);
      }
    }

    // Add loaded class to body after theme is set
    document.body.classList.add('loaded');

    // Add click handler to toggle button
    const toggleHandler = function(e) {
      e.preventDefault();
      const currentTheme = html.getAttribute('data-theme');
      const newTheme = currentTheme === THEME_DARK ? THEME_LIGHT : THEME_DARK;
      setTheme(newTheme);
    };

    if (themeToggle) {
      themeToggle.addEventListener('click', toggleHandler);
    }

    if (themeToggleMobile) {
      themeToggleMobile.addEventListener('click', toggleHandler);
    }

    // Update sun/moon visibility based on current theme
    function updateIconVisibility() {
      const currentTheme = html.getAttribute('data-theme');
      if (currentTheme === THEME_DARK) {
        themeSun.style.display = 'none';
        themeMoon.style.display = 'block';
      } else {
        themeSun.style.display = 'block';
        themeMoon.style.display = 'none';
      }
    }

    // Run initially and on resize
    updateIconVisibility();
    window.addEventListener('resize', updateIconVisibility);
  }

  // Initialize when DOM is ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();