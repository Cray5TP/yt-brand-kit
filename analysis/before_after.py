"""Builds assets/before-after.png: the same brand with a mark size fixed by eye (cap height 150 px) vs. the template's auto-fit,
both drawn with the safe-area guide. Needs Playwright + Chrome, like render.py itself.  Run: python analysis/before_after.py"""
import copy
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import render as R

def compose(before, after, cap_b, cap_a, out, W=1600, pad=30):
    """Two labelled panels (Before / After) with a wrapped caption under each, dark background."""
    pw = (W - 3 * pad) // 2
    f = lambda s: ImageFont.load_default(s)
    def wrap(t, font):
        lines, cur = [], ""
        for w in t.split():
            if font.getlength((cur + " " + w).strip()) > pw: lines.append(cur); cur = w
            else: cur = (cur + " " + w).strip()
        return "\n".join(lines + [cur])
    ims = []
    for im in (before, after):
        im = im.convert("RGB"); ims.append(im.resize((pw, round(im.height * pw / im.width)), Image.Resampling.LANCZOS))
    ph = max(i.height for i in ims)
    caps = [wrap(c, f(22)) for c in (cap_b, cap_a)]
    ch = max(c.count("\n") + 1 for c in caps) * 30
    can = Image.new("RGB", (W, pad + 56 + ph + 18 + ch + pad), (28, 30, 34)); d = ImageDraw.Draw(can)
    for i, (im, label, cap) in enumerate(zip(ims, ("Before", "After"), caps)):
        x = pad + i * (pw + pad)
        d.text((x, pad), label, font=f(34), fill=(240, 240, 240))
        can.paste(im, (x, pad + 56))
        d.multiline_text((x, pad + 56 + ph + 18), cap, font=f(22), fill=(175, 180, 190), spacing=6)
    can.save(out)


cfg = copy.deepcopy(R.load_config(ROOT / "examples" / "northwind-lab.json"))
cfg["mark"] = "NORTHWINDS"                                  # a long 10-letter mark
r = R.Renderer()
try:
    fixed = r.shot(cfg, "banner", guide=True, cap=150)
    auto = r.shot(cfg, "banner", guide=True)
    pf, pa = (r.safe_report(cfg, cap=150)["inside_mobile_pct"], r.safe_report(cfg)["inside_mobile_pct"])
finally:
    r.close()
compose(fixed, auto,
        f"Mark size fixed by eye (150 px cap height): {pf:.1f}% of the lettering is inside the mobile-visible box, the rest is cut off on phones.",
        f"Same config through the template's auto-fit: {pa:.1f}% inside the mobile-visible box. Guide overlay shows the device crops.",
        ROOT / "assets" / "before-after.png")
print(pf, pa)
