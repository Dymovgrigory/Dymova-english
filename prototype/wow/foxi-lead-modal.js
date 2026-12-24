/* Layout enhancement only: no field, routing, validation or submission changes. */
(function () {
  "use strict";
  var modals = Array.from(document.querySelectorAll('[id="fxb-zayavka-modal"]'));
  if (!modals.length) return;
  var viewport = window.visualViewport;
  var current = null;
  // The subject is an existing CRM and analytics routing label, not copy.
  // Never rewrite its value, formname or endpoint.
  function displayTitle(subject) {
    if (subject === "Первое бесплатное пробное занятие онлайн") return "Бесплатный пробный онлайн-урок";
    if (/диагностик/i.test(subject)) {
      if (/онлайн/i.test(subject)) return "Бесплатная онлайн-диагностика";
      if (/готовност/i.test(subject)) return "Диагностика готовности к школе";
      if (/уровня английского/i.test(subject)) return "Проверка уровня английского";
      return "Бесплатная диагностика знаний";
    }
    // On these national city pages, the existing subject is an internal
    // routing value used by the "Бесплатная диагностика" button.
    if (/^Запись онлайн из [^()]+ \(geo-страница\)$/i.test(subject) &&
        /^\/geo\/(moskva|sankt-peterburg|novosibirsk|ekaterinburg|kazan|nizhnij-novgorod|chelyabinsk|samara|omsk|rostov-na-donu)\/?$/.test(window.location.pathname)) {
      return "Бесплатная онлайн-диагностика";
    }
    if (/geo-страница/i.test(subject)) return /онлайн/i.test(subject) ? "Запись на онлайн-занятия" : "Запись на занятия";
    if (/^Вопрос со страницы/i.test(subject)) return "Задать вопрос";
    if (/^Знакомство со школой/i.test(subject)) return "Познакомиться со школой";
    if (/^Запись после просмотра видео/i.test(subject)) return "Запись на занятие";
    if (/^РКИ:/i.test(subject)) return "Русский язык как иностранный";
    if (/^Офлайн мини-группы|^Стандартные оффлайн-занятия/i.test(subject)) return "Очные занятия в мини-группах";
    if (/^Онлайн занятия$/i.test(subject)) return "Запись на онлайн-занятия";
    if (/^Поддерживающие онлайн-занятия$/i.test(subject)) return "Онлайн-занятия на каникулах";
    if (/^Индивидуальные занятия \(репетитор\)$/i.test(subject)) return "Индивидуальные занятия с педагогом";
    if (/^Неделя знакомства — пробное занятие 0 ₽$/i.test(subject)) return "Неделя знакомства: бесплатное пробное занятие";
    if (/^Тест уровня английского$/i.test(subject)) return "Проверка уровня английского";
    if (/хаб|лендинг|блок|пилот|герой|страниц[аы]|CTA|\bSEO\b/i.test(subject) || !subject || subject.length > 85) return "Оставить заявку";
    return subject.replace(/^Заявка\s*[—–-]\s*/i, "");
  }

  function resize() {
    if (!current || !viewport) return;
    current.style.setProperty("--fxb-lead-vh", Math.round(viewport.height) + "px");
    current.style.setProperty("--fxb-lead-top", Math.round(viewport.offsetTop) + "px");
  }
  function sync() {
    var next = modals.find(function (m) { return !m.hidden; }) || null;
    document.body.classList.toggle("fxb-lead-dialog-open", !!next);
    if (next !== current) {
      current = next;
      if (current) {
        var box = current.querySelector(".fxb-zbox");
        if (box) box.scrollTop = 0;
        var title = current.querySelector(".fxb-zview--form .fxb-ztitle");
        var subject = current.querySelector('[name="Предмет"]');
        if (title && subject) {
          title.textContent = displayTitle(subject.value);
          var sub = current.querySelector(".fxb-zview--form .fxb-zsub");
          if (sub) {
            sub.textContent = /диагностик/i.test(title.textContent) || /диагностик/i.test(subject.value)
              ? "Оставьте контакты. Администратор перезвонит и согласует время встречи."
              : "Оставьте контакты. Мы перезвоним, ответим на вопросы и подберём удобное время.";
          }
        }
      }
    }
    resize();
  }
  modals.forEach(function (modal) {
    var observer = new MutationObserver(sync);
    observer.observe(modal, {attributes:true, attributeFilter:["hidden"]});
    var thanks = modal.querySelector(".fxb-zview--thanks");
    if (thanks) new MutationObserver(function () {
      if (!thanks.hidden) {
        var box = modal.querySelector(".fxb-zbox");
        if (box) box.scrollTop = 0;
      }
    }).observe(thanks, {attributes:true, attributeFilter:["hidden"]});
  });
  if (viewport) {
    viewport.addEventListener("resize", resize);
    viewport.addEventListener("scroll", resize);
  }
  sync();
})();
