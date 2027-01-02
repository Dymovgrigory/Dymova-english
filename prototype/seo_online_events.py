"""Scoped online form correctness and consent-gated visit-parameter hooks.

Only the verified 14 landing and 10 national city routes are modified. Preserve full form
fields on pages with an embedded unit; footer-only age pages retain their
shorter existing form, with a correct age range. No new API or CRM writes.
"""
GEO = frozenset("geo/" + slug for slug in (
    "moskva", "sankt-peterburg", "novosibirsk", "ekaterinburg", "kazan",
    "nizhnij-novgorod", "chelyabinsk", "samara", "omsk", "rostov-na-donu",
))
GEO_LINK = '<a href="/online-zanyatiya">Английский для детей с 5 лет <span aria-hidden="true">→</span></a>'
GEO_LINK_MARKED = GEO_LINK.replace('<a ', '<a data-seo-online="geo-program" ', 1)
ONLINE = GEO | frozenset((
    "online-zanyatiya", "podderzhivayushchie-online",
    "onlajn-anglijskij-5-6-let", "onlajn-anglijskij-7-10-let",
    "onlajn-anglijskij-11-14-let", "onlajn-anglijskij-15-17-let",
    *("onlajn-anglijskij-dlya-detej-%d-let" % age for age in range(5, 13)),
))
LINK_PILOT = frozenset(("blog-vpr-po-anglijskomu-4-klass",
    "blog-present-simple-detyam", "spotlight-5-klass",
    "blog-kak-prohodit-urok-onlajn", "blog-present-simple-dlya-roditelej",
    "blog-domashka-po-anglijskomu-roditel-bez-yazyka",
    "blog-frazy-na-anglijskom-dlya-detej", "blog-transkripciya-dlya-detej", "test-uroven"))
MODAL = 'id="fxb-zayavka-modal"'
FORM = 'id="fxbZform"'
SCRIPT = '<script src="/wow/foxi-online-funnel.js?v=20261224-geo1" defer></script>\n'
FOOTER_SCRIPT = '<script>\n(function(){\n  if(window.__fxbMainZayavkaBound)return;'
OPEN = "fxbZvForm.hidden=false;fxbZvThx.hidden=true;fxbZ.hidden=false;document.body.style.overflow='hidden';"
SUCCESS = "if(data&&data.ok){window.fxbZSuccess();}"
AGE_OLD = '<option value="6–8 лет">6–8 лет</option><option value="7–9 лет">7–9 лет</option><option value="9–11 лет">9–11 лет</option>'
AGE_NEW = ''.join('<option value="%s">%s</option>' % (age, age)
                  for age in ("5–6 лет","7–10 лет","11–14 лет","15–17 лет"))

def _one(text, old, new):
    if text.count(old) != 1:
        raise ValueError("Online form anchor changed: " + old[:80])
    return text.replace(old, new, 1)

def _remove_footer_modal(footer):
    # The shared footer's own HTML modal is one standalone line and the
    # IIFE below is only its binding. Keep footer layout, styles, and links.
    lines = footer.splitlines(keepends=True)
    matches = [i for i, line in enumerate(lines) if MODAL in line]
    if len(matches) != 1 or FORM not in lines[matches[0]]:
        raise ValueError("Duplicate or changed footer modal")
    line = lines[matches[0]].strip()
    if not line.startswith('<div class="fxb-modal fxb-zmodal"') or not line.endswith("</div>"):
        raise ValueError("Footer modal markup changed")
    del lines[matches[0]]
    text = "".join(lines)
    if text.count(FOOTER_SCRIPT) != 1:
        raise ValueError("Footer modal script changed")
    start = text.index(FOOTER_SCRIPT)
    end = text.index("</script>", start) + len("</script>")
    script = text[start:end]
    if "fxbZopen" not in script or SUCCESS not in script:
        raise ValueError("Unexpected footer script")
    return text[:start] + text[end:]

def _patch_form(fragment, *, compact, online=True):
    if fragment.count(MODAL) != 1 or fragment.count(FORM) != 1:
        raise ValueError("Expected exactly one online form")
    if compact and online:
        fragment = _one(fragment, AGE_OLD, AGE_NEW)
    # Session Replay is consented in the existing analytics loader. Mask
    # the complete modal including dynamically inserted input fields, and
    # exclude implicit form analytics; our fixed success hook is separate.
    fragment = _one(fragment,
        '<div class="fxb-modal fxb-zmodal" id="fxb-zayavka-modal"',
        '<div class="fxb-modal fxb-zmodal ym-hide-content" id="fxb-zayavka-modal"')
    form_class = "fxb-zform js-form-proccess" if compact else "fxb-zform"
    fragment = _one(fragment,
        '<form class="' + form_class + '" id="fxbZform"',
        '<form class="' + form_class + ' ym-disable-submit" id="fxbZform"')
    if online:
        fragment = _one(fragment, OPEN,
            OPEN + "if(window.FXBOnlineFunnel)window.FXBOnlineFunnel.mark('form_open');")
    # Existing lead_submit/generate_lead callback is missing in stale static
    # fragments. Restore it after actual API success only; no new goal ID.
    success_hook = ("if(data&&data.ok){var fxbAccepted=typeof window.fxbTrackSiteLead==='function'&&window.fxbTrackSiteLead(data);"
                    + ("if(fxbAccepted&&window.FXBOnlineFunnel)window.FXBOnlineFunnel.mark('lead_ok');" if online else "")
                    + "window.fxbZSuccess();}")
    fragment = _one(fragment, SUCCESS, success_hook)
    # Lock immediately before fetch and clear on both response/error. Keep
    # validation and original request payload unchanged, including all fields.
    handler = "fxbForm.addEventListener('submit',function(e){\n      e.preventDefault();"
    fragment = _one(fragment, handler,
        "var fxbOnlineSending=false;\n    " + handler + "\n      if(fxbOnlineSending)return;")
    fragment = _one(fragment, "if(submitBtn)submitBtn.disabled=true;",
                    "fxbOnlineSending=true;if(submitBtn)submitBtn.disabled=true;")
    unlock = "if(submitBtn)submitBtn.disabled=false;"
    if fragment.count(unlock) != 2:
        raise ValueError("Online form release anchors changed")
    fragment = fragment.replace(unlock, "fxbOnlineSending=false;" + unlock)
    return fragment

def prepare(alias, content, footer):
    """Return source-specific content/footer; do not modify unrelated routes."""
    if alias not in ONLINE:
        return content, footer
    if alias in GEO:
        content = _one(content, GEO_LINK, GEO_LINK_MARKED)
    if content.count(MODAL) == 1:
        content = _patch_form(content, compact=False)
        footer = _remove_footer_modal(footer)
    elif content.count(MODAL) == 0:
        footer = _patch_form(footer, compact=True)
    else:
        raise ValueError("Unexpected number of content modals")
    if (content + footer).count(MODAL) != 1 or (content + footer).count(FORM) != 1:
        raise ValueError("Duplicate online form after normalization")
    return content, footer

def prepare_general(alias, content, footer, *, skip=False):
    """Normalize the exact same legacy form on other indexable pages only.

    Preserve current fields, required values, endpoint and form payload.
    Skip index/Christmas/noindex, and leave any new/custom content without the
    known stale success marker alone. The direct diagnostic form is untouched.
    """
    if skip or alias == "index" or alias in ONLINE:
        return content, footer
    if content.count(MODAL) == 1 and content.count(SUCCESS) == 1:
        content = _patch_form(content, compact=False, online=False)
        footer = _remove_footer_modal(footer)
    elif content.count(MODAL) == 0 and footer.count(MODAL) == 1 and footer.count(SUCCESS) == 1:
        footer = _patch_form(footer, compact=True, online=False)
    else:
        return content, footer
    if (content + footer).count(MODAL) != 1 or (content + footer).count(FORM) != 1:
        raise ValueError("Unexpected general form after normalization: " + alias)
    return content, footer

def snippet(alias):
    return SCRIPT if alias in ONLINE or alias in LINK_PILOT else ""
