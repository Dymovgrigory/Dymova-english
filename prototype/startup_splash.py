"""Keep lead-oriented content usable before all decorative assets load.

The full-screen legacy preloader is retained on unrelated editorial pages.
These route aliases are static build identifiers, not user-supplied URLs.
The separate site mascot may still start after load/idle; it does not block
pointer input and already honors reduced-motion.
"""
CONVERSION_ALIASES = frozenset((
    "index", "online-zanyatiya", "podderzhivayushchie-online",
    "probnoe-zanyatie", "tseny", "diagnostika",
    "doshkolniki", "mladshie-shkolniki", "podrostki",
    "onlajn-anglijskij-5-6-let", "onlajn-anglijskij-7-10-let",
    "onlajn-anglijskij-11-14-let", "onlajn-anglijskij-15-17-let",
    *("onlajn-anglijskij-dlya-detej-%d-let" % age for age in range(5, 13)),
    *("geo/" + slug for slug in (
        "moskva", "sankt-peterburg", "novosibirsk", "ekaterinburg", "kazan",
        "nizhnij-novgorod", "chelyabinsk", "samara", "omsk", "rostov-na-donu",
    )),
))

def blocking_preloader_enabled(alias: str) -> bool:
    return alias not in CONVERSION_ALIASES
