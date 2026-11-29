/* Progress Page Interactions */
document.addEventListener('DOMContentLoaded', function() {
  // Theme toggle
  const html = document.documentElement;
  const storedTheme = localStorage.getItem('nexflow-theme');
  if (storedTheme) {
    html.setAttribute('data-theme', storedTheme);
  } else if (window.matchMedia('(prefers-color-scheme: dark)').matches) {
    html.setAttribute('data-theme', 'dark');
  }

  // Form submission - resume previous roadmap
  const resumeForm = document.getElementById('resume-form');
  if (resumeForm) {
    resumeForm.addEventListener('submit', function(e) {
      e.preventDefault();
      const userId = document.getElementById('user-id').value || '';

      fetch(`/api/progress/resume?user_id=${userId}`, { method: 'GET' })
        .then(response => response.json())
        .then(data => {
          if (data.error) {
            alert(data.error);
            return;
          }
          // Update UI with resumed data
          if (data.roadmap) {
            // Update stages from resumed roadmap
            const stageCards = document.querySelectorAll('.progress-stage');
            stageCards.forEach((card, index) => {
              if (data.roadmap.stages && data.roadmap.stages[index]) {
                const stageData = data.roadmap.stages[index];
                const completeBtn = card.querySelector('.stage-action-btn--complete');
                if (stageData.completed && completeBtn) {
                  card.classList.add('completed');
                  completeBtn.style.display = 'none';
                }
              }
            });
          }
          updateProgressSummary();
          alert('Roadmap resumed successfully!');
        })
        .catch(error => {
          console.error('Error:', error);
          alert('An error occurred while resuming your roadmap.');
        });
    });
  }

  // Stage completion handlers (similar to roadmap page)
  const stageCompleteBtns = document.querySelectorAll('.stage-action-btn--complete');
  stageCompleteBtns.forEach(btn => {
    btn.addEventListener('click', function(e) {
      const stageCard = this.closest('.stage');
      stageCard.classList.add('completed');
      this.style.display = 'none';
      updateProgressSummary();
    });
  });

  // Resume handlers
  const stageResumeBtns = document.querySelectorAll('.stage-action-btn--resume');
  stageResumeBtns.forEach(btn => {
    btn.addEventListener('click', function(e) {
      const stageCard = this.closest('.stage');
      stageCard.classList.remove('completed');
      this.style.display = 'none';
    });
  });

  // Progress summary update
  function updateProgressSummary() {
    const totalStages = document.querySelectorAll('.progress-stage').length;
    const completedStages = document.querySelectorAll('.progress-stage.completed').length;
    const progressPercent = totalStages > 0 ? Math.round((completedStages / totalStages) * 100) : 0;

    // Update summary cards
    const valueElements = document.querySelectorAll('.progress-value');
    if (valueElements.length >= 3) {
      // This is a simplified update - real implementation would match specific cards
      if (valueElements[0]) valueElements[0].textContent = totalStages.toString();
      if (valueElements[1]) valueElements[1].textContent = completedStages.toString();
      if (valueElements[2]) {
        valueElements[2].textContent = progressPercent + '%';
      }
    }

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