"""yt-brand-kit: a small JSON/TOML brand config -> YouTube banner, profile picture, previews and an intro sting.

    python render.py examples/northwind-lab.json                 # -> out/northwind-lab/*.png
    python render.py examples/*.json -o examples --sting         # also an intro sting (needs ffmpeg)
    python render.py my-brand.toml --check                       # validate only, render nothing
"""
import argparse
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
import tomllib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).parent
SIZES = {"banner": (2560, 1440), "profile": (800, 800), "sting": (1920, 1080)}
# YouTube banner safe areas (x, y, w, h) on the 2560x1440 canvas
SAFE = {"mobile": (507, 508, 1546, 423), "tablet": (353, 508, 1855, 423), "desktop": (0, 508, 2560, 423)}
FONT_KEYS = ("archivo-black", "fraunces", "instrument-serif", "geist-mono")
STYLES = ("echo", "lens", "slit")
FPS, T_END = 30, 3.0
FFMPEG = shutil.which("ffmpeg") or r"C:\ffmpeg\ffmpeg.exe"


class ConfigError(ValueError):
    pass


def _lum(hex_):
    r, g, b = (int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5))
    f = lambda v: v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)


def contrast(a, b):
    hi, lo = sorted((_lum(a), _lum(b)), reverse=True)
    return (hi + .05) / (lo + .05)


def load_config(path):
    path = Path(path)
    raw = path.read_bytes()
    return tomllib.loads(raw.decode("utf-8")) if path.suffix == ".toml" else json.loads(raw)


def validate(cfg):
    """Return the config with defaults filled in, or raise ConfigError listing every problem."""
    errs = []
    cfg = json.loads(json.dumps(cfg))                     # deep copy
    cfg.setdefault("tagline", "")
    cfg.setdefault("colors", {})
    cfg.setdefault("fonts", {})
    cfg.setdefault("glyph", {})
    cfg["fonts"] = {"display": "archivo-black", "tagline": "geist-mono", **cfg["fonts"]}
    cfg["glyph"] = {"style": "echo", "index": 0, "handle": True, "labels": [], **cfg["glyph"]}
    if not isinstance(cfg.get("name"), str) or not cfg["name"].strip():
        errs.append("name: required, non-empty text")
    mark = cfg.get("mark")
    if not isinstance(mark, str) or not re.fullmatch(r"[A-Za-z0-9&!?-]{2,10}", mark):
        errs.append("mark: required, 2-10 characters from A-Z a-z 0-9 & ! ? -")
    if not isinstance(cfg["tagline"], str) or len(cfg["tagline"]) > 48:
        errs.append("tagline: text of at most 48 characters")
    defaults = {"bg": "#101418", "ink": "#f2f4f7", "accent": "#ff7a3d", "muted": "#8a94a3"}
    cols = {**defaults, **cfg["colors"]}
    for k, v in cols.items():
        if k not in defaults:
            errs.append(f"colors.{k}: unknown key (use bg, ink, accent, muted)")
        elif not isinstance(v, str) or not re.fullmatch(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", v):
            errs.append(f"colors.{k}: must be #rgb or #rrggbb, got {v!r}")
        elif len(v) == 4:
            cols[k] = "#" + "".join(ch * 2 for ch in v[1:])
    if not any(e.startswith("colors") for e in errs):
        for k, need in (("ink", 4.5), ("accent", 3.0), ("muted", 3.0)):
            r = contrast(cols[k].lower(), cols["bg"].lower())
            if r < need:
                errs.append(f"colors.{k}: contrast against bg is {r:.1f}:1, needs at least {need}:1")
    cfg["colors"] = {k: v.lower() for k, v in cols.items()}
    for k, v in cfg["fonts"].items():
        if k not in ("display", "tagline"):
            errs.append(f"fonts.{k}: unknown key (use display, tagline)")
        elif v not in FONT_KEYS:
            errs.append(f"fonts.{k}: {v!r} is not bundled, choose one of {', '.join(FONT_KEYS)}")
    g = cfg["glyph"]
    if g["style"] not in STYLES:
        errs.append(f"glyph.style: choose one of {', '.join(STYLES)}")
    if not isinstance(g["index"], int) or isinstance(g["index"], bool) or not 0 <= g["index"] < len(mark if isinstance(mark, str) else ""):
        errs.append("glyph.index: integer position of a letter in mark (0 = first)")
    if not (isinstance(g["labels"], list) and len(g["labels"]) <= 3 and all(isinstance(x, str) and len(x) <= 12 for x in g["labels"])):
        errs.append("glyph.labels: up to 3 short texts (12 characters each)")
    if errs:
        raise ConfigError("invalid brand config:\n  - " + "\n  - ".join(errs))
    return cfg


def circle(img, s):
    """img resized to s x s plus an anti-aliased round mask (how YouTube crops the avatar)."""
    mask = Image.new("L", (s * 4, s * 4))
    ImageDraw.Draw(mask).ellipse([0, 0, s * 4, s * 4], fill=255)
    return img.resize((s, s), Image.Resampling.LANCZOS), mask.resize((s, s), Image.Resampling.LANCZOS)


def profile_sizes(profile, out):
    """The avatar at 98, 48 and 32 px on a light and a dark page."""
    sheet = Image.new("RGB", (420, 260), "white")
    ImageDraw.Draw(sheet).rectangle([0, 130, 420, 260], fill="#0f0f0f")
    for y0 in (16, 146):
        x = 16
        for s in (98, 48, 32):
            im, m = circle(profile, s)
            sheet.paste(im, (x, y0), m)
            x += s + 24
    sheet.save(out)


def preview(banner, profile, out):
    """Desktop band, mobile band and the avatar, on one grey sheet."""
    sheet = Image.new("RGB", (1400, 480), "#bdbdbd")
    sheet.paste(banner.crop((0, 508, 2560, 931)).resize((1380, 228)), (10, 10))
    sheet.paste(banner.crop((507, 508, 2053, 931)).resize((780, 213)), (10, 252))
    x = 820
    for s in (220, 98, 48):
        im, m = circle(profile, s)
        sheet.paste(im, (x, 252), m)
        x += s + 20
    sheet.save(out)


class Renderer:
    """One headless Chromium that renders template.html for a validated config."""

    def __init__(self):
        from playwright.sync_api import sync_playwright
        self._pw = sync_playwright().start()
        try:
            self.browser = self._pw.chromium.launch()
        except Exception:                                  # no bundled chromium: use an installed Chrome
            self.browser = self._pw.chromium.launch(channel="chrome")

    def close(self):
        self.browser.close()
        self._pw.stop()

    def page(self, cfg, view, guide=False, fg=False, cap=None):
        w, h = SIZES[view]
        page = self.browser.new_page(viewport={"width": w, "height": h})
        page.add_init_script("window.CONFIG = " + json.dumps(cfg))
        q = f"view={view}" + ("&guide=1" if guide else "") + ("&fg=1" if fg else "") + (f"&cap={cap}" if cap else "")
        page.goto((HERE / "template.html").as_uri() + "?" + q)
        page.wait_for_selector("body[data-ready='1']", state="attached")
        return page

    def shot(self, cfg, view, out=None, **kw):
        page = self.page(cfg, view, **kw)
        png = page.screenshot(path=str(out) if out else None)
        page.close()
        return Image.open(io.BytesIO(png)).convert("RGB")

    def safe_report(self, cfg, cap=None):
        """Render only the foreground (white on black) and measure how much of it sits in each device crop."""
        a = np.asarray(self.shot(cfg, "banner", fg=True, cap=cap)).max(axis=2) > 24
        ys, xs = np.nonzero(a)
        total = int(a.sum())
        rep = {"bbox": [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1], "foreground_px": total}
        for k, (x, y, w, h) in SAFE.items():
            rep[f"inside_{k}_pct"] = round(100 * int(a[y:y + h, x:x + w].sum()) / total, 2)
        return rep

    def sting(self, cfg, out):
        with tempfile.TemporaryDirectory() as tmp:
            page = self.page(cfg, "sting")
            for i in range(int(T_END * FPS) + 1):
                page.evaluate(f"render({i / FPS})")
                page.screenshot(path=f"{tmp}/{i:04d}.png")
            page.close()
            subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/%04d.png",
                            "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(out)], check=True)

    def kit(self, cfg, out, sting=False):
        """Write the whole kit into out/ and return {'seconds': ..., 'files': [...], 'safe_area': {...}}."""
        out = Path(out)
        out.mkdir(parents=True, exist_ok=True)
        t0 = time.perf_counter()
        banner = self.shot(cfg, "banner", out / "banner.png")
        self.shot(cfg, "banner", out / "banner_guide.png", guide=True)
        profile = self.shot(cfg, "profile", out / "profile.png")
        profile_sizes(profile, out / "profile_sizes.png")
        preview(banner, profile, out / "preview.png")
        rep = self.safe_report(cfg)
        (out / "safe_area.json").write_text(json.dumps(rep, indent=2) + "\n")
        if sting:
            self.sting(cfg, out / "sting.mp4")
        files = sorted(p.name for p in out.iterdir() if p.suffix in (".png", ".mp4"))
        return {"seconds": round(time.perf_counter() - t0, 2), "files": files, "safe_area": rep}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("configs", nargs="+", help=".json or .toml brand configs")
    ap.add_argument("-o", "--out", default="out", help="output folder; each kit goes to <out>/<config name>/")
    ap.add_argument("--sting", action="store_true", help="also render sting.mp4 (3 s intro, needs ffmpeg)")
    ap.add_argument("--check", action="store_true", help="validate the configs and stop")
    args = ap.parse_args(argv)
    cfgs = []
    for c in args.configs:
        try:
            cfgs.append((Path(c).stem, validate(load_config(c))))
        except ConfigError as e:
            sys.exit(f"{c}: {e}")
    if args.check:
        print(f"{len(cfgs)} config(s) valid")
        return
    r = Renderer()
    try:
        for stem, cfg in cfgs:
            res = r.kit(cfg, Path(args.out) / stem, sting=args.sting)
            sa = res["safe_area"]
            print(f"{stem}: {len(res['files'])} files in {res['seconds']} s; foreground inside mobile safe area {sa['inside_mobile_pct']}%")
    finally:
        r.close()


if __name__ == "__main__":
    main()
