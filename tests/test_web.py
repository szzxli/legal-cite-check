from pathlib import Path

from legalcite import DISCLAIMER

ROOT = Path(__file__).resolve().parent.parent


def test_web_makes_no_api_calls():
    for name in ("app.js", "extract.js"):
        src = (ROOT / "web" / name).read_text(encoding="utf-8")
        assert "fetch(" not in src, name
        assert "XMLHttpRequest" not in src, name


REDIRECT_TARGET = "https://verifycites.com/legal/"


def _is_redirect_page(html):
    return 'http-equiv="refresh"' in html and REDIRECT_TARGET in html


def test_web_disclaimer_present_and_no_close_button():
    html = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
    assert "dismiss" not in html.lower()
    if _is_redirect_page(html):
        # web/index.html now redirects to verifycites.com/legal/; the exact
        # disclaimer still ships in the web UI strings in this repo.
        assert 'rel="canonical" href="' + REDIRECT_TARGET + '"' in html
        assert DISCLAIMER in (ROOT / "web" / "i18n.js").read_text(encoding="utf-8")
    else:
        assert DISCLAIMER in html
        assert "goatcounter" in html.lower()


def test_no_forbidden_words_in_labels():
    from legalcite.labels import LABELS
    joined = " ".join(LABELS).lower()
    for word in ("fabricated", "fake", "hallucinated"):
        assert word not in joined
