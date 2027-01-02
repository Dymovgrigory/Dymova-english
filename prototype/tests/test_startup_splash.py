"""Synchronous conversion startup regression: actual wrapped pages, not mocks."""
from pathlib import Path
import json
import pytest
from build_static_site import build_head, wrap_page
ROOT = Path(__file__).resolve().parents[1]
AGE = {
    "doshkolniki": "page_doshkolniki.html",
    "mladshie-shkolniki": "page_mladshie_shkolniki.html",
    "podrostki": "page_podrostki.html",
    "onlajn-anglijskij-5-6-let": "page_onlajn_anglijskij_5_6_let.html",
    "onlajn-anglijskij-7-10-let": "page_onlajn_anglijskij_7_10_let.html",
    "onlajn-anglijskij-11-14-let": "page_onlajn_anglijskij_11_14_let.html",
    "onlajn-anglijskij-15-17-let": "page_onlajn_anglijskij_15_17_let.html",
    **{f"onlajn-anglijskij-dlya-detej-{age}-let": f"page_onlajn_anglijskij_dlya_detej_{age}_let.html" for age in range(5,13)},
}
GEO = {f"geo/{slug}": "page_geo_"+slug.replace("-","_")+".html" for slug in ("moskva","sankt-peterburg","novosibirsk","ekaterinburg","kazan","nizhnij-novgorod","chelyabinsk","samara","omsk","rostov-na-donu")}
CONVERSION = {
    "index": "main_combined_v7.html",
    "online-zanyatiya": "page_online_zanyatiya.html",
    "podderzhivayushchie-online": "page_podderzhivayushchie_online.html",
    "probnoe-zanyatie": "page_probnoe_zanyatie.html",
    "tseny": "page_tseny.html",
    "diagnostika": "page_diagnostika.html",
    **AGE, **GEO,
}
def html(alias):
    return wrap_page(alias, (ROOT/CONVERSION[alias]).read_text(), (ROOT/"block_shapka.html").read_text(),
                     (ROOT/"block_footer.html").read_text(), {}, False)
@pytest.mark.parametrize("alias",list(CONVERSION))
def test_conversion_has_no_startup_overlay_or_early_3d_fetch(alias):
    source=html(alias)
    assert 'id="fxb-splash"' not in source, f"{alias}: startup overlay still emitted"
    assert "__fxbPre" not in source, f"{alias}: eager model fetch remains"
    assert "foxi-splash.glb" not in source, f"{alias}: startup GLB reference remains"
    assert 'rel="modulepreload"' not in source, f"{alias}: startup 3D preloads remain"
@pytest.mark.parametrize("alias",list(CONVERSION))
def test_conversion_preserves_nonblocking_mascot_importmap_and_lead_widget(alias):
    source=html(alias)
    assert source.count('type="importmap"') == 1
    assert source.index('type="importmap"') < source.index('type="module"')
    assert '/mascot/mascot.js' in source
    assert '/wow/foxi-lead-modal.js' in source
    assert 'data-fxb-zayavka' in source
def test_editorial_page_preserves_previous_splash():
    source=wrap_page("about","<main><h1>О школе</h1></main>","<header></header>","<footer></footer>",{},False)
    assert 'id="fxb-splash"' in source
    assert "foxi-splash.glb" in source
    assert source.count('type="importmap"') == 1
if __name__=="__main__":
    # runtime fixtures use actual wrapped source, independent of build output and large media
    import sys
    dest=Path(sys.argv[1]);dest.mkdir(parents=True,exist_ok=True)
    for alias in ("index","online-zanyatiya","onlajn-anglijskij-7-10-let","probnoe-zanyatie"):
        (dest/(alias+".html")).write_text(html(alias))
    (dest/"fixture-manifest.json").write_text(json.dumps(["index","online-zanyatiya","onlajn-anglijskij-7-10-let","probnoe-zanyatie"]))
