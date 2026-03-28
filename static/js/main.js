/* AniDex - Main JS | Developed by Shubham Narware */

document.addEventListener('DOMContentLoaded', () => {

  /* ── AUTO-DISMISS ALERTS ── */
  document.querySelectorAll('.alert').forEach(a => {
    setTimeout(() => { if (a.parentNode) a.remove(); }, 5000);
  });

  /* ── NAVBAR SCROLL EFFECT ── */
  const nav = document.querySelector('.navbar');
  if (nav) {
    window.addEventListener('scroll', () => {
      nav.style.background = window.scrollY > 40
        ? 'rgba(8,11,20,0.98)' : 'rgba(8,11,20,0.92)';
    }, { passive: true });
  }

  /* ── WATCHLIST AJAX TOGGLE ── */
  document.querySelectorAll('form[action*="watchlist"]').forEach(form => {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const btn = form.querySelector('button');
      const res = await fetch(form.action, {
        method: 'POST',
        headers: { 'X-CSRFToken': getCsrf(), 'X-Requested-With': 'XMLHttpRequest' },
      });
      if (res.ok) {
        const data = await res.json();
        if (data.status === 'added') {
          btn.innerHTML = '<i class="fa fa-check"></i> In My List';
          btn.classList.add('in-list');
        } else {
          btn.innerHTML = '<i class="fa fa-plus"></i> Add to List';
          btn.classList.remove('in-list');
        }
      }
    });
  });

  /* ── SCROLL-IN ANIMATIONS ── */
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.style.opacity = '1';
        e.target.style.transform = 'translateY(0)';
        observer.unobserve(e.target);
      }
    });
  }, { threshold: 0.08 });

  document.querySelectorAll('.anime-card, .trending-item, .mood-card, .plan-card, .feature-card').forEach((el, i) => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(18px)';
    el.style.transition = `opacity 0.45s ease ${i * 0.04}s, transform 0.45s ease ${i * 0.04}s, border-color 0.25s`;
    observer.observe(el);
  });

  /* ── EPISODE SIDEBAR ACTIVE SCROLL ── */
  const activeEp = document.querySelector('.ep-sidebar-item.active');
  if (activeEp) {
    activeEp.scrollIntoView({ block: 'center', behavior: 'smooth' });
  }

  /* ── WATCH HISTORY SAVE (save progress every 10s) ── */
  const video = document.querySelector('video.video-player');
  if (video) {
    setInterval(() => {
      const progress = Math.floor(video.currentTime);
      if (progress > 0) {
        const csrfEl = document.querySelector('[name=csrfmiddlewaretoken]');
        const csrf = csrfEl ? csrfEl.value : getCsrf();
        fetch(window.location.pathname + 'progress/', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrf },
          body: JSON.stringify({ progress }),
        }).catch(() => {});
      }
    }, 10000);
  }
});

function getCsrf() {
  const c = document.cookie.split(';').find(c => c.trim().startsWith('csrftoken='));
  return c ? c.split('=')[1] : '';
}
