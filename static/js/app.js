/**
 * CareerAI — Nexus Design System · Frontend Enhancements
 * Vanilla JS — no backend modifications
 */

document.addEventListener('DOMContentLoaded', () => {
    initSidebarToggle();
    initRippleEffect();
    initAnimatedCounters();
    initScrollReveal();
    initToastSystem();
    initProgressBarAnimation();
    initNavbarScroll();
    initMobileMenu();
});

/* ─── Sidebar Collapse / Mobile Toggle ─────────────────────────── */
function initSidebarToggle() {
    const sidebar = document.getElementById('sidebar');
    const togglers = document.querySelectorAll('.navbar-toggler');
    
    if (sidebar) {
        togglers.forEach(toggler => {
            toggler.addEventListener('click', () => {
                if (window.innerWidth <= 991) {
                    sidebar.classList.toggle('show');
                    let overlay = document.querySelector('.sidebar-overlay');
                    if (!overlay) {
                        overlay = document.createElement('div');
                        overlay.className = 'sidebar-overlay';
                        overlay.style.cssText = 'position:fixed;inset:0;background:rgba(11,15,25,0.6);z-index:1035;opacity:0;transition:opacity 0.3s ease;';
                        document.body.appendChild(overlay);
                        overlay.addEventListener('click', () => {
                            sidebar.classList.remove('show');
                            overlay.style.opacity = '0';
                            setTimeout(() => overlay.remove(), 300);
                        });
                    }
                    requestAnimationFrame(() => overlay.style.opacity = '1');
                } else {
                    document.body.classList.toggle('sidebar-collapsed');
                }
            });
        });
    }
}

/* ─── Button Ripple Effect ─────────────────────────────────────── */
function initRippleEffect() {
    document.addEventListener('mousedown', (e) => {
        const btn = e.target.closest('.btn');
        if (!btn) return;
        
        const rect = btn.getBoundingClientRect();
        const x = ((e.clientX - rect.left) / rect.width * 100).toFixed(0);
        const y = ((e.clientY - rect.top) / rect.height * 100).toFixed(0);
        
        btn.style.setProperty('--ripple-x', x + '%');
        btn.style.setProperty('--ripple-y', y + '%');
    });
}

/* ─── Animated Number Counters ─────────────────────────────────── */
function initAnimatedCounters() {
    const counters = document.querySelectorAll('.stat-card h3, .nx-metric-value, .display-3');
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                animateCounter(entry.target);
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.3 });
    
    counters.forEach(counter => {
        const text = counter.textContent.trim();
        const match = text.match(/^([+\-]?)(\d+\.?\d*)(.*)/);
        if (match) {
            counter.dataset.prefix = match[1] || '';
            counter.dataset.value = match[2];
            counter.dataset.suffix = match[3] || '';
            counter.textContent = match[1] + '0' + match[3];
            observer.observe(counter);
        }
    });
}

function animateCounter(el) {
    const target = parseFloat(el.dataset.value);
    const prefix = el.dataset.prefix || '';
    const suffix = el.dataset.suffix || '';
    const duration = 1000;
    const startTime = performance.now();
    const isFloat = target % 1 !== 0;
    
    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);
        const current = eased * target;
        
        el.textContent = prefix + (isFloat ? current.toFixed(1) : Math.floor(current)) + suffix;
        
        if (progress < 1) {
            requestAnimationFrame(update);
        } else {
            el.textContent = prefix + (isFloat ? target.toFixed(1) : target) + suffix;
        }
    }
    
    requestAnimationFrame(update);
}

/* ─── Scroll Reveal ────────────────────────────────────────────── */
function initScrollReveal() {
    const elements = document.querySelectorAll('.nx-reveal, .card, .nx-feature-card, .nx-timeline-item, .timeline-item');
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('revealed');
                entry.target.style.animation = 'fadeInUp 0.5s cubic-bezier(0.16, 1, 0.3, 1) both';
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.08, rootMargin: '0px 0px -20px 0px' });
    
    elements.forEach((el, i) => {
        if (!el.classList.contains('nx-reveal')) {
            el.style.opacity = '0';
        }
        el.style.animationDelay = `${Math.min(i * 0.04, 0.4)}s`;
        observer.observe(el);
    });
}

/* ─── Toast Notification System ────────────────────────────────── */
function initToastSystem() {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.transition = 'all 0.5s cubic-bezier(0.16, 1, 0.3, 1)';
            alert.style.opacity = '0';
            alert.style.transform = 'translateY(-10px)';
            setTimeout(() => alert.remove(), 500);
        }, 5000);
    });
}

window.showToast = function(message, type = 'info') {
    let container = document.querySelector('.toast-container');
    if (!container) {
        container = document.createElement('div');
        container.className = 'toast-container';
        document.body.appendChild(container);
    }
    
    const icons = { success: 'bi-check-circle-fill', error: 'bi-exclamation-triangle-fill', warning: 'bi-exclamation-circle-fill', info: 'bi-info-circle-fill' };
    const colors = { success: 'var(--success)', error: 'var(--danger)', warning: 'var(--warning)', info: 'var(--info)' };
    
    const toast = document.createElement('div');
    toast.style.cssText = `
        background: var(--bg-surface-raised); border: 1px solid var(--border);
        border-radius: var(--radius-md); padding: 0.75rem 1rem;
        display: flex; align-items: center; gap: 0.625rem;
        box-shadow: var(--shadow-lg); color: var(--text-primary);
        font-size: 0.8125rem; font-weight: 500;
        animation: fadeInUp 0.4s cubic-bezier(0.16, 1, 0.3, 1); margin-bottom: 0.5rem;
        min-width: 260px; max-width: 360px;
    `;
    toast.innerHTML = `<i class="bi ${icons[type]}" style="color: ${colors[type]}; font-size: 1rem;"></i><span>${message}</span>`;
    container.appendChild(toast);
    
    setTimeout(() => {
        toast.style.transition = 'all 0.4s ease';
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(20px)';
        setTimeout(() => toast.remove(), 400);
    }, 4000);
};

/* ─── Animated Progress Bars ───────────────────────────────────── */
function initProgressBarAnimation() {
    const bars = document.querySelectorAll('.progress-bar');
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const bar = entry.target;
                const width = bar.style.width;
                bar.style.width = '0%';
                requestAnimationFrame(() => {
                    requestAnimationFrame(() => {
                        bar.style.width = width;
                    });
                });
                observer.unobserve(bar);
            }
        });
    }, { threshold: 0.1 });
    
    bars.forEach(bar => observer.observe(bar));
}

/* ─── Navbar on Scroll ─────────────────────────────────────────── */
function initNavbarScroll() {
    const navbar = document.querySelector('.nx-navbar');
    if (!navbar) return;
    
    let ticking = false;
    window.addEventListener('scroll', () => {
        if (!ticking) {
            requestAnimationFrame(() => {
                if (window.scrollY > 10) {
                    navbar.style.borderBottomColor = 'rgba(148,163,184,0.12)';
                    navbar.style.background = 'rgba(18, 24, 38, 0.95)';
                } else {
                    navbar.style.borderBottomColor = '';
                    navbar.style.background = '';
                }
                ticking = false;
            });
            ticking = true;
        }
    });
}

/* ─── Mobile Menu ──────────────────────────────────────────────── */
function initMobileMenu() {
    const sidebarLinks = document.querySelectorAll('.sidebar-link');
    const sidebar = document.getElementById('sidebar');
    
    if (window.innerWidth <= 991 && sidebar) {
        sidebarLinks.forEach(link => {
            link.addEventListener('click', () => {
                sidebar.classList.remove('show');
                const overlay = document.querySelector('.sidebar-overlay');
                if (overlay) {
                    overlay.style.opacity = '0';
                    setTimeout(() => overlay.remove(), 300);
                }
            });
        });
    }
}
