// ─── Sidebar Toggle ───────────────────────────────────────────────
const sidebar     = document.getElementById('sidebar');
const mainWrapper = document.getElementById('mainWrapper');
const toggleBtn   = document.getElementById('toggleBtn');

toggleBtn?.addEventListener('click', () => {
  if (window.innerWidth <= 768) {
    sidebar.classList.toggle('mobile-open');
  } else {
    sidebar.classList.toggle('collapsed');
    mainWrapper.classList.toggle('expanded');
  }
});

document.addEventListener('click', (e) => {
  if (window.innerWidth <= 768 && sidebar.classList.contains('mobile-open')) {
    if (!sidebar.contains(e.target) && !toggleBtn.contains(e.target)) {
      sidebar.classList.remove('mobile-open');
    }
  }
});

// ─── Tab System ───────────────────────────────────────────────────
document.querySelectorAll('.custom-tab').forEach(tab => {
  tab.addEventListener('click', () => {
    const target = tab.dataset.target;
    document.querySelectorAll('.custom-tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
    tab.classList.add('active');
    document.getElementById(target)?.classList.add('active');
  });
});

// ─── Counter Animation ────────────────────────────────────────────
function animateCounters() {
  document.querySelectorAll('[data-count]').forEach(el => {
    const target = parseInt(el.dataset.count);
    const dur    = 1400;
    const step   = Math.ceil(target / (dur / 16));
    let current  = 0;
    const timer  = setInterval(() => {
      current = Math.min(current + step, target);
      el.textContent = current.toLocaleString('id-ID');
      if (current >= target) clearInterval(timer);
    }, 16);
  });
}

document.addEventListener('DOMContentLoaded', animateCounters);

// ─── Chart.js Global Defaults ────────────────────────────────────
if (typeof Chart !== 'undefined') {
  Chart.defaults.font.family  = "'Plus Jakarta Sans', sans-serif";
  Chart.defaults.font.size    = 12;
  Chart.defaults.color        = '#7b82a8';
  Chart.defaults.borderColor  = 'rgba(255,255,255,.06)';
  Chart.defaults.plugins.legend.labels.boxWidth  = 10;
  Chart.defaults.plugins.legend.labels.boxHeight = 10;
  Chart.defaults.plugins.legend.labels.padding   = 18;
  Chart.defaults.plugins.tooltip.padding         = 12;
  Chart.defaults.plugins.tooltip.cornerRadius    = 10;
  Chart.defaults.plugins.tooltip.backgroundColor = 'rgba(15,17,23,.95)';
  Chart.defaults.plugins.tooltip.borderColor     = 'rgba(255,255,255,.1)';
  Chart.defaults.plugins.tooltip.borderWidth     = 1;
  Chart.defaults.plugins.tooltip.titleColor      = '#e8eaf6';
  Chart.defaults.plugins.tooltip.bodyColor       = '#7b82a8';
}

// ─── Theme-aware Chart.js update ─────────────────────────────────────
function updateChartColors() {
    // Get current theme
    const theme = document.documentElement.getAttribute('data-theme') || 'dark';
    
    // Update Chart.js defaults based on theme
    if (typeof Chart !== 'undefined') {
        if (theme === 'light') {
            Chart.defaults.color = '#6c757d';
            Chart.defaults.borderColor = 'rgba(0,0,0,.06)';
            Chart.defaults.plugins.legend.labels.color = '#6c757d';
            Chart.defaults.plugins.tooltip.backgroundColor = 'rgba(255,255,255,.95)';
            Chart.defaults.plugins.tooltip.titleColor = '#1a1a2e';
            Chart.defaults.plugins.tooltip.bodyColor = '#6c757d';
            Chart.defaults.plugins.tooltip.borderColor = 'rgba(0,0,0,.1)';
        } else {
            Chart.defaults.color = '#7b82a8';
            Chart.defaults.borderColor = 'rgba(255,255,255,.06)';
            Chart.defaults.plugins.legend.labels.color = '#7b82a8';
            Chart.defaults.plugins.tooltip.backgroundColor = 'rgba(15,17,23,.95)';
            Chart.defaults.plugins.tooltip.titleColor = '#e8eaf6';
            Chart.defaults.plugins.tooltip.bodyColor = '#7b82a8';
            Chart.defaults.plugins.tooltip.borderColor = 'rgba(255,255,255,.1)';
        }
    }
}

// Call on theme change
const observer = new MutationObserver(function(mutations) {
    mutations.forEach(function(mutation) {
        if (mutation.attributeName === 'data-theme') {
            updateChartColors();
            // Optional: refresh all charts here if needed
        }
    });
});

observer.observe(document.documentElement, { attributes: true });
updateChartColors();