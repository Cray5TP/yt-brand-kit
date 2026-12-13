"""Offline tests: config validation, YouTube output sizes, safe-area and avatar-circle checks."""
import copy
import io
import json
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import render  # noqa: E402

EXAMPLES = sorted((ROOT / "examples").glob("*.json")) + sorted((ROOT / "examples").glob("*.toml"))
BASE = {"name": "Test Co", "mark": "TEST", "tagline": "hello"}


def bad(**changes):
    cfg = copy.deepcopy(BASE)
    for k, v in changes.items():
        cfg[k] = v
    return cfg


# ---------- config validation ----------

def test_examples_exist_and_are_valid():
    assert len(EXAMPLES) >= 3
    for p in EXAMPLES:
        cfg = render.validate(render.load_config(p))
        assert cfg["glyph"]["style"] in render.STYLES


def test_defaults_are_filled_in():
    cfg = render.validate(BASE)
    assert cfg["fonts"] == {"display": "archivo-black", "tagline": "geist-mono"}
    assert cfg["glyph"]["style"] == "echo" and cfg["colors"]["bg"].startswith("#")


def test_short_hex_is_expanded():
    cfg = render.validate(bad(colors={"bg": "#000", "ink": "#fff", "accent": "#ff0", "muted": "#aaa"}))
    assert cfg["colors"]["bg"] == "#000000" and cfg["colors"]["accent"] == "#ffff00"


@pytest.mark.parametrize("changes, text", [
    ({"name": ""}, "name"),
    ({"mark": "A"}, "mark"),
    ({"mark": "TOO LONG MARK"}, "mark"),
    ({"tagline": "x" * 49}, "tagline"),
    ({"colors": {"bg": "navy"}}, "colors.bg"),
    ({"colors": {"bg": "#101010", "ink": "#202020"}}, "contrast"),
    ({"colors": {"shade": "#ffffff"}}, "colors.shade"),
    ({"fonts": {"display": "comic-sans"}}, "fonts.display"),
    ({"glyph": {"style": "spiral"}}, "glyph.style"),
    ({"glyph": {"index": 4}}, "glyph.index"),
    ({"glyph": {"labels": ["a", "b", "c", "d"]}}, "glyph.labels"),
])
def test_invalid_configs_are_rejected_with_a_reason(changes, text):
    with pytest.raises(render.ConfigError) as e:
        render.validate(bad(**changes))
    assert text in str(e.value)


def test_all_problems_are_reported_at_once():
    with pytest.raises(render.ConfigError) as e:
        render.validate({"mark": "x", "colors": {"bg": "red"}})
    assert str(e.value).count("\n  - ") >= 3


def test_validate_does_not_modify_input():
    cfg = copy.deepcopy(BASE)
    render.validate(cfg)
    assert cfg == BASE


def test_toml_and_json_load_the_same_shape(tmp_path):
    (tmp_path / "a.toml").write_text('name = "A Co"\nmark = "AB"\n[glyph]\nstyle = "lens"\n')
    (tmp_path / "a.json").write_text(json.dumps({"name": "A Co", "mark": "AB", "glyph": {"style": "lens"}}))
    assert render.validate(render.load_config(tmp_path / "a.toml")) == render.validate(render.load_config(tmp_path / "a.json"))


def test_cli_check_reports_errors(tmp_path):
    p = tmp_path / "x.json"
    p.write_text(json.dumps({"name": "X"}))
    with pytest.raises(SystemExit) as e:
        render.main([str(p), "--check"])
    assert "mark" in str(e.value)


def test_spec_constants():
    # banner 2560x1440, mobile safe area 1546x423 centred, desktop 2560x423
    assert render.SIZES["banner"] == (2560, 1440) and render.SIZES["profile"] == (800, 800)
    x, y, w, h = render.SAFE["mobile"]
    assert (w, h) == (1546, 423) and abs(x - (2560 - w) / 2) <= 1 and abs(y - (1440 - h) / 2) <= 1
    assert render.SAFE["tablet"][2:] == (1855, 423) and render.SAFE["desktop"][2:] == (2560, 423)


# ---------- rendering (needs headless Chromium, no network) ----------

@pytest.fixture(scope="session")
def renderer():
    r = render.Renderer()
    yield r
    r.close()


@pytest.fixture(scope="session")
def kits(renderer, tmp_path_factory):
    base = tmp_path_factory.mktemp("kits")
    out = {}
    for p in EXAMPLES:
        cfg = render.validate(render.load_config(p))
        out[p.stem] = (cfg, base / p.stem, renderer.kit(cfg, base / p.stem))
    return out


def test_output_sizes_match_youtube_specs(kits):
    for stem, (cfg, d, res) in kits.items():
        assert Image.open(d / "banner.png").size == (2560, 1440), stem
        assert Image.open(d / "banner_guide.png").size == (2560, 1440), stem
        assert Image.open(d / "profile.png").size == (800, 800), stem
        assert (d / "banner.png").stat().st_size < 6 * 1024 * 1024, "YouTube banner limit is 6 MB"
        assert (d / "profile.png").stat().st_size < 4 * 1024 * 1024
        assert Image.open(d / "profile_sizes.png").size == (420, 260)
        assert Image.open(d / "preview.png").size == (1400, 480)
        assert {"banner.png", "banner_guide.png", "profile.png", "profile_sizes.png", "preview.png"} <= set(res["files"])


def test_banner_is_not_blank_and_uses_the_brand_colours(kits):
    for stem, (cfg, d, _) in kits.items():
        px = np.asarray(Image.open(d / "banner.png").convert("RGB")).reshape(-1, 3)
        assert len(np.unique(px, axis=0)) > 50, stem
        bg = tuple(int(cfg["colors"]["bg"][i:i + 2], 16) for i in (1, 3, 5))
        assert np.abs(px[0].astype(int) - bg).max() < 40, "corner pixel should be near the bg colour (vignette allowed)"


def test_guide_differs_from_banner_only_where_guides_are_drawn(kits):
    for stem, (cfg, d, _) in kits.items():
        a = np.asarray(Image.open(d / "banner.png").convert("RGB")).astype(int)
        b = np.asarray(Image.open(d / "banner_guide.png").convert("RGB")).astype(int)
        diff = np.abs(a - b).max(axis=2) > 0
        assert diff.any() and not diff[:, :].all()
        ys = np.nonzero(diff.any(axis=1))[0]
        assert ys.min() >= 400 and ys.max() <= 940, "guides stay around the 508..931 band"


def test_foreground_is_inside_every_device_safe_area(kits):
    for stem, (cfg, d, res) in kits.items():
        sa = res["safe_area"]
        assert sa["inside_mobile_pct"] == 100.0, (stem, sa)
        assert sa["inside_tablet_pct"] == 100.0 and sa["inside_desktop_pct"] == 100.0
        x0, y0, x1, y1 = sa["bbox"]
        mx, my, mw, mh = render.SAFE["mobile"]
        assert mx <= x0 and x1 <= mx + mw and my <= y0 and y1 <= my + mh


@pytest.mark.parametrize("style", render.STYLES)
def test_worst_case_text_still_fits(renderer, style):
    cfg = render.validate({"name": "W", "mark": "WWWWWWWWWW", "tagline": "W" * 48,
                           "glyph": {"style": style, "index": 9, "labels": ["abcdefghijkl"] * 3}})
    sa = renderer.safe_report(cfg)
    assert sa["inside_mobile_pct"] == 100.0, sa


def test_profile_foreground_stays_inside_the_avatar_circle(renderer, kits):
    yy, xx = np.mgrid[:800, :800]
    outside = (xx - 400) ** 2 + (yy - 400) ** 2 > 400 ** 2
    for stem, (cfg, d, _) in kits.items():
        fg = np.asarray(renderer.shot(cfg, "profile", fg=True)).max(axis=2) > 24
        assert not (fg & outside).any(), stem
        assert fg.sum() > 2000, "mark should not be tiny"


def test_animation_starts_empty_and_ends_on_the_still(renderer, kits):
    cfg = kits["northwind-lab"][0]
    page = renderer.page(cfg, "sting")

    def frame(t):
        page.evaluate(f"render({t})")
        return np.asarray(Image.open(io.BytesIO(page.screenshot())).convert("RGB")).astype(int)

    first, last = frame(0), frame(3.0)
    page.close()
    assert last.shape == (1080, 1920, 3)
    assert np.abs(first - last).max() > 100, "t=0 should be mostly empty, t=3 the full mark"
