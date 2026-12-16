"""Renders the README images from these HTML files (data comes from analysis/*.json and examples/).
    python assets/src/render.py            all stills
    python assets/src/render.py hero fig1  some stills
"""
import json
import pathlib
import sys

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import ko_util
KO = "--ko" in sys.argv   # python render.py --ko -> *.ko.png, Korean text from ko_texts.py (numbers stay from the data)
SUF = ".ko" if KO else ""
ROOT = HERE.parent.parent
OUT = HERE.parent
SIZES = {"hero": (1280, 640), "results": (1280, 520), "fig1": (1280, 720), "fig2": (1280, 520), "fig3": (1280, 540), "fig4": (1280, 310)}
STEMS = ["northwind-lab", "paper-owl", "quiet-orbit", "static-bloom"]


def data():
    cfgs = {}
    for s in STEMS:
        p = next((ROOT / "examples").glob(s + ".*"))
        cfgs[s] = p.read_text(encoding="utf-8")
    meta = {}
    for s in STEMS:
        sa = json.loads((ROOT / "examples" / s / "safe_area.json").read_text())
        meta[s] = sa
    return {"bench": json.loads((ROOT / "analysis" / "bench.json").read_text()),
            "safe": json.loads((ROOT / "analysis" / "safe_area.json").read_text()),
            "stems": STEMS, "kits": meta, "cfgs": cfgs,
            "names": {"northwind-lab": "Northwind Lab", "paper-owl": "Paper Owl", "quiet-orbit": "Quiet Orbit", "static-bloom": "Static Bloom"},
            "styles": {"northwind-lab": "echo", "paper-owl": "lens", "quiet-orbit": "slit", "static-bloom": "echo"}}


def open_page(browser, name, w, h, scale=1):
    page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
    page.add_init_script("window.D = " + json.dumps(data()))
    src = HERE / f"{name}.html"
    if KO:
        import ko_texts
        src = HERE / f"_{name}.ko.html"
        src.write_text(ko_util.localize(src.with_name(f"{name}.html").read_text(encoding="utf-8"), ko_texts.PAIRS[name]), encoding="utf-8")
    page.goto(src.as_uri())
    page.wait_for_load_state("networkidle")
    page.evaluate("document.fonts.ready")
    if KO:
        src.unlink()
    return page


if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if a != "--ko"] or list(SIZES)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for n in names:
            w, h = SIZES[n]
            page = open_page(b, n, w, h, 2)
            page.screenshot(path=str(OUT / f"{n}{SUF}.png"), clip={"x": 0, "y": 0, "width": w, "height": h})
            print("wrote", OUT / f"{n}{SUF}.png")
        b.close()
    if KO:
        (HERE / ko_util.CSS).unlink(missing_ok=True)
