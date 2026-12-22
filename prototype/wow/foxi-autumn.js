/* Фокси ОСЕНЬ — сезонное украшение главной (26.10.2026).
   Кленовые листья падают по всему экрану, тыквы покачиваются и подпрыгивают
   от клика (рассыпая листья), в углах блоков — паутина, на нитках спускаются
   паучки (от наведения/клика убегают наверх).
   Картинки: /assets/autumn/*.webp — отрисованы в Meshy (world-pipeline/autumn_site_art.py).
   Вёрстку и тексты не трогает. Работает с 15 по 31 октября;
   ?autumn=1 — показать в любой день, ?autumn=0 — выключить. */
(() => {
  'use strict';
  if (window.__fxaAutumn) return; window.__fxaAutumn = true;
  const q = new URLSearchParams(location.search).get('autumn');
  const now = new Date(), m = now.getMonth(), d = now.getDate();
  const season = (m === 9 && d >= 15); // 01.11.2026: Хеллоуин прошёл — украшения до 31 октября включительно
  if (q === '0' || (!season && q !== '1')) return;
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const MOBILE = innerWidth < 760;
  const SRC = (n) => `/assets/autumn/${n}.webp?v=2`;

  /* ---------- украшения в блоках ---------- */
  function img(name, cls, style) {
    const el = new Image(); el.src = SRC(name); el.alt = ''; el.decoding = 'async'; el.loading = 'lazy';
    el.className = 'fxa-deco ' + cls; el.setAttribute('aria-hidden', 'true'); el.draggable = false;
    Object.assign(el.style, style); return el;
  }
  function host(id) {
    const s = document.getElementById(id); if (!s) return null;
    if (getComputedStyle(s).position === 'static') s.classList.add('fxa-host');
    return s;
  }
  function web(id, corner, size, dark) {
    const s = host(id); if (!s) return;
    s.appendChild(img('web-corner', `fxa-web fxa-web-${corner}${dark ? ' on-dark' : ''}`, { width: size + 'px' }));
  }
  function pumpkin(id, name, style, hideMobile) {
    const s = host(id); if (!s) return;
    const p = img(name, 'fxa-pumpkin' + (hideMobile ? ' fxa-hide-m' : ''), style);
    p.loading = 'eager';
    p.addEventListener('click', () => {
      p.classList.remove('fxa-hop'); void p.offsetWidth; p.classList.add('fxa-hop');
      const r = p.getBoundingClientRect(); leafBurst(r.left + r.width / 2, r.top + r.height * 0.3, 14);
    });
    p.addEventListener('animationend', (e) => { if (e.animationName === 'fxaHop') p.classList.remove('fxa-hop'); });
    s.appendChild(p);
  }
  function spider(id, side, offset, drop, dark) {
    const s = host(id); if (!s) return;
    const clip = document.createElement('div'); clip.className = 'fxa-spider-clip'; clip.setAttribute('aria-hidden', 'true');
    clip.style[side] = offset; clip.style.height = Math.round(drop * 1.45 + 60) + 'px';
    const sp = document.createElement('div'); sp.className = 'fxa-spider' + (dark ? ' on-dark' : '');
    sp.style.setProperty('--fxa-drop', drop + 'px');
    const im = new Image(); im.src = SRC('spider'); im.alt = ''; im.draggable = false;
    sp.appendChild(im); clip.appendChild(sp); s.appendChild(clip);
    const flee = () => { sp.classList.add('up'); clearTimeout(sp._t); sp._t = setTimeout(() => sp.classList.remove('up'), 2600 + Math.random() * 1500); };
    im.addEventListener('pointerenter', flee); im.addEventListener('click', flee);
    if (!RM) setInterval(() => { if (!sp.classList.contains('up')) sp.style.setProperty('--fxa-drop', Math.round(drop * (0.7 + Math.random() * 0.75)) + 'px'); }, 4200 + Math.random() * 2000);
  }

  function decorate() {
    const W = MOBILE ? 130 : 230;
    web('fxb-cinema', 'tl', W, true); web('fxb-cinema', 'tr', W, true);
    pumpkin('fxb-cinema', 'pumpkin-trio', { left: '2%', bottom: '-6px', width: MOBILE ? '110px' : '190px' });
    spider('fxb-cinema', 'right', MOBILE ? '40px' : '120px', MOBILE ? 90 : 150, true);
    pumpkin('fxb-adv', 'pumpkin-smile', { right: '5%', top: '56px', width: '118px' }, true);
    web('fxb-benefits', 'tl', W - 30);
    pumpkin('fxb-onboarding', 'pumpkin-mini', { left: '6%', top: '64px', width: MOBILE ? '58px' : '86px' });
    spider('fxb-team', 'right', '9%', 170);
    web('fxb-lang', 'tr', W - 20);
    pumpkin('fxb-pricing', 'pumpkin-smile', { left: '4%', top: '40px', width: MOBILE ? '72px' : '112px' });
    web('fxb-pricing', 'tr', W - 40);
    web('fxb-faq', 'tl', W - 20); spider('fxb-faq', 'left', MOBILE ? '30px' : '8%', 130);
    pumpkin('fxb-contacts', 'pumpkin-mini', { right: '6%', top: '30px', width: '80px' }, true);
    pumpkin('fxb-footer', 'pumpkin-trio', { right: MOBILE ? '20px' : '10%', bottom: MOBILE ? '80px' : '40px', width: MOBILE ? '90px' : '150px' });
  }

  /* ---------- падающие кленовые листья ---------- */
  const NAMES = ['leaf-red', 'leaf-orange', 'leaf-yellow', 'leaf-amber'];
  const sprites = NAMES.map((n) => { const i = new Image(); i.src = SRC(n); return i; });
  let cv, ctx, W = 0, H = 0, dpr = 1, leaves = [], extra = [], last = 0, running = true;
  function spawn(top) {
    const s = 20 + Math.random() * (MOBILE ? 18 : 26);
    return { x: Math.random() * W, y: top ? -40 - Math.random() * H * 0.6 : Math.random() * H, s,
      vy: 26 + Math.random() * 38, sway: 18 + Math.random() * 40, ph: Math.random() * 6.28, fs: 0.6 + Math.random() * 1.4,
      rot: Math.random() * 6.28, vr: (Math.random() - 0.5) * 1.6, flip: Math.random() * 6.28, vf: 1 + Math.random() * 2.2,
      img: sprites[(Math.random() * sprites.length) | 0], a: 0.75 + Math.random() * 0.25 };
  }
  function resize() { dpr = Math.min(devicePixelRatio || 1, 2); W = innerWidth; H = innerHeight; cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0); }
  function drawLeaf(L) {
    if (!L.img.complete || !L.img.naturalWidth) return;
    ctx.save(); ctx.globalAlpha = L.a; ctx.translate(L.x, L.y); ctx.rotate(L.rot); ctx.scale(Math.cos(L.flip) * 0.85 + 0.15 * Math.sign(Math.cos(L.flip) || 1), 1);
    ctx.drawImage(L.img, -L.s / 2, -L.s / 2, L.s, L.s); ctx.restore();
  }
  function frame(t) {
    if (!running) return;
    requestAnimationFrame(frame);
    const dt = Math.min((t - last) / 1000 || 0, 0.05); last = t;
    ctx.clearRect(0, 0, W, H);
    for (const L of leaves) {
      L.ph += dt * L.fs; L.y += L.vy * dt; L.x += Math.sin(L.ph) * L.sway * dt; L.rot += L.vr * dt; L.flip += L.vf * dt;
      if (L.y > H + 50) Object.assign(L, spawn(true), { y: -40 });
      drawLeaf(L);
    }
    for (let i = extra.length - 1; i >= 0; i--) {
      const L = extra[i]; L.vy += 260 * dt; L.x += L.vx * dt; L.y += L.vy * dt; L.rot += L.vr * dt; L.flip += L.vf * dt; L.life -= dt;
      L.a = Math.max(0, Math.min(1, L.life)); drawLeaf(L); if (L.life <= 0 || L.y > H + 60) extra.splice(i, 1);
    }
  }
  function leafBurst(x, y, n) {
    if (RM || !ctx) return;
    for (let i = 0; i < n; i++) {
      const a = -Math.PI / 2 + (Math.random() - 0.5) * 2.2, v = 160 + Math.random() * 240;
      extra.push(Object.assign(spawn(false), { x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, life: 1.6 + Math.random() * 0.8, s: 22 + Math.random() * 20 }));
    }
  }
  function startLeaves() {
    if (RM) return;
    cv = document.createElement('canvas'); cv.className = 'fxa-leaves'; cv.setAttribute('aria-hidden', 'true');
    document.body.appendChild(cv); ctx = cv.getContext('2d'); resize();
    const n = MOBILE ? 9 : 18; for (let i = 0; i < n; i++) leaves.push(spawn(false));
    addEventListener('resize', resize);
    document.addEventListener('visibilitychange', () => { running = !document.hidden; if (running) { last = performance.now(); requestAnimationFrame(frame); } });
    requestAnimationFrame(frame);
  }

  function boot() { decorate(); startLeaves(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot, { once: true }); else boot();
})();
