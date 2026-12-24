/* Fixed visit-level indicators; existing Metrika, explicit consent only.
 * No new goals, no personal/form values, no session IDs, no URL payloads.
 */
(function () {
  "use strict";
  if (window.FXBOnlineFunnel) return;
  var KEY = "fxb_cookie_consent_v1";
  var METRIKA = 109945462;
  var PARAM = "fxb_online_funnel_v1";
  var ONLINE = [
    "/online-zanyatiya", "/podderzhivayushchie-online",
    "/onlajn-anglijskij-5-6-let", "/onlajn-anglijskij-7-10-let",
    "/onlajn-anglijskij-11-14-let", "/onlajn-anglijskij-15-17-let"
  ];
  for (var age = 5; age <= 12; age++) {
    ONLINE.push("/onlajn-anglijskij-dlya-detej-" + age + "-let");
  }
  var CITIES = ["moskva", "sankt-peterburg", "novosibirsk", "ekaterinburg", "kazan",
    "nizhnij-novgorod", "chelyabinsk", "samara", "omsk", "rostov-na-donu"];
  CITIES.forEach(function (slug) { ONLINE.push("/geo/" + slug); });
  var PILOT = [
    "/blog-vpr-po-anglijskomu-4-klass", "/blog-present-simple-detyam",
    "/spotlight-5-klass", "/blog-kak-prohodit-urok-onlajn",
    "/blog-present-simple-dlya-roditelej", "/blog-domashka-po-anglijskomu-roditel-bez-yazyka",
    "/blog-frazy-na-anglijskom-dlya-detej", "/blog-transkripciya-dlya-detej", "/test-uroven"
  ];
  var path = window.location.pathname.replace(/\/$/, "");
  var isOnline = ONLINE.indexOf(path) !== -1;
  if (!isOnline && PILOT.indexOf(path) === -1) return;
  var sent = Object.create(null);

  function consent() {
    try {
      var raw = window.localStorage.getItem(KEY);
      return !!(raw && JSON.parse(raw).v === "accept");
    } catch (_) { return false; }
  }

  function mark(name) {
    if (name !== "program_click" && name !== "form_open" && name !== "lead_ok") return;
    if (name !== "program_click" && !isOnline) return;
    if (!consent() || sent[name] || typeof window.ym !== "function") return;
    var data = {};
    data[PARAM] = name;
    try {
      window.ym(METRIKA, "params", data);
      sent[name] = true;
    } catch (_) { /* Analytics never interrupts navigation/submission. */ }
  }

  window.FXBOnlineFunnel = { mark: mark };
  document.addEventListener("click", function (event) {
    var target = event.target;
    if (!target || typeof target.closest !== "function") return;
    var link = target.closest("[data-seo-online] a[href], a[data-seo-online][href]");
    if (!link) return;
    // Read only the link's static href to validate membership. Never transmit it.
    if (ONLINE.indexOf(link.getAttribute("href")) !== -1) mark("program_click");
  }, true);
})();
