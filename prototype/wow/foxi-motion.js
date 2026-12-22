/* Фокси MOTION — второй слой WOW-эффектов поверх foxi-wow.js (сессия 26.10.2026).
   ПРАВИЛО ВЛАДЕЛЬЦА: вёрстку, тексты, цвета и живого маскота НЕ трогаем,
   только оживляем существующие элементы:
     1. объёмные кнопки (глубина, нажатие, блик, рябь, вылет букв);
     2. заголовки h2 — слова поднимаются по очереди;
     3. плашки над заголовками — «выпрыгивают»;
     4. 3D-вход карточек (усиливает wow-reveal) + подсветка под курсором и наклон;
     5. параллакс фото внутри рамок;
     7. шапка: слоган уплывает и тает при прокрутке;
     8. видео-отзывы «выпрямляются» из наклона (Container Scroll);
     9. счётчики цен и рейтинга;
    10. полоса прогресса, курсор-кольцо.
   Текст после всех анимаций остаётся ровно тем же. */
(() => {
  'use strict';
  if (window.__fxmMotion) return; window.__fxmMotion = true;
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (RM) return;
  const FINE = matchMedia('(pointer: fine)').matches;
  const $$ = (s, c) => Array.from((c || document).querySelectorAll(s));
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const ease = (t) => 1 - Math.pow(1 - t, 3);

  /* ---------- общий наблюдатель появления ---------- */
  const io = new IntersectionObserver((es) => es.forEach((e) => {
    if (e.isIntersecting) { e.target.classList.add('fxm-in'); io.unobserve(e.target); }
  }), { threshold: 0.15, rootMargin: '0px 0px -8% 0px' });

  /* ---------- 1. Объёмные кнопки ---------- */
  const BTN = '.fxb-btn-main,.fxb-btn-primary,.fxb-btn-trial,.fxb-pay-btn,.fxb-vbtn,.fxb-ev-btn,.fxb-act-btn,.fxb-cta,.fxb-card-btn,.fxb-b,.fxb-bl-cta,.fxb-submit,.fxb-zsubmit,.fxb-social-btn,.fxb-nav-cta,[data-fxb-zayavka]';
  function parseRGB(str) { const m = str && str.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(',').map(Number); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 }; }
  function sideColor(el) {
    const cs = getComputedStyle(el);
    let c = parseRGB(cs.backgroundImage !== 'none' ? cs.backgroundImage : '') || parseRGB(cs.backgroundColor);
    if (!c || c.a < 0.5) { // прозрачная/тонированная кнопка — тень цвета текста
      const t = parseRGB(cs.color) || { r: 102, g: 45, b: 146 };
      return `rgba(${t.r},${t.g},${t.b},.28)`;
    }
    const k = 0.62; return `rgb(${Math.round(c.r * k)},${Math.round(c.g * k)},${Math.round(c.b * k)})`;
  }
  const LET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ★';
  const COLORS = ['#662d92', '#b600a8', '#fcf951', '#ff9a3d', '#7a3db0'];
  function burst(x, y, n) {
    for (let i = 0; i < n; i++) {
      const s = document.createElement('span'); s.className = 'fxm-burst';
      s.textContent = LET[Math.floor(Math.random() * LET.length)];
      s.style.color = COLORS[i % COLORS.length];
      document.body.appendChild(s);
      const a = -Math.PI / 2 + (Math.random() - 0.5) * Math.PI * 1.4, v = 120 + Math.random() * 200;
      const dx = Math.cos(a) * v, dy = Math.sin(a) * v, r = (Math.random() - 0.5) * 600;
      s.animate([
        { transform: `translate(${x}px,${y}px) scale(.3)`, opacity: 1 },
        { transform: `translate(${x + dx * 0.7}px,${y + dy * 0.7}px) scale(1.15) rotate(${r * 0.6}deg)`, opacity: 1, offset: 0.55 },
        { transform: `translate(${x + dx}px,${y + dy + 120}px) scale(.7) rotate(${r}deg)`, opacity: 0 },
      ], { duration: 900 + Math.random() * 400, easing: 'cubic-bezier(.2,.7,.3,1)' }).onfinish = () => s.remove();
    }
  }
  function initButtons() {
    $$(BTN).forEach((b) => {
      if (b.classList.contains('fxm-key') || b.closest('.fxb-consent')) return;
      if (!b.offsetWidth) { // скрытые (в модалках) — подготовим при первом показе
        b.addEventListener('pointerenter', () => prep(b), { once: true });
        return;
      }
      prep(b);
    });
  }
  function prep(b) {
    if (b.classList.contains('fxm-key')) return;
    const cs = getComputedStyle(b);
    if (cs.boxShadow && cs.boxShadow !== 'none') b.style.setProperty('--fxm-orig', cs.boxShadow);
    b.style.setProperty('--fxm-side', sideColor(b));
    if (cs.position === 'static') b.classList.add('fxm-rel');
    b.classList.add('fxm-key');
    const fx = document.createElement('span'); fx.className = 'fxm-fx'; fx.setAttribute('aria-hidden', 'true');
    b.insertBefore(fx, b.firstChild);
    // контент кнопки поверх блика
    Array.from(b.children).forEach((ch) => { if (ch !== fx && getComputedStyle(ch).position === 'static') { ch.style.position = 'relative'; ch.style.zIndex = '1'; } });
    b.addEventListener('pointerdown', (e) => {
      const r = b.getBoundingClientRect(), sz = Math.max(r.width, r.height) * 2.2, rp = document.createElement('span');
      rp.className = 'fxm-ripple'; rp.style.width = rp.style.height = sz + 'px';
      rp.style.left = (e.clientX - r.left - sz / 2) + 'px'; rp.style.top = (e.clientY - r.top - sz / 2) + 'px';
      fx.appendChild(rp); setTimeout(() => rp.remove(), 700);
    });
    b.addEventListener('click', (e) => {
      const r = b.getBoundingClientRect();
      burst(e.clientX || r.left + r.width / 2, e.clientY || r.top + r.height / 2, b.matches('.fxb-btn-main,.fxb-btn-primary,.fxb-pay-btn,.fxb-submit,.fxb-zsubmit,[data-fxb-zayavka]') ? 16 : 9);
    });
  }

  /* ---------- 2. Заголовки по словам ---------- */
  function splitWords(el) {
    if (el.classList.contains('fxm-split')) return;
    let n = 0;
    const walk = (node) => {
      Array.from(node.childNodes).forEach((ch) => {
        if (ch.nodeType === 3) {
          const parts = ch.textContent.split(/(\s+)/);
          if (parts.join('').trim() === '') return;
          const frag = document.createDocumentFragment();
          parts.forEach((p) => {
            if (!p) return;
            if (/^\s+$/.test(p)) { frag.appendChild(document.createTextNode(p)); return; }
            const w = document.createElement('span'); w.className = 'fxm-w';
            const wi = document.createElement('span'); wi.className = 'fxm-wi'; wi.textContent = p;
            wi.style.transitionDelay = (n++ * 0.07).toFixed(2) + 's';
            w.appendChild(wi); frag.appendChild(w);
          });
          ch.replaceWith(frag);
        } else if (ch.nodeType === 1 && ch.tagName !== 'BR' && ch.tagName !== 'SVG') walk(ch);
      });
    };
    walk(el);
    el.classList.remove('wow-reveal', 'is-in'); el.style.transitionDelay = '';
    el.classList.add('fxm-split'); io.observe(el);
  }
  function initHeadings() {
    $$('main h2, section h2, .fxb-h2').forEach((h) => {
      if (h.closest('#fxb-footer, .fxb-modal, [role="dialog"], #fxb-zayavka-modal')) return;
      splitWords(h);
    });
    $$('.fxb-eyebrow').forEach((e) => { e.classList.add('fxm-pop'); io.observe(e); });
  }

  /* ---------- 4. Подсветка и наклон карточек ---------- */
  function initCards() {
    if (!FINE) return;
    $$('#fxb-adv .fxb-card, #fxb-benefits .fxb-card, #fxb-dir .fxb-card, #fxb-onboarding .fxb-card, #fxb-pricing .fxb-card, #fxb-lang .fxb-card, #fxb-team .fxb-card').forEach((c) => {
      c.classList.add('fxm-spot');
      const tilt = !c.classList.contains('wow-tilt'); // где наклона ещё нет — добавим
      if (tilt) c.classList.add('fxm-tilt');
      c.addEventListener('pointermove', (e) => {
        const r = c.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
        c.style.setProperty('--fxm-x', x * 100 + '%'); c.style.setProperty('--fxm-y', y * 100 + '%');
        if (tilt) c.style.transform = `perspective(900px) rotateY(${(x - 0.5) * 6}deg) rotateX(${(0.5 - y) * 6}deg) translateY(-4px)`;
      });
      c.addEventListener('pointerleave', () => { if (tilt) c.style.transform = ''; });
    });
  }

  /* ---------- 5. Параллакс фото ---------- */
  let parImgs = [];
  function initParallax() {
    $$('#fxb-dir img, #fxb-gallery img, #fxb-team .fxb-card img, #fxb-lang img').forEach((img) => {
      // только если рамка обрезает картинку (иначе увеличение было бы видно как сдвиг вёрстки)
      let p = img.parentElement, ok = false;
      for (let i = 0; i < 3 && p; i++, p = p.parentElement) { const ov = getComputedStyle(p).overflow; if (ov === 'hidden' || ov === 'clip') { ok = true; break; } }
      if (!ok) return;
      img.classList.add('fxm-par'); parImgs.push(img);
    });
  }

  /* ---------- 7–8. Шапка и видео-отзывы ---------- */
  let vrow = null;
  function initVreviews() {
    const vs = $$('#fxb-vreviews video'); if (!vs.length) return;
    let p = vs[0].parentElement;
    while (p && p.id !== 'fxb-vreviews' && !vs.every((v) => p.contains(v))) p = p.parentElement;
    if (p && p.id !== 'fxb-vreviews') { vrow = p; vrow.style.transformOrigin = '50% 0'; vrow.style.willChange = 'transform'; }
  }

  /* ---------- 9. Счётчики ---------- */
  function initCounters() {
    const els = $$('#fxb-pricing .fxb-price, #fxb-lang *, #fxb-yarev *').filter((e) => !e.children.length && /^\s*\d[\d\s]*([.,]\d)?(\s*₽|\s*оцен|\s*отзыв|\s*$)/.test(e.textContent) && e.textContent.trim().length < 24);
    const cio = new IntersectionObserver((es) => es.forEach((en) => {
      if (!en.isIntersecting) return; cio.unobserve(en.target);
      const el = en.target, orig = el.textContent, m = orig.match(/\d+(?:[ \u00a0]\d{3})*(?:[.,]\d+)?/);
      if (!m) return;
      const numStr = m[0], dec = /[.,]/.test(numStr), sep = numStr.match(/[.,]/), target = parseFloat(numStr.replace(/\s/g, '').replace(',', '.'));
      if (!(target > 0)) return;
      const lead = orig.slice(0, m.index), tail = orig.slice(m.index + numStr.length), t0 = performance.now(), dur = 1200;
      const fmt = (v) => dec ? v.toFixed(1).replace('.', sep ? sep[0] : '.') : Math.round(v).toLocaleString('ru-RU').replace(/ |,/g, ' ');
      el.style.fontVariantNumeric = 'tabular-nums';
      (function st(t) { const k = clamp((t - t0) / dur, 0, 1); el.textContent = lead + fmt(target * ease(k)) + tail; if (k < 1) requestAnimationFrame(st); else el.textContent = orig; })(t0);
    }), { threshold: 0.6 });
    els.forEach((e) => cio.observe(e));
  }

  /* ---------- 10. Прогресс и курсор ---------- */
  const bar = document.createElement('div'); bar.className = 'fxm-progress'; bar.setAttribute('aria-hidden', 'true'); document.body.appendChild(bar);
  function initCursor() {
    if (!FINE) return;
    const ring = document.createElement('div'), dot = document.createElement('div');
    ring.className = 'fxm-cursor'; dot.className = 'fxm-dot'; ring.setAttribute('aria-hidden', 'true'); dot.setAttribute('aria-hidden', 'true');
    document.body.append(ring, dot);
    let x = -100, y = -100, rx = -100, ry = -100;
    addEventListener('pointermove', (e) => {
      x = e.clientX; y = e.clientY; ring.classList.add('on'); dot.classList.add('on');
      const t = e.target;
      ring.classList.toggle('big', !!(t.closest && t.closest('a,button,[role="button"],summary,label,input,select,textarea,video')));
      ring.classList.toggle('dark', !!(t.closest && t.closest('#fxb-cinema,#fxb-bl,#fxb-footer')));
    }, { passive: true });
    document.addEventListener('pointerleave', () => { ring.classList.remove('on'); dot.classList.remove('on'); });
    (function loop() { rx += (x - rx) * 0.2; ry += (y - ry) * 0.2; ring.style.transform = `translate(${rx}px,${ry}px)`; dot.style.transform = `translate(${x}px,${y}px)`; requestAnimationFrame(loop); })();
  }

  /* ---------- главный цикл прокрутки ---------- */
  let ticking = false;
  const slogan = document.querySelector('#fxb-hero .fxb-slogan');
  function update() {
    ticking = false;
    const vh = innerHeight, y = scrollY, max = document.documentElement.scrollHeight - vh;
    bar.style.transform = `scaleX(${max > 0 ? y / max : 0})`;
    // Тает только слоган. Раньше opacity/translate вешались на весь #fxb-hero
    // (меню вместе с ним уезжало и оставалось почти невидимым).
    if (slogan) {
      if (y < vh * 1.5) {
        slogan.style.translate = `0 ${Math.round(y * 0.08)}px`;
        slogan.style.opacity = String(1 - clamp(y / (vh * 0.7), 0, 1) * 0.55);
      } else {
        slogan.style.translate = '';
        slogan.style.opacity = '';
      }
    }
    // Тот же добор, что в foxi-wow.js: заголовки, которые motion вынул из
    // wow-reveal, при быстром скролле иначе остаются с opacity 0.
    const line = vh * 0.92;
    document.querySelectorAll('.fxm-split:not(.fxm-in), .fxm-pop:not(.fxm-in)').forEach((el) => {
      if (el.closest('#fxb-zayavka-modal, .fxb-modal')) return;
      if (el.getBoundingClientRect().top < line) el.classList.add('fxm-in');
    });
    for (const img of parImgs) {
      const r = img.getBoundingClientRect(); if (r.bottom < -100 || r.top > vh + 100) continue;
      const c = (r.top + r.height / 2 - vh / 2) / vh; img.style.setProperty('--fxm-py', (c * -r.height * 0.1).toFixed(1) + 'px');
    }
    if (vrow) {
      const r = vrow.getBoundingClientRect(), k = ease(clamp((vh - r.top) / (vh * 0.8), 0, 1));
      vrow.style.transform = `perspective(1200px) rotateX(${(1 - k) * 22}deg) scale(${0.92 + k * 0.08})`;
    }
  }
  const req = () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } };

  function boot() {
    initButtons(); initHeadings(); initCards(); initParallax(); initVreviews(); initCounters();
    addEventListener('scroll', req, { passive: true }); addEventListener('resize', req); update();
    // CMS-лоадер может пересоздать блоки — подхватим новые кнопки и заголовки
    let mt = 0; new MutationObserver(() => { clearTimeout(mt); mt = setTimeout(() => { initButtons(); initHeadings(); }, 400); }).observe(document.body, { childList: true, subtree: true });
  }
  // после foxi-wow.js (он помечает wow-reveal на DOMContentLoaded)
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', () => setTimeout(boot, 0), { once: true });
  else setTimeout(boot, 0);
})();
