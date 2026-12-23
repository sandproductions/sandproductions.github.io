const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* Accueil : le nom du projet suit la vidéo, et chaque nom mène à son passage */
const hero = document.getElementById('hero');
if (hero) {
  const buttons = [...document.querySelectorAll('#chapters button')];
  const toggle = document.getElementById('toggle');
  const starts = buttons.map(b => +b.dataset.start);
  const ends = [...starts.slice(1), +hero.dataset.end];
  const now = Object.assign(document.createElement('span'), { className: 'now' });
  now.setAttribute('aria-hidden', 'true');
  document.querySelector('.reel').append(now);

  const draw = () => {
    const t = hero.currentTime;
    let on = 0;
    starts.forEach((s, i) => { if (t >= s - 0.02) on = i; });
    buttons.forEach((b, i) => {
      b.classList.toggle('on', i === on);
      const p = i < on ? 1 : i > on ? 0 : Math.min(1, (t - starts[i]) / (ends[i] - starts[i]));
      b.style.setProperty('--p', p.toFixed(3));
    });
    if (now.textContent !== buttons[on].textContent) now.textContent = buttons[on].textContent;
  };
  const tick = () => { draw(); if (!hero.paused) requestAnimationFrame(tick); };
  const label = () => {
    toggle.classList.toggle('paused', hero.paused);
    toggle.setAttribute('aria-label', hero.paused ? toggle.dataset.play : toggle.dataset.pause);
  };
  hero.addEventListener('play', () => { label(); tick(); });
  hero.addEventListener('pause', label);
  hero.addEventListener('seeked', draw);
  toggle.addEventListener('click', () => hero.paused ? hero.play() : hero.pause());
  buttons.forEach((b, i) => b.addEventListener('click', () => {
    hero.currentTime = starts[i] + 0.03;
    hero.play().catch(() => {});
  }));
  if (calm) { hero.removeAttribute('autoplay'); hero.pause(); }
  else hero.play().catch(() => {});
  label(); tick();
}

/* Films : un court extrait joue au survol ou au clavier */
if (!calm && matchMedia('(hover: hover)').matches) {
  document.querySelectorAll('.film').forEach(card => {
    const v = card.querySelector('video');
    const start = () => {
      if (!v.src) v.src = v.dataset.src;
      v.play().then(() => card.classList.add('playing')).catch(() => {});
    };
    const stop = () => { card.classList.remove('playing'); v.pause(); };
    card.addEventListener('mouseenter', start);
    card.addEventListener('mouseleave', stop);
    card.addEventListener('focusin', start);
    card.addEventListener('focusout', stop);
  });
}

/* Boucles muettes : elles jouent seulement quand on les voit */
if (!calm) {
  const seen = new IntersectionObserver(list => list.forEach(e =>
    e.isIntersecting ? e.target.play().catch(() => {}) : e.target.pause()), { threshold: 0.25 });
  document.querySelectorAll('video.loop').forEach(v => seen.observe(v));
}

/* Formulaire : service en ligne si configuré, sinon courriel déjà rempli */
const form = document.getElementById('form');
if (form) form.addEventListener('submit', async e => {
  e.preventDefault();
  const d = new FormData(form);
  const note = form.querySelector('.note');
  if (!form.dataset.endpoint) {
    const body = `${d.get('message')}\n\n${d.get('name')}\n${d.get('email')}`;
    location.href = `mailto:${form.dataset.to}?subject=${encodeURIComponent(`${form.dataset.subject} (${d.get('kind')})`)}&body=${encodeURIComponent(body)}`;
    return;
  }
  try {
    const r = await fetch(form.dataset.endpoint, { method: 'POST', body: d, headers: { Accept: 'application/json' } });
    if (!r.ok) throw 0;
    form.reset();
    note.textContent = form.dataset.sent;
  } catch { note.textContent = form.dataset.fail; }
});
