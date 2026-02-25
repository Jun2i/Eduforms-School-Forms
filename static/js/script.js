// ============================================
// SCHOOL FORMS - MAIN JAVASCRIPT
// ============================================

document.addEventListener('DOMContentLoaded', function () {
    // Initialize all components
    initAlerts();
    initDropdowns();
    initFormValidation();
    // initSmoothScroll();
    initAccessibility();
});

// ============================================
// ALERT HANDLING
// ============================================
function initAlerts() {
    const alerts = document.querySelectorAll('.alert');

    alerts.forEach(alert => {
        const closeBtn = alert.querySelector('.alert-close');
        if (closeBtn) {
            closeBtn.addEventListener('click', function () {
                alert.style.animation = 'toastSlideOut 0.5s cubic-bezier(0.3, 0.0, 0.2, 1) both';
                setTimeout(() => {
                    alert.remove();
                }, 500);
            });
        }

        // Auto-dismiss alerts after 5 seconds
        setTimeout(() => {
            if (alert.parentElement) {
                alert.style.animation = 'toastSlideOut 0.5s cubic-bezier(0.3, 0.0, 0.2, 1) both';
                setTimeout(() => {
                    alert.remove();
                }, 500);
            }
        }, 5000);
    });
}

// ============================================
// DROPDOWN MENU HANDLING
// ============================================
function initDropdowns() {
    const dropdowns = document.querySelectorAll('.nav-dropdown');

    dropdowns.forEach(dropdown => {
        const button = dropdown.querySelector('button');
        if (button) {
            button.addEventListener('click', function (e) {
                e.preventDefault();
                dropdown.classList.toggle('active');
            });
        }
    });

    // Close dropdowns when clicking outside
    document.addEventListener('click', function (e) {
        dropdowns.forEach(dropdown => {
            if (!dropdown.contains(e.target)) {
                dropdown.classList.remove('active');
            }
        });
    });
}

// ============================================
// FORM VALIDATION
// ============================================
function initFormValidation() {
    const forms = document.querySelectorAll('form');

    forms.forEach(form => {
        form.addEventListener('submit', function (e) {
            if (!validateForm(form)) {
                e.preventDefault();
                showFormError(form, 'Please fill in all required fields correctly');
            }
        });
    });
}

function validateForm(form) {
    const requiredFields = form.querySelectorAll('[required]');
    let isValid = true;

    requiredFields.forEach(field => {
        if (field.type === 'checkbox' || field.type === 'radio') {
            // Check if any radio/checkbox in group is selected
            const name = field.name;
            let isChecked = false;

            if (name) {
                const group = document.querySelectorAll(`[name="${name}"]`);
                isChecked = Array.from(group).some(f => f.checked);
            } else {
                // If no name, treat as individual required checkbox
                isChecked = field.checked;
            }

            if (!isChecked) {
                markFieldInvalid(field);
                isValid = false;
            } else {
                markFieldValid(field);
            }
        } else if (field.type === 'email') {
            if (!validateEmail(field.value)) {
                markFieldInvalid(field);
                isValid = false;
            } else {
                markFieldValid(field);
            }
        } else if (field.value.trim() === '') {
            markFieldInvalid(field);
            isValid = false;
        } else {
            markFieldValid(field);
        }
    });

    return isValid;
}

function validateEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

function markFieldInvalid(field) {
    field.classList.add('is-invalid');
    if (!field.nextElementSibling?.classList.contains('form-error')) {
        const errorMsg = document.createElement('div');
        errorMsg.className = 'form-error';
        errorMsg.textContent = 'This field is required';
        field.parentNode.insertBefore(errorMsg, field.nextSibling);
    }
}

function markFieldValid(field) {
    field.classList.remove('is-invalid');
    const errorMsg = field.nextElementSibling;
    if (errorMsg?.classList.contains('form-error')) {
        errorMsg.remove();
    }
}

function showFormError(form, message) {
    const existingError = form.querySelector('.form-error-summary');
    if (existingError) {
        existingError.remove();
    }

    const errorDiv = document.createElement('div');
    errorDiv.className = 'alert alert-danger form-error-summary';
    errorDiv.innerHTML = `
        <div>${message}</div>
        <button class="alert-close">&times;</button>
    `;

    form.insertBefore(errorDiv, form.firstChild);

    const closeBtn = errorDiv.querySelector('.alert-close');
    closeBtn.addEventListener('click', () => errorDiv.remove());
}

// ============================================
// SMOOTH SCROLLING
// ============================================
function initSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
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
}

// ============================================
// ACCESSIBILITY IMPROVEMENTS
// ============================================
function initAccessibility() {
    // Add keyboard navigation for dropdowns
    document.querySelectorAll('.nav-dropdown button').forEach(button => {
        button.addEventListener('keydown', function (e) {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                this.parentElement.classList.toggle('active');
            }
        });
    });

    // Skip to main content link
    const skipLink = document.querySelector('.skip-link');
    if (skipLink) {
        skipLink.addEventListener('click', function (e) {
            e.preventDefault();
            const mainContent = document.querySelector('main');
            if (mainContent) {
                mainContent.focus();
                mainContent.scrollIntoView();
            }
        });
    }
}

// ============================================
// UTILITY FUNCTIONS
// ============================================

/**
 * Show loading spinner
 */
function showLoadingSpinner(text = 'Loading...') {
    const spinner = document.createElement('div');
    spinner.className = 'loading-spinner';
    spinner.innerHTML = `
        <div class="spinner"></div>
        <p>${text}</p>
    `;
    document.body.appendChild(spinner);
    return spinner;
}

/**
 * Remove loading spinner
 */
function hideLoadingSpinner(spinner) {
    if (spinner && spinner.parentElement) {
        spinner.remove();
    }
}

/**
 * Show confirmation dialog
 */
function showConfirmation(message, onConfirm, onCancel) {
    const dialog = document.createElement('div');
    dialog.className = 'confirmation-dialog';
    dialog.innerHTML = `
        <div class="confirmation-content">
            <p>${message}</p>
            <div class="confirmation-actions">
                <button class="btn btn-secondary" id="confirmCancel">Cancel</button>
                <button class="btn btn-primary" id="confirmOK">Confirm</button>
            </div>
        </div>
    `;

    document.body.appendChild(dialog);

    document.getElementById('confirmOK').addEventListener('click', () => {
        dialog.remove();
        if (onConfirm) onConfirm();
    });

    document.getElementById('confirmCancel').addEventListener('click', () => {
        dialog.remove();
        if (onCancel) onCancel();
    });

    return dialog;
}

/**
 * Format date to readable format
 */
function formatDate(dateString) {
    const options = {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    };
    return new Date(dateString).toLocaleDateString('en-US', options);
}

/**
 * Check if element is in viewport
 */
function isElementInViewport(el) {
    const rect = el.getBoundingClientRect();
    return (
        rect.top >= 0 &&
        rect.left >= 0 &&
        rect.bottom <= (window.innerHeight || document.documentElement.clientHeight) &&
        rect.right <= (window.innerWidth || document.documentElement.clientWidth)
    );
}

// ============================================
// EXPORT FUNCTIONS
// ============================================
window.SchoolForms = {
    showLoadingSpinner,
    hideLoadingSpinner,
    showConfirmation,
    formatDate,
    isElementInViewport,
    validateEmail,
    validateForm
};
