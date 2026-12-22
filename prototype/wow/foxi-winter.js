/* Зимний декор главной. ?winter=1 — предпросмотр, ?winter=0 — выключить. */
(() => {
  'use strict';
  if (window.__fxbWinter) return;
  const query = new URLSearchParams(location.search).get('winter');
  const month = Number(new Intl.DateTimeFormat('en', {
    month: 'numeric', timeZone: 'Europe/Moscow',
  }).format(new Date()));
  if (query === '0' || (query !== '1' && ![12, 1, 2].includes(month))) return;
  window.__fxbWinter = true;

  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const mobile = matchMedia('(max-width: 760px)');

  function artwork(name, className) {
    const img = new Image();
    img.className = className;
    img.alt = '';
    img.decoding = 'async';
    img.draggable = false;
    img.src = `/assets/winter/${name}.webp`;
    return img;
  }

  function decorate(slogan, burst) {
    slogan.classList.add('fxw-slogan');
    const canopy = document.createElement('div');
    canopy.className = 'fxw-canopy';
    canopy.setAttribute('aria-hidden', 'true');
    canopy.appendChild(artwork('garland-wide', 'fxw-garland'));
    slogan.before(canopy);

    const scene = document.createElement('div');
    scene.className = 'fxw-scene';
    scene.append(artwork('tree-emerald', 'fxw-tree'), artwork('tree-frosted', 'fxw-tree'));

    const snowman = document.createElement('button');
    snowman.type = 'button';
    snowman.className = 'fxw-snowman';
    snowman.setAttribute('aria-label', 'Стряхнуть снег со снеговика');
    snowman.appendChild(artwork('snowman', ''));
    function syncSnowman() {
      snowman.disabled = motion.matches;
      if (motion.matches) snowman.classList.remove('fxw-hop');
    }
    motion.addEventListener('change', syncSnowman);
    syncSnowman();
    snowman.addEventListener('click', () => {
      snowman.classList.remove('fxw-hop');
      void snowman.offsetWidth;
      snowman.classList.add('fxw-hop');
      const { left, top, width, height } = snowman.getBoundingClientRect();
      burst(left + width / 2, top + height / 3);
    });
    snowman.addEventListener('animationend', () => snowman.classList.remove('fxw-hop'));
    scene.insertBefore(snowman, scene.lastElementChild);
    slogan.appendChild(scene);
  }

  function decorateSections() {
    for (const [selector, name, position] of [
      ['#fxb-benefits .fxb-head', 'mittens', 'heading-left'],
      ['#fxb-lang .fxb-head', 'gingerbread', 'heading-right'],
      ['#fxb-onboarding .fxb-cta-wrap', 'lantern', 'lantern'],
      ['#fxb-pricing .fxb-section', 'presents', 'presents'],
      ['#fxb-contacts .fxb-section', 'sled', 'sled'],
    ]) {
      const host = document.querySelector(selector);
      if (!host) continue;
      host.classList.add(`fxw-${position}`);
      const ornament = artwork(name, 'fxw-prop');
      ornament.loading = 'lazy';
      if (position === 'sled') host.appendChild(ornament);
      else host.prepend(ornament);
    }

    const photo = document.querySelector('#fxb-team .fxb-team-real');
    if (photo) {
      const frame = document.createElement('div');
      frame.className = 'fxw-team-photo';
      const globe = artwork('snow-globe', 'fxw-prop');
      globe.loading = 'lazy';
      photo.before(frame);
      frame.append(photo, globe);
    }
  }

  function snowfall() {
    const canvas = document.createElement('canvas');
    canvas.className = 'fxw-snow';
    canvas.setAttribute('aria-hidden', 'true');
    const ctx = canvas.getContext('2d', { alpha: true });
    if (!ctx) return () => {};

    let width, height, frame, last;
    const sparks = [];
    const branches = Array.from({ length: 6 }, (_, index) => {
      const angle = index * Math.PI / 3;
      return [Math.cos(angle), Math.sin(angle)];
    });
    const flakes = Array.from({ length: 104 }, (_, index) => {
      const crystal = index % 6 === 0;
      return {
        x: Math.random(), y: Math.random(), radius: crystal ? 4 + Math.random() * 4 : 1.3 + Math.random() * 2.4,
        speed: 24 + Math.random() * 41, phase: Math.random() * Math.PI * 2,
        opacity: .56 + Math.random() * .38, crystal,
      };
    });

    function sizeCanvas() {
      width = innerWidth;
      height = innerHeight;
      const scale = Math.min(devicePixelRatio || 1, 1.5);
      canvas.width = Math.round(width * scale);
      canvas.height = Math.round(height * scale);
      ctx.setTransform(scale, 0, 0, scale, 0, 0);
    }

    function paint(x, y, radius, alpha, crystal) {
      ctx.globalAlpha = alpha;
      ctx.beginPath();
      if (crystal) {
        for (const [ux, uy] of branches) {
          const dx = ux * radius;
          const dy = uy * radius;
          ctx.moveTo(x, y);
          ctx.lineTo(x + dx, y + dy);
          ctx.moveTo(x + dx * .64, y + dy * .64);
          ctx.lineTo(x + dx * .38 - dy * .28, y + dy * .38 + dx * .28);
          ctx.moveTo(x + dx * .64, y + dy * .64);
          ctx.lineTo(x + dx * .38 + dy * .28, y + dy * .38 - dx * .28);
        }
        ctx.strokeStyle = '#8cb9eb80';
        ctx.lineWidth = 2.6;
        ctx.stroke();
        ctx.strokeStyle = '#f6fcff';
        ctx.lineWidth = 1.2;
        ctx.stroke();
      } else {
        ctx.arc(x, y, radius, 0, Math.PI * 2);
        ctx.fillStyle = '#f6fcff';
        ctx.fill();
        ctx.strokeStyle = '#9cb7cf';
        ctx.lineWidth = .7;
        ctx.stroke();
      }
    }

    function draw(time) {
      const dt = last === undefined ? 0 : Math.min((time - last) / 1000, .05);
      last = time;
      ctx.clearRect(0, 0, width, height);
      const count = mobile.matches ? 61 : flakes.length;
      for (let i = 0; i < count; i++) {
        const flake = flakes[i];
        flake.phase += dt * .85;
        flake.y += flake.speed * dt / height;
        flake.x = (flake.x + (8 + Math.sin(flake.phase) * 20) * dt / width + 1) % 1;
        if (flake.y > 1.02) {
          flake.y = -.02;
          flake.x = Math.random();
        }
        paint(flake.x * width, flake.y * height, flake.radius, flake.opacity, flake.crystal);
      }
      for (let i = sparks.length - 1; i >= 0; i--) {
        const spark = sparks[i];
        spark.life -= dt;
        if (spark.life <= 0) {
          sparks.splice(i, 1);
          continue;
        }
        spark.vy += 165 * dt;
        spark.x += spark.vx * dt;
        spark.y += spark.vy * dt;
        paint(spark.x, spark.y, spark.radius, spark.life, spark.crystal);
      }
      frame = requestAnimationFrame(draw);
    }

    function syncMotion() {
      cancelAnimationFrame(frame);
      last = undefined;
      if (motion.matches) {
        canvas.remove();
        sparks.length = 0;
      } else if (!document.hidden) {
        if (!canvas.isConnected) document.body.appendChild(canvas);
        sizeCanvas();
        frame = requestAnimationFrame(draw);
      }
    }

    addEventListener('resize', () => {
      if (canvas.isConnected) sizeCanvas();
    }, { passive: true });
    document.addEventListener('visibilitychange', syncMotion);
    motion.addEventListener('change', syncMotion);
    syncMotion();

    return (x, y) => {
      if (motion.matches || document.hidden) return;
      for (let i = 0; i < 18 && sparks.length < 60; i++) {
        const angle = -Math.PI * Math.random();
        const speed = 45 + Math.random() * 120;
        sparks.push({
          x, y, vx: Math.cos(angle) * speed, vy: Math.sin(angle) * speed,
          radius: (i % 4 === 0 ? 5 : 2) + Math.random() * 2, life: .55 + Math.random() * .45, crystal: i % 4 === 0,
        });
      }
    };
  }

  function boot() {
    const slogan = document.querySelector('#fxb-hero .fxb-slogan');
    if (!slogan) return;
    decorate(slogan, snowfall());
    decorateSections();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot, { once: true });
  else boot();
})();
