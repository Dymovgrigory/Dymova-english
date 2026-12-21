"""Build-time validation for title and canonical tags on sitemap pages."""
import pytest

from build_static_site import validate_sitemap_seo


def _write_fixture(tmp_path, html):
    page = tmp_path / "sample" / "index.html"
    page.parent.mkdir(parents=True)
    page.write_text(html, encoding="utf-8")
    sitemap = tmp_path / "sitemap.xml"
    sitemap.write_text(
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        '<url><loc>https://example.test/sample</loc></url></urlset>',
        encoding="utf-8",
    )
    return sitemap


def test_accepts_nonempty_title_and_canonical(tmp_path):
    sitemap = _write_fixture(
        tmp_path,
        '<html><head><title>Sample page</title>'
        '<link rel="canonical" href="https://example.test/sample"></head></html>',
    )

    validate_sitemap_seo(str(sitemap), str(tmp_path))


@pytest.mark.parametrize(
    ("html", "message"),
    [
        ('<html><head><title> </title><link rel="canonical" href="/sample"></head></html>', "пустой title"),
        ('<html><head><title>Sample</title></head></html>', "пустой canonical"),
    ],
)
def test_rejects_missing_seo_metadata(tmp_path, html, message):
    sitemap = _write_fixture(tmp_path, html)

    with pytest.raises(ValueError, match=message):
        validate_sitemap_seo(str(sitemap), str(tmp_path))
