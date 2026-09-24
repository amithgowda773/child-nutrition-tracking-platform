/**
 * Child Nutrition Tracking System - Client-side Utilities
 */

document.addEventListener('DOMContentLoaded', function () {
  // 1. Live BMI preview calculator on Growth Record forms
  const heightInput = document.getElementById('height');
  const weightInput = document.getElementById('weight');
  const bmiDisplay = document.getElementById('bmi_preview');
  const bmiBadge = document.getElementById('bmi_badge');

  function updateLiveBmi() {
    if (!heightInput || !weightInput || !bmiDisplay) return;

    const h = parseFloat(heightInput.value);
    const w = parseFloat(weightInput.value);

    if (h > 0 && w > 0) {
      const heightInMeters = h / 100;
      const bmi = (w / (heightInMeters * heightInMeters)).toFixed(2);
      bmiDisplay.textContent = bmi;

      if (bmiBadge) {
        let category = '';
        let badgeClass = 'bg-secondary';

        if (bmi < 18.5) {
          category = 'Underweight';
          badgeClass = 'bg-warning text-dark';
        } else if (bmi < 25.0) {
          category = 'Normal weight';
          badgeClass = 'bg-success';
        } else if (bmi < 30.0) {
          category = 'Overweight';
          badgeClass = 'bg-warning text-dark';
        } else {
          category = 'Obese';
          badgeClass = 'bg-danger';
        }

        bmiBadge.className = 'badge ' + badgeClass;
        bmiBadge.textContent = category;
        bmiBadge.style.display = 'inline-block';
      }
    } else {
      bmiDisplay.textContent = '--';
      if (bmiBadge) bmiBadge.style.display = 'none';
    }
  }

  if (heightInput && weightInput) {
    heightInput.addEventListener('input', updateLiveBmi);
    weightInput.addEventListener('input', updateLiveBmi);
    // Initial check if values are prepopulated (e.g. edit mode)
    updateLiveBmi();
  }

  // 2. Auto-dismiss alerts after 5 seconds
  const alerts = document.querySelectorAll('.alert-dismissible');
  alerts.forEach(function (alert) {
    setTimeout(function () {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      if (bsAlert) {
        bsAlert.close();
      }
    }, 5000);
  });
});
