/* ============================================
   STUDENT PROFILE PAGE SCRIPT
   ============================================ */

document.addEventListener('DOMContentLoaded', function () {
    try {
        initProfilePage();
    } catch (error) {
        console.error('Profile page initialization error:', error);
    }
});

// ============================================
// INITIALIZATION
// ============================================

function initProfilePage() {
    // Get DOM elements
    const profileForm = document.getElementById('studentProfileForm');
    const editBtn = document.getElementById('editBtn');  // Main edit button
    const editProfileBtn = document.getElementById('editProfileBtn');  // Sidebar edit button
    const saveBtn = document.getElementById('saveBtn');
    const cancelBtn = document.getElementById('cancelBtn');
    const dobInput = document.getElementById('id_date_of_birth');
    const ageInput = document.getElementById('id_age');
    const profilePictureInput = document.getElementById('profilePictureInput');
    const profilePictureImg = document.getElementById('profilePictureImg');
    const deleteProfilePictureBtn = document.getElementById('deleteProfilePictureBtn');

    if (!profileForm) return;

    // Initialize features
    setupFormEditing(profileForm, editBtn || editProfileBtn, saveBtn, cancelBtn);
    setupAgeCalculation(dobInput, ageInput);
    setupProfilePictureUpload(profilePictureInput, profileForm);
    
    // Handle delete profile picture
    if (deleteProfilePictureBtn) {
        deleteProfilePictureBtn.addEventListener('click', function (e) {
            e.preventDefault();
            if (confirm('Are you sure you want to remove your profile picture?')) {
                deleteProfilePicture();
            }
        });
    }
}

// ============================================
// FORM EDITING
// ============================================

function setupFormEditing(form, editButton, saveBtn, cancelBtn) {
    const fieldsToDisable = form.querySelectorAll('input:not([readonly]), select, textarea');
    let isEditing = false;

    // Edit button click handler
<<<<<<< HEAD
    const handleEditClick = function (e) {
        e.preventDefault();
=======
    const handleEditClick = function () {
>>>>>>> c06ad27a4672f35e19d491b909dbda4bac1618ed
        if (!isEditing) {
            enableEditing();
        }
    };

    if (editButton) editButton.addEventListener('click', handleEditClick);
<<<<<<< HEAD
    if (editProfileBtn) editProfileBtn.addEventListener('click', handleEditClick);
=======
>>>>>>> c06ad27a4672f35e19d491b909dbda4bac1618ed

    // Cancel button clicks
    if (cancelBtn) {
        cancelBtn.addEventListener('click', function (e) {
            e.preventDefault();
            if (confirm('Discard all changes?')) {
                disableEditing();
                location.reload();
            }
        });
    }

    // Submit form
    form.addEventListener('submit', function (e) {
        e.preventDefault();
        if (isEditing) {
            submitForm();
        }
    });

    // Enable editing
    function enableEditing() {
        isEditing = true;
        form.classList.add('editing');

        // Enable all fields except readonly ones
        fieldsToDisable.forEach(field => {
            if (!field.hasAttribute('readonly')) {
                field.disabled = false;
            }
        });

        // Scroll to top
        window.scrollTo({ top: 0, behavior: 'smooth' });

        // Show/hide buttons
        editButton && (editButton.style.display = 'none');
        if (saveBtn) saveBtn.disabled = false;
        if (saveBtn) saveBtn.style.display = 'inline-flex';
        if (cancelBtn) cancelBtn.disabled = false;
        if (cancelBtn) cancelBtn.style.display = 'inline-flex';

        showToast('You are now editing your profile', 'info');
    }

    // Disable editing
    function disableEditing() {
        isEditing = false;
        form.classList.remove('editing');

        // Disable all fields
        fieldsToDisable.forEach(field => {
            field.disabled = true;
        });

        // Show/hide buttons
        editButton && (editButton.style.display = 'inline-flex');
        if (saveBtn) saveBtn.style.display = 'none';
        if (cancelBtn) cancelBtn.style.display = 'none';
    }

    // Submit form
    function submitForm() {
        const submitBtn = saveBtn;
        submitBtn.disabled = true;

        // Show loading state
        const originalText = submitBtn.innerHTML;
        submitBtn.innerHTML = '<span class="loading-spinner"></span> Saving...';

        // Submit via fetch
        const formData = new FormData(form);

        fetch(form.action || window.location.href, {
            method: 'POST',
            body: formData,
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            }
        })
            .then(response => {
                if (!response.ok) throw new Error('Network response was not ok');
                return response.text();
            })
            .then(html => {
                showToast('Profile updated successfully!', 'success');
                disableEditing();
                submitBtn.innerHTML = originalText;

                // Reload page after 1 second
                setTimeout(() => {
                    location.reload();
                }, 1000);
            })
            .catch(error => {
                console.error('Form submission error:', error);
                showToast('Error updating profile. Please try again.', 'error');
                submitBtn.innerHTML = originalText;
                submitBtn.disabled = false;
            });
    }
}

// ============================================
// AGE CALCULATION
// ============================================

function setupAgeCalculation(dobInput, ageInput) {
    if (!dobInput || !ageInput) return;

    function calculateAge(dob) {
        if (!dob) return '';
        const birthDate = new Date(dob);
        if (isNaN(birthDate.getTime())) return '';

        const today = new Date();
        let age = today.getFullYear() - birthDate.getFullYear();
        const monthDiff = today.getMonth() - birthDate.getMonth();

        if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birthDate.getDate())) {
            age--;
        }

        return age > 0 ? age : '';
    }

    function updateAge() {
        const dob = dobInput.value;
        ageInput.value = calculateAge(dob);
    }

    dobInput.addEventListener('change', updateAge);
    dobInput.addEventListener('input', updateAge);

    // Initial calculation
    updateAge();

    // Make sure input type is date
    try {
        dobInput.type = 'date';
    } catch (e) {
        // Fallback for older browsers
    }
}

// ============================================
// PROFILE PICTURE UPLOAD
// ============================================

function setupProfilePictureUpload(fileInput, form) {
    if (!fileInput) return;

    const maxFileSize = 2 * 1024 * 1024; // 2MB
    const allowedFormats = ['image/jpeg', 'image/png'];
    const wrapper = document.getElementById('profilePictureWrapper');
    const overlay = document.getElementById('profilePictureOverlay');
    const profileForm = document.getElementById('profilePictureForm');

    // Handle file selection
    fileInput.addEventListener('change', function (e) {
        const file = e.target.files[0];
        if (!file) return;

        // Validate file
        const validation = validateImage(file, maxFileSize, allowedFormats);
        if (!validation.valid) {
            showToast(validation.error, 'error');
            fileInput.value = '';
            return;
        }

        // Show preview
        showImagePreview(file, fileInput);

        // Upload via AJAX
        if (profileForm) {
            uploadProfilePictureAjax(file);
        }
    });

    // Setup drag and drop
    if (wrapper) {
        setupDragAndDrop(wrapper, fileInput, maxFileSize, allowedFormats);
    }
}

function validateImage(file, maxSize, allowedFormats) {
    if (!file) {
        return { valid: false, error: 'No file selected' };
    }

    if (file.size > maxSize) {
        return {
            valid: false,
            error: `File too large. Maximum size is ${formatFileSize(maxSize)}`
        };
    }

    if (!allowedFormats.includes(file.type)) {
        return {
            valid: false,
            error: 'Invalid file format. Only JPG and PNG are allowed.'
        };
    }

    return { valid: true };
}

function showImagePreview(file, input) {
    const reader = new FileReader();

    reader.onload = function (e) {
        const wrapper = document.getElementById('profilePictureWrapper');
        const img = document.getElementById('profilePictureImg');

        if (img) {
            img.src = e.target.result;
            img.style.animation = 'fadeIn 0.3s ease';
        } else if (wrapper) {
            wrapper.innerHTML = `<img src="${e.target.result}" alt="Profile Picture" class="profile-picture-img" id="profilePictureImg" style="animation: fadeIn 0.3s ease;">`;
        }

        // Show delete button if not visible
        let deleteBtn = document.getElementById('deleteProfilePictureBtn');
        if (!deleteBtn && wrapper) {
            const overlay = wrapper.querySelector('.profile-picture-overlay');
            if (overlay) {
                const button = document.createElement('button');
                button.type = 'button';
                button.id = 'deleteProfilePictureBtn';
                button.className = 'delete-icon';
                button.title = 'Remove profile picture';
                button.innerHTML = '<i class="fas fa-trash"></i><span>Remove</span>';
                overlay.appendChild(button);

                button.addEventListener('click', function (e) {
                    e.preventDefault();
                    if (confirm('Are you sure you want to remove your profile picture?')) {
                        deleteProfilePicture();
                    }
                });
            }
        }
    };

    reader.readAsDataURL(file);
}

function uploadProfilePictureAjax(file) {
    const form = new FormData();
    const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;

    form.append('profile_picture', file);
    form.append('csrfmiddlewaretoken', csrfToken);

    // Create a simple progress indication
    const wrapper = document.getElementById('profilePictureWrapper');
    if (wrapper) {
        const overlay = wrapper.querySelector('.profile-picture-overlay');
        if (overlay) {
            const spinner = document.createElement('div');
            spinner.className = 'loading-spinner';
            spinner.style.margin = '0 auto';
            const tempChild = overlay.firstChild;
            overlay.innerHTML = '';
            overlay.appendChild(spinner);

            // Restore after upload
            setTimeout(() => {
                if (tempChild) overlay.appendChild(tempChild);
            }, 2000);
        }
    }

    fetch(window.location.pathname, {
        method: 'POST',
        body: form,
        headers: {
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
        .then(response => {
            if (!response.ok) throw new Error('Upload failed');
            return response.json();
        })
        .then(data => {
            if (data.success) {
                showToast('Profile picture updated successfully!', 'success');
                // Refresh the page to update navbar and profile picture everywhere
                setTimeout(() => {
                    location.reload();
                }, 1500);
            } else {
                showToast(data.error || 'Failed to upload image', 'error');
            }
        })
        .catch(error => {
            console.error('Upload error:', error);
            showToast('Error uploading profile picture. Please try again.', 'error');
        });
}

function deleteProfilePicture() {
    const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;
    const form = new FormData();
    form.append('delete_profile_picture', 'true');
    form.append('csrfmiddlewaretoken', csrfToken);

    fetch(window.location.pathname, {
        method: 'POST',
        body: form,
        headers: {
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
        .then(response => {
            if (!response.ok) throw new Error('Delete failed');
            return response.json();
        })
        .then(data => {
            if (data.success) {
                showToast('Profile picture removed successfully!', 'success');
                // Refresh the page to update navbar and profile picture everywhere
                setTimeout(() => {
                    location.reload();
                }, 1500);
            } else {
                showToast(data.error || 'Failed to delete image', 'error');
            }
        })
        .catch(error => {
            console.error('Delete error:', error);
            showToast('Error deleting profile picture', 'error');
        });
}

function setupDragAndDrop(element, fileInput, maxSize, allowedFormats) {
    // Prevent default drag behaviors
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        element.addEventListener(eventName, preventDefaults, false);
        document.body.addEventListener(eventName, preventDefaults, false);
    });

    // Highlight drop area when item is dragged over it
    ['dragenter', 'dragover'].forEach(eventName => {
        element.addEventListener(eventName, () => {
            element.classList.add('drag-over-active');
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        element.addEventListener(eventName, () => {
            element.classList.remove('drag-over-active');
        }, false);
    });

    // Handle dropped files
    element.addEventListener('drop', function (e) {
        const dt = e.dataTransfer;
        const files = dt.files;

        if (files.length > 0) {
            const file = files[0];
            const validation = validateImage(file, maxSize, allowedFormats);

            if (!validation.valid) {
                showToast(validation.error, 'error');
                return;
            }

            // Set the file input
            fileInput.files = files;

            // Trigger change event
            const event = new Event('change', { bubbles: true });
            fileInput.dispatchEvent(event);
        }
    }, false);
}

function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
}

// ============================================
// TOAST NOTIFICATIONS
// ============================================

function showToast(message, type = 'info', duration = 4000) {
    const container = document.getElementById('profileToastContainer');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `profile-toast toast-${type}`;
    toast.innerHTML = `
        <div style="display: flex; align-items: center; gap: 12px; padding: 14px 16px;">
            <div style="flex: 1;">${escapeHtml(message)}</div>
            <button class="toast-close" style="background: none; border: none; color: inherit; cursor: pointer; font-size: 1.2rem; padding: 0;">
                ×
            </button>
        </div>
    `;

    container.appendChild(toast);

    // Auto-remove after duration
    const timeoutId = setTimeout(() => {
        if (toast.parentElement) {
            toast.classList.add('remove');
            setTimeout(() => toast.remove(), 300);
        }
    }, duration);

    // Close button
    const closeBtn = toast.querySelector('.toast-close');
    if (closeBtn) {
        closeBtn.addEventListener('click', () => {
            clearTimeout(timeoutId);
            toast.classList.add('remove');
            setTimeout(() => toast.remove(), 300);
        });
    }
}

// ============================================
// UTILITY FUNCTIONS
// ============================================

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
}

function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

// Add fade in/out animations
const style = document.createElement('style');
style.textContent = `
    @keyframes fadeIn {
        from {
            opacity: 0;
            transform: scale(0.95);
        }
        to {
            opacity: 1;
            transform: scale(1);
        }
    }

    @keyframes fadeOut {
        from {
            opacity: 1;
            transform: scale(1);
        }
        to {
            opacity: 0;
            transform: scale(0.95);
        }
    }

    .profile-picture-img {
        animation: fadeIn 0.3s ease !important;
    }
`;
document.head.appendChild(style);
