/* Layout enhancement only: no field, routing, validation or submission changes. */
(function () {
  "use strict";
  var modals = Array.from(document.querySelectorAll('[id="fxb-zayavka-modal"]'));
  if (!modals.length) return;
  var viewport = window.visualViewport;
  var current = null;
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
        if (title && subject && subject.value === "Первое бесплатное пробное занятие онлайн") {
          title.textContent = "Бесплатный пробный онлайн-урок";
          var sub = current.querySelector(".fxb-zview--form .fxb-zsub");
          if (sub) sub.textContent = "Оставьте контакты. Подберём удобное время и перезвоним.";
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
