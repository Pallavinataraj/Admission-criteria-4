// Main JavaScript file for NAAC Automation Website

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth'
                });
            }
        });
    });

    // Form validation
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!form.checkValidity()) {
                e.preventDefault();
                e.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });

    // Gallery image lazy loading
    const images = document.querySelectorAll('img[data-src]');
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.classList.remove('lazy');
                imageObserver.unobserve(img);
            }
        });
    });

    images.forEach(img => imageObserver.observe(img));

    // Chart.js initialization for placement page
    if (document.getElementById('placementChart')) {
        // Chart initialization is handled in the template
    }

    // Admin dashboard interactions
    if (document.querySelector('.admin-dashboard')) {
        // Add admin-specific JavaScript here
    }
});

// Firebase Auth state observer
function initFirebaseAuth() {
    import("https://www.gstatic.com/firebasejs/9.22.0/firebase-auth.js").then(({ onAuthStateChanged, signOut }) => {
        onAuthStateChanged(window.auth, (user) => {
            const authNav = document.getElementById('auth-nav');
            if (user) {
                // User is signed in
                console.log('User signed in:', user.email);
                authNav.innerHTML = `
                    <li class="nav-item"><a class="nav-link" href="/admin">Admin</a></li>
                    <li class="nav-item"><a class="nav-link" href="#" id="logout-btn">Logout</a></li>
                `;
                document.getElementById('logout-btn').addEventListener('click', async (e) => {
                    e.preventDefault();
                    try {
                        await signOut(window.auth);
                        window.location.href = '/';
                    } catch (error) {
                        console.error('Logout error:', error);
                    }
                });
            } else {
                // User is signed out
                console.log('User signed out');
                authNav.innerHTML = `
                    <li class="nav-item"><a class="nav-link" href="/login">Login</a></li>
                `;
            }
        });
    });
}

// Utility functions
function showAlert(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    document.querySelector('main').prepend(alertDiv);

    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}

function formatDate(date) {
    return new Date(date).toLocaleDateString('en-IN', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

function formatCurrency(amount) {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR'
    }).format(amount);
}

// Export functions for global use
window.showAlert = showAlert;
window.formatDate = formatDate;
window.formatCurrency = formatCurrency;
