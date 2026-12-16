<p align="center"><img src="assets/hero.png" alt="One config, a full YouTube brand kit. 2.8 s measured." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.11%2B-338ced?style=flat-square" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/tests-28_passing-00a888?style=flat-square" alt="28 tests passing">
  <a href="CREDITS.md"><img src="https://img.shields.io/badge/fonts-OFL_only-d28e05?style=flat-square" alt="OFL fonts"></a>
</p>

<h1 align="center">🎬 A full YouTube brand kit<br>from a 9-line config, in 2.8 seconds.</h1>

<h3 align="center">One HTML template and one <code>render.py</code> turn a JSON or TOML file into a banner with safe-area guide, avatar, size sheet and intro sting.<br>Timed on 4 example brands, 5 runs each. Layout checked on 200 random configs.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>⏱️ 2.8 s</h2><b>median time for the whole kit</b><br><sub>5 images + a safe-area report; 4.8 s from a cold command line</sub></td>
<td align="center" width="33%"><h2>📐 200 / 200</h2><b>random configs fit the mobile crop</b><br><sub>a fixed 150 px mark: 192 / 200 (96%)</sub></td>
<td align="center" width="33%"><h2>🧪 28</h2><b>offline tests</b><br><sub>config rules, YouTube sizes, safe area, avatar circle</sub></td>
</tr></table>

<p align="center"><a href="#-install">🚀 Install</a> · <a href="#-results">📊 Results</a> · <a href="#%EF%B8%8F-how-it-works">⚙️ How it works</a> · <a href="#%EF%B8%8F-limits">⚠️ Limits</a> · <a href="README.ko.md">🇰🇷 한국어</a></p>

<p align="center"><img src="assets/results.png" alt="Four fictional example brands rendered from four config files" width="100%"></p>

> [!TIP]
> **Just want to try it?** `python render.py examples/paper-owl.json` writes a complete kit to `out/paper-owl/`. Copy the file, change the name, colors and mark, render again.

## 🌱 New here?

A YouTube channel needs a banner (the wide picture at the top), a round profile picture and often a short intro clip. The tricky part is that YouTube crops the banner differently on a TV, a computer and a phone, so a name placed "by eye" often gets cut off on someone's screen. This tool takes a short settings file (name, colours, tagline) and draws all of these pictures for you, with the text placed by measurement so it stays visible everywhere. It is for small creators who do not want to design from scratch. The headline "2.8 seconds" is how long it takes to make the whole set. "200 / 200" means that in a test with 200 random settings files, the name never went outside the area that phones show.

<p align="center"><img src="assets/switch.gif" alt="Editing the config text changes the banner, avatar and file list" width="88%"></p>

## Before → After

<p align="center"><img src="assets/before-after.png" alt="Before and after" width="100%"></p>

Left: the same 10-letter brand with the mark size fixed at 150 px cap height, as set by eye, so the last letter spills out of the mobile-visible box (91.1% inside). Right: the template auto-fit, 100% inside. Both show the device-crop guide. Made with `python analysis/before_after.py`.

## 🤔 Why

YouTube crops one 2560x1440 banner differently on TV, desktop, tablet and phone. Only a centered 1546x423 box is visible everywhere, and text placed by eye often spills out of it. The avatar is shown as a 98, 48 or 32 px circle, where thin letters vanish. This tool builds the layout from numbers instead of eyeballing: it fits the whole composition into the mobile box, then measures the result from pixels.

| You write | You get |
|---|---|
| `name`, `mark` (2-10 letters), `tagline` | wordmark centered in the mobile safe area, tagline under it |
| `colors` (`bg`, `ink`, `accent`, `muted`) | checked for contrast (ink 4.5:1, others 3:1) before anything renders |
| `fonts` (`display`, `tagline`) | one of 4 bundled OFL fonts each, no network needed |
| `glyph` (`style`, `index`) | one letter becomes a signature mark: `echo`, `lens` or `slit` |

| Output | Size | What it is |
|---|---|---|
| `banner.png` | 2560x1440 | the banner, under YouTube's 6 MB limit (0.6 to 1.6 MB measured) |
| `banner_guide.png` | 2560x1440 | same banner with the desktop, tablet and mobile crops drawn on it |
| `profile.png` | 800x800 | avatar, kept inside the round crop |
| `profile_sizes.png` | 420x260 | avatar at 98, 48 and 32 px on a light and a dark page |
| `preview.png` | 1400x480 | desktop band, mobile band and avatars on one sheet |
| `safe_area.json` | | how much of the mark sits inside each crop, measured from pixels |
| `sting.mp4` (optional) | 1920x1080, 3 s | animated intro, `--sting`, needs ffmpeg |

## 🚀 Install

<p align="center"><img src="assets/terminal.gif" alt="git clone, render one kit, a rejected config, the test run, with real output" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/yt-brand-kit
cd yt-brand-kit
pip install -r requirements.txt && playwright install chromium
python render.py examples/northwind-lab.json          # -> out/northwind-lab/
python render.py examples/*.json -o out --sting       # all four, with intro stings
python -m pytest -q                                   # 28 tests, offline
```

Python 3.11+ (TOML is read with the standard library). A config looks like this:

```json
{
  "name": "Northwind Lab",
  "mark": "NORTH",
  "tagline": "Weather data experiments, weekly",
  "colors": { "bg": "#0d1b2a", "ink": "#e8f1f8", "accent": "#4cc9f0", "muted": "#8a9db3" },
  "fonts": { "display": "archivo-black", "tagline": "geist-mono" },
  "glyph": { "style": "echo", "index": 1, "labels": ["1 week", "1 month", "1 year"] }
}
```

Bad configs fail early and list every problem at once (see the terminal above). `python render.py my.toml --check` validates without rendering.

## 📊 Results

Measured on a Ryzen 9 7950X3D desktop, Windows 11, Python 3.12.8, Playwright 1.64.1 with its bundled Chromium, on Dec 14, 2026. Scripts and raw output are in [`analysis/`](analysis/): [`bench.py`](analysis/bench.py) → [`bench.json`](analysis/bench.json), [`safe_area.py`](analysis/safe_area.py) → [`safe_area.json`](analysis/safe_area.json).

- **2.8 s per kit** (median of 20 warm runs, 1.7 to 2.9 s depending on the brand). A cold `python render.py` takes 4.8 s because it starts Chromium. The 3 s intro sting is the slow part: 33 s median, one run per brand.
- **5 images and a report per kit.** Banner, guide, avatar, size sheet and preview, plus `safe_area.json`; the sting makes it 7 files.
- **The mark stays inside the mobile crop.** On 200 random valid configs (seeded), 100% of foreground pixels were inside the 1546x423 box every time. With a fixed 150 px cap height instead of auto-fit, 8 of 200 configs (4%) spilled out, the worst one losing 9.7% of its pixels.

**How to read these numbers**

- **Seconds per kit.** How long making all the images takes. 2.8 s is quick; the 3-second intro clip is the slow part (about 33 s), because making video takes longer than making pictures.
- **Inside the mobile crop (200 / 200, 100 %).** The share of the name that stays inside the always-visible area. 100 % is what you want; 91 % means the last letter is partly cut off on some screens.
- **Fixed size gave 192 / 200 (96 %).** This is the "by eye" comparison: if you pick a size yourself, about 1 design in 25 spills out. The tool's auto-fit avoids that.
- **Contrast ratio (4.5:1 and 3:1).** How different the text colour is from its background. Higher means easier to read; these are common minimums for readable text.
- **"100 %" is about layout, not taste.** It says nothing about whether the banner looks good.

<table><tr>
<td width="50%"><img src="assets/fig1.png" alt="Fig. 1 render time"><br><sub><b>Fig. 1</b> Seconds per kit. Median 2.8 s warm; the sting dominates when you ask for it.</sub></td>
<td width="50%"><img src="assets/fig2.png" alt="Fig. 2 safe area"><br><sub><b>Fig. 2</b> Auto-fit keeps 200 of 200 configs inside the mobile crop; a fixed size keeps 192.</sub></td>
</tr><tr>
<td><img src="assets/fig3.png" alt="Fig. 3 avatar sizes"><br><sub><b>Fig. 3</b> The avatars at 98, 48 and 32 px on light and dark pages.</sub></td>
<td><img src="assets/fig4.png" alt="Fig. 4 guide"><br><sub><b>Fig. 4</b> <code>banner_guide.png</code> crop: desktop, tablet and mobile boxes.</sub></td>
</tr></table>

## ⚙️ How it works

- **One page draws everything.** `template.html` builds an SVG from `window.CONFIG`. `render.py` validates the config, injects it, and screenshots three views (banner, profile, sting) with headless Chromium. Every frame is a pure function of time, so stills are the last frame of the animation.
- **Fit, then check.** The mark, echoes and tagline sit in one group. Its bounding box is scaled to fit the mobile box with a margin (`FIT` in the template), so a longer name gets smaller instead of getting cropped. The check then renders the foreground alone, white on black, and counts pixels per crop.
- **Three glyph styles.** `echo`: outlined copies shrink toward a vanishing point above the mark, with optional labels. `lens`: a magnifier ring replaces one letter (`"handle": false` makes it an eye or a zero). `slit`: a glowing bar of light replaces one letter.
- **Avatar in the circle.** The mark is also kept within a radius of 360 px of the 800 px canvas, and a test confirms no foreground pixel leaves the circle.

Customize by editing the config. To add a font, drop an OFL file in `fonts/`, add an `@font-face` and a `FONTS` entry in the template, and add its key to `FONT_KEYS` in `render.py`. Fonts and licenses are listed in [CREDITS.md](CREDITS.md).

## ⚠️ Limits

- **Only what is here.** Banner, avatar, previews and an intro sting. There is no watermark, thumbnail or end-screen template yet.
- **One composition.** The wordmark is centered; there is no left/right layout, no image or logo upload, and the glyph is one letter of the mark.
- **Avatar legibility is yours to judge.** The avatar is the whole mark scaled into a circle. At 32 px a 5-letter mark is small, and a very dark avatar on a dark page nearly disappears (see Quiet Orbit in Fig. 3). Contrast is checked against the avatar's own background, not YouTube's page.
- **Safe-area numbers are about layout, not taste.** "100%" means pixels stay inside the box, not that the banner is good.
- **Timings are one machine**, a 16-core desktop. Chromium start-up dominates a single cold run; the sting needs ffmpeg and was timed once per brand.
- **Needs Chromium** (Playwright). The four bundled fonts cover Latin text only; other scripts need your own OFL font.
- Example brands are fictional.

## 📖 Words used here

- **Brand kit.** A matching set of pictures for one channel: banner, profile picture and so on.
- **Banner.** The wide picture at the top of a YouTube channel page.
- **Avatar / profile picture.** The small round picture that represents the channel.
- **Safe area.** The part of the banner that is visible on every kind of screen. Anything outside it may be cut off.
- **Crop.** The part of a picture that a device actually shows.
- **Mobile / tablet / desktop / TV crop.** The visible part of the banner on each type of screen. The phone shows the smallest part.
- **Config (JSON / TOML).** A small text settings file, where you write the name, colours and fonts.
- **Mark / wordmark / glyph.** The short logo text, the logo made from letters, and one special letter drawn in a stylised way.
- **Echo / lens / slit.** Three glyph styles: repeated shrinking outlines, a magnifier ring, or a glowing bar of light.
- **Tagline.** A short slogan under the name.
- **Contrast.** The difference in brightness between text and its background.
- **px (pixel) / 2560x1440.** A pixel is one dot of a picture. 2560x1440 means 2560 dots wide and 1440 tall.
- **Cap height.** The height of capital letters.
- **Sting.** A very short intro animation.
- **mp4 / ffmpeg.** A common video file type, and the free program that makes and converts such files.
- **HTML / SVG.** The web page language and a way of drawing shapes with code. The pictures are drawn on a web page and photographed.
- **Chromium / Playwright / headless.** Chromium is the open browser behind Chrome, Playwright is a tool that controls it by code, and headless means it runs without showing a window.
- **Screenshot.** A picture of what a page looks like.
- **Font / OFL.** A typeface, and the SIL Open Font License, which lets you use a font for free.
- **Median / warm / cold run.** The middle of several timings, a run after the program has already started once, and the very first slower run.
- **Bounding box.** The smallest rectangle that holds a shape.
- **CLI / `pip install`.** A program you run by typing commands, and the standard way to install Python packages.
- **MIT license.** You may use and change the code for free.
- **Tests (pytest).** Small programs that check the code still works.

## ⭐ If this helped

Star the repo, and open an issue with a banner you made. 📮

## 📄 License

MIT. Fonts are SIL OFL 1.1, see [CREDITS.md](CREDITS.md).
