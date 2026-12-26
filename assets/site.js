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

/* Défilement : chaque section connaît sa progression, adoucie d'une image à l'autre */
const clamp = x => Math.min(1, Math.max(0, x));
const tracks = [...document.querySelectorAll('[data-track]')].map(el => ({ el, now: null }));
const intro = document.querySelector('.intro');
const introShots = intro ? [...intro.querySelectorAll('.bg')] : [];
const setStep = p => {
  const s = p < .14 ? 0 : p < .37 ? 1 : p < .6 ? 2 : p < .8 ? 3 : 4;
  if (intro.dataset.step === String(s)) return;
  intro.dataset.step = s;
  introShots.forEach((x, k) => x.classList.toggle('on', k < s));
};
const svcs = [...document.querySelectorAll('.story .pin, .svc, .do + .contact')];
let running = false;
const frame = () => {
  const H = innerHeight;
  let busy = false;
  const all = tracks.map(t => t.el.getBoundingClientRect());
  tracks.forEach((t, k) => {
    const r = all[k];
    const goal = { p: clamp(-r.top / Math.max(1, r.height - H)), e: clamp((H - r.top) / H), v: clamp((H - r.top) / (H + r.height)) };
    if (!t.now || calm) t.now = goal;
    else for (const key in goal) {
      const d = goal[key] - t.now[key];
      if (Math.abs(d) < .0004) t.now[key] = goal[key];
      else { t.now[key] += d * .14; busy = true; }
    }
    for (const key in goal) t.el.style.setProperty('--' + key, t.now[key].toFixed(4));
    if (t.el === intro) setStep(goal.p);
  });
  /* Services : chaque panneau recule à mesure que le suivant le recouvre */
  if (!calm) svcs.slice(1).map(x => clamp(1 - x.getBoundingClientRect().top / H))
    .forEach((c, i) => svcs[i].style.setProperty('--c', c.toFixed(4)));
  running = busy;
  if (busy) requestAnimationFrame(frame);
};
const wake = () => { if (!running) { running = true; requestAnimationFrame(frame); } };
if (tracks.length) {
  addEventListener('scroll', wake, { passive: true });
  addEventListener('resize', wake);
  wake();
}
/* À propos : la bande avance avec le défilement (souris), ou se balaie du doigt */
const act = document.querySelector('.act');
if (act) {
  const row = act.querySelector('.act-row');
  const move = act.querySelector('.act-move');
  const wide = matchMedia('(min-width: 761px) and (hover: hover) and (pointer: fine)');
  const fit = () => {
    const slide = wide.matches && !calm;
    act.classList.toggle('slide', slide);
    slide ? row.removeAttribute('tabindex') : row.setAttribute('tabindex', '0');
    act.style.setProperty('--travel', slide ? Math.max(0, move.offsetWidth - document.documentElement.clientWidth) + 'px' : '0px');
    wake();
  };
  fit();
  addEventListener('resize', fit);
  document.fonts.ready.then(fit);
  new IntersectionObserver(([e], o) => {
    if (!e.isIntersecting) return;
    act.querySelectorAll('img').forEach(x => { x.loading = 'eager'; });
    o.disconnect();
  }, { rootMargin: '120% 0px' }).observe(act);
}

/* En-tête : il s'efface en descendant et revient en remontant */
const top_ = document.querySelector('.top');
const index_ = document.querySelector('.index');
let last = scrollY;
const shrink = () => top_.classList.toggle('small', scrollY > innerHeight * .25);
shrink();
addEventListener('scroll', () => {
  const y = scrollY;
  shrink();
  if (Math.abs(y - last) < 6) return;
  top_.classList.toggle('away', y > last && y > 160 && !top_.classList.contains('open'));
  if (!index_) top_.classList.toggle('solid', y > innerHeight * .8);
  last = y;
}, { passive: true });

/* Menu déroulant */
const burger = document.querySelector('.burger');
const menu = open => {
  top_.classList.toggle('open', open);
  burger.setAttribute('aria-expanded', open);
};
burger.addEventListener('click', () => menu(!top_.classList.contains('open')));
top_.addEventListener('click', e => { if (e.target === top_ || e.target.closest('nav a')) menu(false); });
top_.addEventListener('focusout', e => { if (e.relatedTarget && !top_.contains(e.relatedTarget)) menu(false); });
addEventListener('keydown', e => {
  if (e.key === 'Escape' && top_.classList.contains('open')) { menu(false); burger.focus(); }
});

/* Apparitions */
const rise = new IntersectionObserver(list => list.forEach(e => {
  if (e.isIntersecting) { e.target.classList.add('in'); rise.unobserve(e.target); }
}), { rootMargin: '0px 0px -4% 0px' });
document.querySelectorAll('.rise').forEach(x => rise.observe(x));

/* Fonds vidéo : chargés à l'approche, en pause hors de l'écran */
if (!calm) {
  const small = matchMedia('(max-width: 760px) and (orientation: portrait)').matches;
  const fetch_ = (box, v) => {
    if (v.src) return;
    v.addEventListener('playing', () => box.classList.add('live'), { once: true });
    v.addEventListener('canplay', () => { if (box.seen) v.play().catch(() => {}); });
    v.src = small ? v.dataset.m : v.dataset.src;
  };
  const load = new IntersectionObserver(list => list.forEach(e => {
    if (e.isIntersecting) fetch_(e.target, e.target.querySelector('video'));
  }), { rootMargin: '80% 0px' });
  const show = new IntersectionObserver(list => list.forEach(e => {
    const v = e.target.querySelector('video');
    e.target.seen = e.isIntersecting;
    if (!e.isIntersecting) { v.pause(); return; }
    fetch_(e.target, v);
    v.play().catch(() => {});
  }), { threshold: .01 });
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) document.querySelectorAll('.bg').forEach(x => { if (x.seen) x.querySelector('video').play().catch(() => {}); });
  });
  document.querySelectorAll('.bg').forEach(x => { load.observe(x); show.observe(x); });
}

/* Réalisations : le projet à l'écran s'allume dans la liste */
const index = document.querySelector('.index');
if (index) {
  const links = [...index.querySelectorAll('a')];
  const seen = new IntersectionObserver(list => list.forEach(e => {
    e.target.classList.toggle('now-on', e.isIntersecting);
    if (e.isIntersecting) links.forEach(a => a.classList.toggle('on', a.hash === '#' + e.target.id));
  }), { threshold: .55 });
  document.querySelectorAll('.work').forEach(x => seen.observe(x));
  const low = new Set();
  const bottom = new IntersectionObserver(list => {
    list.forEach(e => {
      e.isIntersecting ? low.add(e.target) : low.delete(e.target);
      if (e.isIntersecting) e.target.classList.add('now-on');
    });
    index.classList.toggle('off', low.size > 0);
    top_.classList.toggle('solid', low.size > 0);
  }, { threshold: .15 });
  bottom.observe(document.querySelector('.end'));
  bottom.observe(document.querySelector('footer'));
}

/* Cinéma : le film au complet, avec le son */
const cinema = document.getElementById('cinema');
if (cinema) {
  const screen_ = cinema.querySelector('.screen');
  const tabs = cinema.querySelector('.tabs');
  const put = f => {
    let el;
    if (f.yt) {
      el = document.createElement('iframe');
      el.src = `https://www.youtube-nocookie.com/embed/${f.yt}?rel=0&autoplay=1`;
      el.allow = 'autoplay; fullscreen; picture-in-picture';
      el.allowFullscreen = true;
      el.title = f.label;
    } else {
      el = document.createElement('video');
      Object.assign(el, { src: `/media/films/${f.src}.mp4`, controls: true, playsInline: true, poster: `/media/img/${f.src}.jpg` });
    }
    screen_.replaceChildren(el);
    if (el.play) el.play().catch(() => {});
  };
  document.querySelectorAll('[data-films]').forEach(a => a.addEventListener('click', e => {
    if (e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    const films = JSON.parse(a.dataset.films);
    cinema.setAttribute('aria-label', a.dataset.title);
    tabs.replaceChildren(...(films.length > 1 ? films.map((f, i) => {
      const b = Object.assign(document.createElement('button'), { type: 'button', textContent: f.label });
      b.setAttribute('aria-pressed', i === 0);
      b.addEventListener('click', () => {
        [...tabs.children].forEach(x => x.setAttribute('aria-pressed', x === b));
        put(f);
      });
      return b;
    }) : []));
    cinema.showModal();
    put(films[0]);
  }));
  cinema.querySelector('.x').addEventListener('click', () => cinema.close());
  cinema.addEventListener('close', () => screen_.replaceChildren());
}

/* Boucles muettes : elles jouent seulement quand on les voit */
if (!calm) {
  const seen = new IntersectionObserver(list => list.forEach(e =>
    e.isIntersecting ? e.target.play().catch(() => {}) : e.target.pause()), { threshold: 0.25 });
  document.querySelectorAll('video.loop').forEach(v => seen.observe(v));
}

/* Formulaire : une question à la fois ; service en ligne si configuré, sinon courriel déjà rempli */
const form = document.getElementById('form');
if (form) {
  const sheet = document.getElementById('sheet');
  const steps = [...form.querySelectorAll('.step')];
  const back = form.querySelector('.back');
  const go_ = form.querySelector('[type=submit]');
  const done = form.querySelector('.done');
  let at = 0;
  const show = i => {
    at = i;
    done.textContent = '';
    steps.forEach((s, k) => s.classList.toggle('on', k === i));
    form.querySelector('.bar').style.setProperty('--s', (i + 1) / steps.length);
    back.hidden = i === 0;
    go_.textContent = i === steps.length - 1 ? go_.dataset.send : go_.dataset.next;
    const f = steps[i].querySelector('input:checked') || steps[i].querySelector('input, textarea');
    f.focus({ preventScroll: true });
  };
  document.querySelectorAll('[data-ask]').forEach(a => a.addEventListener('click', e => { e.preventDefault(); sheet.showModal(); show(at); }));
  form.querySelector('.x').addEventListener('click', () => sheet.close());
  back.addEventListener('click', () => show(at - 1));
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const bad = [...steps[at].querySelectorAll('input, textarea')].find(f => !f.checkValidity());
    if (bad) { bad.reportValidity(); return; }
    if (at < steps.length - 1) { show(at + 1); return; }
    const d = new FormData(form);
    if (!form.dataset.endpoint) {
      const body = `${d.get('message')}\n\n${d.get('name')}\n${d.get('email')}`;
      location.href = `mailto:${form.dataset.to}?subject=${encodeURIComponent(`${form.dataset.subject} (${d.get('kind')})`)}&body=${encodeURIComponent(body)}`;
      return;
    }
    try {
      const r = await fetch(form.dataset.endpoint, { method: 'POST', body: d, headers: { Accept: 'application/json' } });
      if (!r.ok) throw 0;
      form.reset();
      show(0);
      done.textContent = form.dataset.sent;
    } catch { done.textContent = form.dataset.fail; }
  });
}
