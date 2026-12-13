"""How much of the foreground (mark + echoes + tagline) lands inside each YouTube banner crop?

Renders N random valid configs twice: with the template's auto-fit, and with a fixed mark size
(cap height 150 px, what you get by eyeballing it). Writes analysis/safe_area.json.
    python analysis/safe_area.py [N]
"""
import json
import random
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import render  # noqa: E402

N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
rng = random.Random(7)
ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
WORDS = "weekly build notes slow fast science garden night maps code lab paper orbit signal quiet bright tiny".split()
PALETTES = [("#101418", "#f2f4f7", "#ff7a3d", "#8a94a3"), ("#f1ead9", "#1f2a2e", "#c2410c", "#6b6558"), ("#0d1b2a", "#e8f1f8", "#4cc9f0", "#8a9db3")]


def random_cfg():
    n = rng.randint(2, 10)
    mark = "".join(rng.choice(ALPHA) for _ in range(n))
    tag = " ".join(rng.choice(WORDS) for _ in range(rng.randint(0, 8)))[:48].strip()
    bg, ink, acc, mut = rng.choice(PALETTES)
    style = rng.choice(render.STYLES)
    return render.validate({
        "name": "Random " + mark, "mark": mark, "tagline": tag,
        "colors": {"bg": bg, "ink": ink, "accent": acc, "muted": mut},
        "fonts": {"display": rng.choice(render.FONT_KEYS), "tagline": rng.choice(render.FONT_KEYS)},
        "glyph": {"style": style, "index": rng.randrange(n), "handle": rng.random() < .5,
                  "labels": [rng.choice(WORDS) for _ in range(rng.randint(0, 3))]},
    })


def summarize(rows):
    out = {}
    for dev in ("mobile", "tablet", "desktop"):
        v = [r[f"inside_{dev}_pct"] for r in rows]
        out[dev] = {"configs_fully_inside_pct": round(100 * sum(x == 100.0 for x in v) / len(v), 1),
                    "mean_foreground_inside_pct": round(statistics.mean(v), 2), "worst_pct": min(v)}
    return out


if __name__ == "__main__":
    r = render.Renderer()
    t0 = time.perf_counter()
    cfgs = [random_cfg() for _ in range(N)]
    fitted = [r.safe_report(c) for c in cfgs]
    fixed = [r.safe_report(c, cap=150) for c in cfgs]
    res = {"configs": N, "seed": 7, "seconds": round(time.perf_counter() - t0, 1),
           "styles": {s: sum(c["glyph"]["style"] == s for c in cfgs) for s in render.STYLES},
           "auto_fit": summarize(fitted), "fixed_cap_150px": summarize(fixed)}
    r.close()
    (Path(__file__).parent / "safe_area.json").write_text(json.dumps(res, indent=2) + "\n")
    print(json.dumps(res, indent=2))
