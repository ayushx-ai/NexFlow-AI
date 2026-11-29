/* Dashboard Page Interactions */
document.addEventListener('DOMContentLoaded', function() {
  // Theme toggle handlers
  const themeToggle = document.getElementById('theme-toggle');
  if (themeToggle) {
    themeToggle.addEventListener('click', function() {
      const html = document.documentElement;
      const currentTheme = html.getAttribute('data-theme');
      const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
      html.setAttribute('data-theme', newTheme);
      localStorage.setItem('nexflow-theme', newTheme);
    });
  }

  // Check for stored theme preference
  const storedTheme = localStorage.getItem('nexflow-theme');
  if (storedTheme) {
    document.documentElement.setAttribute('data-theme', storedTheme);
  } else if (window.matchMedia('(prefers-color-scheme: dark)').matches) {
    document.documentElement.setAttribute('data-theme', 'dark');
  }

  // Mobile sidebar toggle
  const sidebar = document.querySelector('.sidebar');
  const sidebarToggle = document.querySelector('.sidebar-toggle');
  const mainContent = document.querySelector('.main-content');

  if (sidebarToggle && sidebar && mainContent) {
    sidebarToggle.addEventListener('click', function() {
      sidebar.classList.toggle('sidebar--collapsed');
      mainContent.classList.toggle('main-content--expanded');
    });
  }

  // Overview section interactions
  const statCards = document.querySelectorAll('.stat-card');
  statCards.forEach(card => {
    card.addEventListener('mouseenter', function() {
      this.style.transform = 'translateY(-2px)';
      this.style.boxShadow = 'var(--shadow-md)';
    });

    card.addEventListener('mouseleave', function() {
      this.style.transform = '';
      this.style.boxShadow = '';
    });
  });

  // Recommendation cards hover
  const recommendationCards = document.querySelectorAll('.recommendation-card');
  recommendationCards.forEach(card => {
    card.addEventListener('mouseenter', function() {
      this.style.transform = 'translateY(-4px)';
      this.style.boxShadow = 'var(--shadow-md)';
    });

    card.addEventListener('mouseleave', function() {
      this.style.transform = '';
      this.style.boxShadow = 'var(--shadow-sm)';
    });
  });

  // Stage cards completed state
  const stageCards = document.querySelectorAll('.stage-card');
  stageCards.forEach(card => {
    const completeBtn = card.querySelector('.stage-complete');
    if (completeBtn) {
      completeBtn.addEventListener('click', function(e) {
        e.stopPropagation();
        card.classList.toggle('completed');
      });
    }
  });

  // Nav link active state
  const navLinks = document.querySelectorAll('.nav-link');
  const currentPath = window.location.pathname;

  navLinks.forEach(link => {
    const linkHref = link.getAttribute('href');
    if (currentPath === linkHref || (currentPath !== '/' && currentPath.startsWith(linkHref))) {
      link.classList.add('nav-link--active');
    }
  });

  // Smooth scroll for anchor links within dashboard
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
      e.preventDefault();
      const target = document.querySelector(this.getAttribute('href'));
      if (target) {
        target.scrollIntoView({
          behavior: 'smooth',
          block: 'start'
        });
      }
    });
  });

  // Reduced motion preference
  const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

  if (prefersReducedMotion.matches) {
    document.documentElement.style.setProperty('--transition-fast', '0.05s ease');
    document.documentElement.style.setProperty('--transition-normal', '0.2s ease');
  }
});