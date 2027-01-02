(() => {
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const portrait = matchMedia('(max-width: 700px)');
  const clamp = (value) => Math.min(Math.max(value, 0), 1);
  const smooth = (value) => value * value * (3 - 2 * value);
  const cycle = (value, period) => ((value % period) + period) % period;
  const particles = Array.from({ length: 74 }, (_, index) => ({
    x: cycle(index * .61803, 1),
    y: cycle(index * .41421, 1),
    depth: cycle(index * .27183, 1),
  }));

  function snowLayer(canvas) {
    const context = canvas.getContext('2d');
    let width = 0;
    let height = 0;
    return {
      resize(bounds) {
        width = bounds.width;
        height = bounds.height;
        const ratio = Math.min(devicePixelRatio || 1, 1.5);
        canvas.width = Math.round(width * ratio);
        canvas.height = Math.round(height * ratio);
        context?.setTransform(ratio, 0, 0, ratio, 0, 0);
      },
      draw(time, travel, warm) {
        if (!width || !height || !context) return;
        context.clearRect(0, 0, width, height);
        context.fillStyle = warm ? '#ffdfad' : '#ebf6ff';
        const count = width < 650 ? 44 : particles.length;
        for (let index = 0; index < count; index += 1) {
          const { x, y, depth } = particles[index];
          const drift = Math.sin(time / 1600 + index) * (5 + depth * 21);
          const px = cycle(x * width + drift + travel * depth ** 2 * .09, width);
          const py = cycle(y * height + time * (.006 + depth * .029) - travel * depth ** 2 * .46, height);
          context.globalAlpha = .18 + depth * .56;
          context.beginPath();
          context.arc(px, py, .55 + depth ** 4 * 2.7, 0, 2 * Math.PI);
          context.fill();
        }
      },
    };
  }

  function makeShot(container, art, schedule) {
    let video;
    let targetFrame = 0;

    function seek() {
      if (!video || video.readyState < 2 || video.seeking || video.error) return;
      const time = Math.min(targetFrame / 24, video.duration - 1 / 24);
      if (Math.abs(video.currentTime - time) > .025) {
        video.currentTime = time;
      } else {
        video.classList.add('is-ready');
      }
    }

    return {
      load() {
        if (video) return;
        video = document.createElement('video');
        video.className = 'ny-shot';
        video.dataset.shot = art;
        video.muted = true;
        video.playsInline = true;
        video.preload = 'auto';
        video.setAttribute('aria-hidden', 'true');
        video.addEventListener('loadeddata', schedule);
        video.addEventListener('seeked', schedule);
        container.append(video);
        video.src = '/assets/christmas/video/' + art + (portrait.matches ? '-mobile' : '') + '.mp4?v=8';
      },
      render(progress) {
        targetFrame = Math.round(clamp(progress) * 47);
        seek();
      },
      release() {
        if (!video) return;
        video.removeEventListener('loadeddata', schedule);
        video.removeEventListener('seeked', schedule);
        video.removeAttribute('src');
        video.load();
        video.remove();
        video = undefined;
      },
    };
  }

  function bindStory(story) {
    const screen = story.querySelector('.ny-screen');
    const framesRoot = screen.querySelector('.ny-screen__frames');
    const titleSlot = screen.querySelector('.ny-screen__titles');
    const timeline = screen.querySelector('.ny-screen__timeline span');
    const branch = screen.querySelector('.ny-screen__branch');
    const snow = snowLayer(screen.querySelector('canvas'));
    const scenes = [...story.querySelectorAll('[data-party-scene]')];
    const pictures = scenes.map(scene => scene.querySelector('.ny-scene__art'));
    const titles = scenes.map(scene => scene.querySelector('.ny-scene__copy'));
    const frames = scenes.map(scene => {
      const frame = document.createElement('div');
      frame.className = 'ny-frame ny-camera--' + scene.dataset.partyCamera;
      frame.dataset.art = scene.dataset.partyScene;
      return frame;
    });
    const shots = frames.map((frame, index) => makeShot(frame, scenes[index].dataset.partyScene, schedule));
    let request = 0;
    let active = false;
    let marks = [];
    let travelLimit = 0;
    let currentTitle = -1;
    let lastTravel = -1;
    let current = 0;
    let beat = 0;
    let crossfade = 0;

    function measure() {
      if (motion.matches) return;
      marks = scenes.map(scene => scene.offsetTop);
      travelLimit = story.offsetHeight - screen.offsetHeight;
      lastTravel = -1;
      snow.resize(screen.getBoundingClientRect());
      schedule();
    }

    function showTitle(index) {
      if (index === currentTitle) return;
      if (currentTitle !== -1) titles[currentTitle].hidden = true;
      const title = titles[index];
      title.hidden = false;
      if (currentTitle !== -1) {
        title.animate([{ opacity: .64 }, { opacity: 1 }], { duration: 210, easing: 'ease-out' });
      }
      timeline.textContent = String(index + 1).padStart(2, '0') + ' / ' + scenes.length;
      story.dataset.activeScene = scenes[index].dataset.partyScene;
      currentTitle = index;
    }

    function blockCamera(travel) {
      current = 0;
      while (current < marks.length - 1 && travel >= marks[current + 1]) current += 1;
      const next = current + 1;
      const length = (marks[next] ?? travelLimit) - marks[current];
      beat = clamp((travel - marks[current]) / Math.max(length, 1));
      crossfade = next < frames.length ? smooth(clamp((beat - .76) / .24)) : 0;
      frames.forEach((frame, index) => {
        if (Math.abs(current - index) <= 1) {
          if (pictures[index].parentNode !== frame) frame.prepend(pictures[index]);
          shots[index].load();
        } else {
          shots[index].release();
          pictures[index].remove();
        }
        const visible = index === current || (index === next && crossfade > 0);
        frame.style.visibility = visible ? 'visible' : 'hidden';
        if (visible) frame.style.opacity = index === current ? '1' : String(crossfade);
      });

      const camera = scenes[current].dataset.partyCamera;
      const exterior = camera === 'town';
      branch.style.opacity = exterior ? String(.78 * (1 - crossfade)) : '0';
      branch.style.transform = 'translate3d(' + (-beat * 24) + '%,' + (-beat * 63) + '%,0) scale(' + (1 + beat * .45) + ')';
      screen.style.setProperty('--progress', String(clamp(travel / travelLimit)));
      showTitle(current);
    }

    function draw(time) {
      request = 0;
      if (!active || document.hidden || !travelLimit) return;
      const travel = Math.min(Math.max(-story.getBoundingClientRect().top, 0), travelLimit);
      if (travel !== lastTravel) {
        blockCamera(travel);
        lastTravel = travel;
      }
      shots[current].render(beat);
      if (crossfade > 0) shots[current + 1].render(0);
      const camera = scenes[current].dataset.partyCamera;
      snow.draw(time, travel, ['dance', 'workshop', 'truce', 'finale'].includes(camera));
      schedule();
    }

    function schedule() {
      if (!motion.matches && active && !request) request = requestAnimationFrame(draw);
    }

    function configure() {
      if (motion.matches) {
        cancelAnimationFrame(request);
        request = 0;
        shots.forEach(shot => shot.release());
        pictures.forEach((picture, index) => scenes[index].prepend(picture));
        titles.forEach((title, index) => {
          title.hidden = false;
          title.getAnimations().forEach(animation => animation.cancel());
          scenes[index].append(title);
        });
        framesRoot.replaceChildren();
        story.classList.remove('is-cinematic');
        delete story.dataset.activeScene;
        currentTitle = -1;
        return;
      }

      pictures.forEach((picture, index) => {
        if (index === 0) frames[index].append(picture);
        else picture.remove();
        frames[index].style.visibility = index === 0 ? 'visible' : 'hidden';
        frames[index].style.opacity = '1';
      });
      titles.forEach((title, index) => {
        title.hidden = index !== 0;
        titleSlot.append(title);
      });
      framesRoot.replaceChildren(...frames);
      story.classList.add('is-cinematic');
      measure();
    }

    new ResizeObserver(measure).observe(story);
    new IntersectionObserver(([entry]) => {
      active = entry.isIntersecting;
      if (active) measure();
      else shots.forEach(shot => shot.release());
    }).observe(story);
    addEventListener('resize', measure);
    document.addEventListener('visibilitychange', schedule);
    motion.addEventListener('change', configure);
    portrait.addEventListener('change', () => {
      shots.forEach(shot => shot.release());
      lastTravel = -1;
      schedule();
    });
    configure();
  }

  function bindCity(stage) {
    const snow = snowLayer(stage.querySelector('canvas'));
    const shot = makeShot(stage.querySelector('.ny-city__art'), 'town', schedule);
    let active = false;
    let request = 0;
    let visibleBounds;
    let dirty = true;
    let progress = 0;

    function draw(time) {
      request = 0;
      if (!active || document.hidden) return;
      if (dirty) {
        const rect = stage.getBoundingClientRect();
        progress = clamp(1 - rect.bottom / (innerHeight + rect.height));
        stage.style.setProperty('--ny-travel', String(progress));
        shot.load();
        dirty = false;
      }
      shot.render(progress);
      snow.draw(time, progress * 660, false);
      schedule();
    }

    function schedule() {
      if (!motion.matches && active && !request) request = requestAnimationFrame(draw);
    }

    function update() {
      dirty = true;
      schedule();
    }

    new ResizeObserver(([entry]) => {
      visibleBounds = entry.contentRect;
      if (active && !motion.matches) snow.resize(visibleBounds);
      update();
    }).observe(stage);
    new IntersectionObserver(([entry]) => {
      active = entry.isIntersecting;
      if (active && !motion.matches && visibleBounds) snow.resize(visibleBounds);
      if (!active) shot.release();
      update();
    }).observe(stage);
    addEventListener('scroll', update, { passive: true });
    addEventListener('resize', update);
    document.addEventListener('visibilitychange', schedule);
    portrait.addEventListener('change', () => {
      shot.release();
      update();
    });
    motion.addEventListener('change', () => {
      if (motion.matches) {
        cancelAnimationFrame(request);
        request = 0;
        shot.release();
        stage.style.removeProperty('--ny-travel');
      } else if (visibleBounds) {
        snow.resize(visibleBounds);
      }
      update();
    });
  }

  // Session starts are supplied as valid ISO timestamps with Moscow offset.
  // A missing/invalid timestamp is never bookable; a session closes at its start.
  function isBookable(start, now = Date.now()) {
    const stamp = Date.parse(start || '');
    return Number.isFinite(stamp) && now < stamp;
  }

  function updateAvailability() {
    document.querySelectorAll('[data-party-slot]').forEach(button => {
      const open = isBookable(button.dataset.sessionStart);
      button.disabled = !open;
      button.setAttribute('aria-disabled', String(!open));
      const action = button.querySelector('.ny-slot__action');
      if (action && !open) action.textContent = 'Запись завершена';
    });
    const slots = [...document.querySelectorAll('[data-party-slot]')];
    const note = document.querySelector('[data-party-booking-note]');
    if (note && slots.length && !slots.some(button => !button.disabled)) {
      note.textContent = 'Запись на эти даты завершена. Расписание сохранено для знакомства с программой.';
    }
    document.querySelectorAll('[data-party-program][data-party-end]').forEach(card => {
      if (isBookable(card.dataset.partyEnd)) return;
      const link = card.querySelector('[data-party-booking-link]');
      if (link) {
        link.textContent = 'Расписание';
        link.setAttribute('aria-label', 'Расписание прошедших дат');
      }
    });
  }

  function bindBooking(dialog) {

    const form = dialog.querySelector('[data-party-form]');
    const status = dialog.querySelector('[data-party-status]');
    const success = dialog.querySelector('[data-party-success]');
    const submit = form.querySelector('button[type="submit"]');
    const selection = dialog.querySelector('[data-party-selection]');
    const sessionDate = dialog.querySelector('[data-party-session-date]');
    const sessionPrice = dialog.querySelector('[data-party-session-price]');
    const priceFormat = new Intl.NumberFormat('ru-RU', { style: 'currency', currency: 'RUB', maximumFractionDigits: 0 });
    let slot;
    let slotStart;
    let pending = false;
    form.elements.birth.max = new Date().toLocaleDateString('sv-SE', { timeZone: 'Europe/Moscow' });

    document.querySelectorAll('[data-party-slot]').forEach(button => {
      button.addEventListener('click', () => {
        updateAvailability();
        if (pending || !isBookable(button.dataset.sessionStart)) return;
        slot = button.dataset.partySlot;
        slotStart = button.dataset.sessionStart;
        selection.textContent = button.dataset.sessionTitle;
        sessionDate.textContent = button.dataset.sessionDate;
        sessionPrice.textContent = priceFormat.format(Number(button.dataset.sessionPrice));
        form.hidden = false;
        success.hidden = true;
        status.textContent = '';
        dialog.showModal();
        form.elements.parent.focus();
      });
    });
    dialog.querySelector('[data-party-close]').addEventListener('click', () => dialog.close());
    dialog.addEventListener('click', event => {
      if (event.target !== dialog) return;
      const bounds = dialog.getBoundingClientRect();
      if (event.clientX < bounds.left || event.clientX > bounds.right ||
          event.clientY < bounds.top || event.clientY > bounds.bottom) dialog.close();
    });
    form.addEventListener('submit', async event => {
      event.preventDefault();
      if (pending || !slot || !form.reportValidity()) return;
      if (!isBookable(slotStart)) {
        status.textContent = "Запись на этот сеанс завершена. Выберите другую доступную дату.";
        updateAvailability();
        return;
      }
      const data = new FormData(form);
      const parent = data.get('parent').trim();
      const child = data.get('child').trim();
      const phone = data.get('phone').trim();
      if (!parent || !child || phone.replace(/\D/g, '').length < 10) {
        status.textContent = 'Проверьте имя родителя, ФИО ребёнка и номер телефона.';
        return;
      }
      pending = true;
      submit.disabled = true;
      status.textContent = 'Отправляем заявку…';
      try {
        const response = await fetch('https://bot.dymova-english.ru/api/lead', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          signal: AbortSignal.timeout(12000),
          body: JSON.stringify({
            fio_parent: parent, fio_child: child, birthday: data.get('birth'), phone,
            course: slot, consent_personal_data: data.has('consent'),
            comment: 'Новогодняя вечеринка. Согласие на обработку персональных данных: да',
            source: 'Сайт dymova-english.ru · ' + slot,
          }),
        });
        const result = await response.json();
        if (!response.ok || !result.ok) throw new Error();
        if (window.fxbTrackSiteLead) window.fxbTrackSiteLead(result);
        status.textContent = '';
        form.reset();
        form.hidden = true;
        success.hidden = false;
        if (dialog.open) success.focus();
      } catch {
        status.textContent = 'Заявку не удалось отправить. Проверьте интернет и попробуйте ещё раз.';
      } finally {
        pending = false;
        submit.disabled = false;
      }
    });
  }

  const poster = document.querySelector('[data-party-poster]');
  const story = document.querySelector('[data-party-story]');
  const dialog = document.querySelector('[data-party-dialog]');
  updateAvailability();
  if (dialog) bindBooking(dialog);
  if (dialog || document.querySelector('[data-party-program]')) {
    setInterval(updateAvailability, 60_000);
    addEventListener('focus', updateAvailability);
  }
  if ('ResizeObserver' in window && 'IntersectionObserver' in window) {
    document.querySelectorAll('[data-party-stage]').forEach(bindCity);
    if (story) bindStory(story);
    if (poster) {
      new IntersectionObserver(([entry]) => {
        document.body.classList.toggle('ny-poster-in-view', entry.isIntersecting);
      }, { rootMargin: '-10% 0px -15% 0px' }).observe(poster);
    }
  }
})();
