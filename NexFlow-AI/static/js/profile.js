/* Profile Page Interactions */
document.addEventListener('DOMContentLoaded', function() {
  // Get current user's name from profile
  const profileUserName = document.getElementById('profile-user-name');
  // This would be populated by the Flask backend

  // Skills chips management
  const skillsChips = document.getElementById('skills-chips');
  const newSkillInput = document.getElementById('new_skill');
  const addSkillBtn = document.getElementById('add-skill-btn');

  if (addSkillBtn && newSkillInput && skillsChips) {
    addSkillBtn.addEventListener('click', function() {
      const skill = newSkillInput.value.trim();
      if (!skill) return;

      // Create skill chip
      const chip = document.createElement('div');
      chip.className = 'skill-chip';
      chip.innerHTML = `
        <span>${skill}</span>
        <button type="button" class="close-btn" aria-label="Remove skill">&times;</button>
      `;

      // Handle remove button
      const closeBtn = chip.querySelector('.close-btn');
      closeBtn.addEventListener('click', function() {
        chip.remove();
        // Also remove from profile via API
        // TODO: Add API call to remove skill
      });

      skillsChips.appendChild(chip);
      newSkillInput.value = '';
    });

    // Allow adding with Enter key
    newSkillInput.addEventListener('keypress', function(e) {
      if (e.key === 'Enter') {
        addSkillBtn.click();
      }
    });
  }

  // Interests chips management
  const interestsChips = document.getElementById('interests-chips');
  const newInterestInput = document.getElementById('new_interest');
  const addInterestBtn = document.getElementById('add-interest-btn');

  if (addInterestBtn && newInterestInput && interestsChips) {
    addInterestBtn.addEventListener('click', function() {
      const interest = newInterestInput.value.trim();
      if (!interest) return;

      // Create interest chip
      const chip = document.createElement('div');
      chip.className = 'interest-chip';
      chip.innerHTML = `
        <span>${interest}</span>
        <button type="button" class="close-btn" aria-label="Remove interest">&times;</button>
      `;

      // Handle remove button
      const closeBtn = chip.querySelector('.close-btn');
      closeBtn.addEventListener('click', function() {
        chip.remove();
        // Also remove from profile via API
        // TODO: Add API call to remove interest
      });

      interestsChips.appendChild(chip);
      newInterestInput.value = '';
    });

    // Allow adding with Enter key
    newInterestInput.addEventListener('keypress', function(e) {
      if (e.key === 'Enter') {
        addInterestBtn.click();
      }
    });
  }

  // Form submission
  const profileForm = document.getElementById('profile-form');
  if (profileForm) {
    profileForm.addEventListener('submit', function(e) {
      e.preventDefault();

      // Collect form data
      const formData = {
        education_level: document.getElementById('education_level').value,
        degree: document.getElementById('degree').value.trim(),
        current_year: document.getElementById('current_year').value.trim() || null,
        institution: document.getElementById('institution').value.trim() || null,
        skills: [],
        interests: [],
        career_goals: document.getElementById('career_goals').value.trim(),
        preferred_domain: document.getElementById('preferred_domain').value,
      };

      // Collect skills chips
      if (skillsChips) {
        skillsChips.querySelectorAll('.skill-chip').forEach(chip => {
          const skillText = chip.querySelector('span');
          if (skillText) {
            formData.skills.push(skillText.textContent);
          }
        });
      }

      // Collect interests chips
      if (interestsChips) {
        interestsChips.querySelectorAll('.interest-chip').forEach(chip => {
          const interestText = chip.querySelector('span');
          if (interestText) {
            formData.interests.push(interestText.textContent);
          }
        });
      }

      // Submit via API
      fetch('/api/profile', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      })
        .then(response => response.json())
        .then(data => {
          if (data.error) {
            alert(data.error);
            return;
          }

          alert('Profile updated successfully!');
          // Could redirect or reload
        })
        .catch(error => {
          console.error('Error:', error);
          alert('An error occurred. Please try again.');
        });
    });
  }
});