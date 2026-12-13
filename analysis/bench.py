"""Time a full brand kit. Writes analysis/bench.json.
    python analysis/bench.py [runs]

warm   = one Chromium already running, kit written to a fresh folder (banner, guide, profile, sizes sheet, preview, safe-area report)
sting  = the same plus the 3 s intro sting (90 frames + ffmpeg)
cli    = a whole `python render.py <config>` process, Chromium start-up included
"""
import json
import platform
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import render  # noqa: E402

RUNS = int(sys.argv[1]) if len(sys.argv) > 1 else 5
EXAMPLES = sorted((ROOT / "examples").glob("*.json")) + sorted((ROOT / "examples").glob("*.toml"))


def med(v):
    return round(statistics.median(v), 2)


if __name__ == "__main__":
    out = {"runs": RUNS, "python": platform.python_version(), "os": platform.platform(), "kits": {}}
    r = render.Renderer()
    with tempfile.TemporaryDirectory() as tmp:
        for p in EXAMPLES:
            cfg = render.validate(render.load_config(p))
            warm, files = [], 0
            for i in range(RUNS):
                res = r.kit(cfg, Path(tmp) / f"{p.stem}-w{i}")
                warm.append(res["seconds"]); files = len(res["files"])
            t0 = time.perf_counter()
            res = r.kit(cfg, Path(tmp) / f"{p.stem}-s", sting=True)
            sting = round(time.perf_counter() - t0, 2)
            cli = []
            for i in range(3):
                t0 = time.perf_counter()
                subprocess.run([sys.executable, str(ROOT / "render.py"), str(p), "-o", str(Path(tmp) / f"{p.stem}-c{i}")], check=True, capture_output=True)
                cli.append(time.perf_counter() - t0)
            sizes = {f: (Path(tmp) / f"{p.stem}-s" / f).stat().st_size for f in res["files"]}
            out["kits"][p.stem] = {"assets": files, "assets_with_sting": len(res["files"]), "warm_s": warm, "warm_median_s": med(warm),
                                   "with_sting_s": sting, "cli_s": [round(x, 2) for x in cli], "cli_median_s": med(cli),
                                   "bytes": sizes}
    r.close()
    allw = [x for k in out["kits"].values() for x in k["warm_s"]]
    out["warm_median_all_s"] = med(allw)
    out["cli_median_all_s"] = med([x for k in out["kits"].values() for x in k["cli_s"]])
    out["with_sting_median_s"] = med([k["with_sting_s"] for k in out["kits"].values()])
    (Path(__file__).parent / "bench.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "kits"}, indent=2))
    for k, v in out["kits"].items():
        print(k, v["assets"], v["warm_median_s"], v["with_sting_s"], v["cli_median_s"])
