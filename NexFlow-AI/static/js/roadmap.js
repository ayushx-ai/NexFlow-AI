/* Roadmap Page Interactions */
document.addEventListener('DOMContentLoaded', function() {
  // Theme toggle
  const html = document.documentElement;
  const storedTheme = localStorage.getItem('nexflow-theme');
  if (storedTheme) {
    html.setAttribute('data-theme', storedTheme);
  } else if (window.matchMedia('(prefers-color-scheme: dark)').matches) {
    html.setAttribute('data-theme', 'dark');
  }

  // Check for completed stages from localStorage or API
  // This would be populated by the Flask backend

  // Stage completion handlers
  const stageCompleteBtns = document.querySelectorAll('.stage-action-btn--complete');
  stageCompleteBtns.forEach(btn => {
    btn.addEventListener('click', function(e) {
      const stageCard = this.closest('.stage');
      stageCard.classList.add('completed');
      this.style.display = 'none';

      // Update progress summary
      updateProgressSummary();

      // TODO: Save completion via API
      // fetch('/api/progress', { method: 'POST', ... });
    });
  });

  // Resume handlers
  const stageResumeBtns = document.querySelectorAll('.stage-action-btn--resume');
  stageResumeBtns.forEach(btn => {
    btn.addEventListener('click', function(e) {
      const stageCard = this.closest('.stage');
      stageCard.classList.remove('completed');
      this.style.display = 'none';

      // TODO: Save progress via API
    });
  });

  // Progress summary update
  function updateProgressSummary() {
    const totalStages = document.querySelectorAll('.stage').length;
    const completedStages = document.querySelectorAll('.stage.completed').length;
    const progressPercent = totalStages > 0 ? Math.round((completedStages / totalStages) * 100) : 0;

    document.getElementById('total-stages').textContent = totalStages;
    document.getElementById('completed-stages').textContent = completedStages;
    document.getElementById('completion-percent').textContent = progressPercent + '%';

    // Update progress bar if exists
    const progressBar = document.querySelector('.progress-bar');
    if (progressBar) {
      progressBar.style.width = progressPercent + '%';
    }
  }

  // Initial update
  updateProgressSummary();

  // Smooth scroll for anchor links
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
});