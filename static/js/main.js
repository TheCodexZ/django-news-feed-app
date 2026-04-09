

document.addEventListener('DOMContentLoaded', () => {

  // ── Hamburger ───────────────────────────────────────────
  const hamburger = document.getElementById('hamburger');
  const mobileDrawer = document.getElementById('mobileDrawer');

  hamburger?.addEventListener('click', () => {
    const open = mobileDrawer?.classList.toggle('open');
    const spans = hamburger.querySelectorAll('span');
    if (open) {
      spans[0].style.transform = 'rotate(45deg) translate(5px,5px)';
      spans[1].style.opacity   = '0';
      spans[2].style.transform = 'rotate(-45deg) translate(5px,-5px)';
    } else {
      spans[0].style.transform = '';
      spans[1].style.opacity   = '';
      spans[2].style.transform = '';
    }
  });

  // ------- Login-required modal -------
  const modal = document.getElementById('loginModal');
  const modalClose = document.getElementById('modalClose');

  function openModal() { modal?.classList.add('active'); }
  function closeModal() { modal?.classList.remove('active'); }

  modalClose?.addEventListener('click', closeModal);
  modal?.addEventListener('click', e => { if (e.target === modal) closeModal(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') closeModal(); });

  // ------ Like buttons --------
  document.querySelectorAll('.like-btn').forEach(btn => {
    btn.addEventListener('click', async function () {
      if (this.dataset.auth !== 'yes') { openModal(); return; }

      const id  = this.dataset.id;
      const res = await fetch(`/like/${id}/`, {
        method: 'POST',
        headers: { 'X-CSRFToken': getCookie('csrftoken') },
      });

      if (!res.ok) return;
      const { liked, count } = await res.json();

      const countEl = this.querySelector('.like-count');
      if (countEl) countEl.textContent = count;

      const svg = this.querySelector('svg');
      if (liked) {
        this.classList.add('liked');
        svg?.setAttribute('fill', 'currentColor');
        pop(this);
      } else {
        this.classList.remove('liked');
        svg?.setAttribute('fill', 'none');
      }
    });
  });

  // ------ Comment buttons ------
  document.querySelectorAll('.comment-btn').forEach(btn => {
    btn.addEventListener('click', function () {
      if (this.dataset.auth !== 'yes') { openModal(); return; }
      const url = this.dataset.url;
      if (url) window.location.href = url;
    });
  });

  // ------- Share buttons -------
  document.querySelectorAll('.share-btn').forEach(btn => {
    btn.addEventListener('click', function () {
      const url = this.dataset.url || window.location.href;
      if (navigator.share) {
        navigator.share({ title: document.title, url }).catch(() => copyUrl(url));
      } else {
        copyUrl(url);
      }
    });
  });

  function copyUrl(url) {
    navigator.clipboard.writeText(url)
      .then(showToast)
      .catch(() => {
        // Fallback for older browsers
        const ta = Object.assign(document.createElement('textarea'), { value: url });
        ta.style.position = 'fixed'; ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        document.body.removeChild(ta);
        showToast();
      });
  }

  function showToast() {
    const t = document.getElementById('shareToast');
    if (!t) return;
    t.classList.add('show');
    setTimeout(() => t.classList.remove('show'), 2600);
  }

  function pop(el) {
    el.style.transform = 'scale(1.18)';
    setTimeout(() => { el.style.transform = ''; }, 180);
  }

  // ── Auto-dismiss flash messages ---------
  document.querySelectorAll('.flash').forEach(el => {
    setTimeout(() => {
      el.style.transition = 'opacity .5s';
      el.style.opacity    = '0';
      setTimeout(() => el.remove(), 520);
    }, 4200);
  });

  // ------ Lazy-image fade-in -------
  document.querySelectorAll('img[loading="lazy"]').forEach(img => {
    img.style.opacity    = '0';
    img.style.transition = 'opacity .4s ease';
    const done = () => { img.style.opacity = '1'; };
    if (img.complete) { done(); } else { img.addEventListener('load', done); }
  });

  //----- CSRF helper -------
  function getCookie(name) {
    return document.cookie.split(';')
      .map(c => c.trim().split('='))
      .find(([k]) => k === name)?.[1] ?? null;
  }

});
