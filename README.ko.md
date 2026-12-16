<p align="center"><img src="assets/hero.ko.png" alt="설정 파일 하나로 유튜브 브랜드 키트 한 벌. 측정값 2.8초." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.11%2B-338ced?style=flat-square" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/tests-28_passing-00a888?style=flat-square" alt="테스트 28개 통과">
  <a href="CREDITS.md"><img src="https://img.shields.io/badge/fonts-OFL_only-d28e05?style=flat-square" alt="OFL 글꼴"></a>
</p>

<h1 align="center">🎬 9줄짜리 설정 파일로<br>유튜브 브랜드 키트 한 벌, 2.8초.</h1>

<h3 align="center">HTML 템플릿 하나와 <code>render.py</code> 하나가 JSON·TOML 파일을 배너(안전 영역 가이드 포함), 프로필 사진, 크기 비교표, 인트로 영상으로 바꿔 줘요.<br>예시 브랜드 4개를 5번씩 재서 시간을 쟀고, 무작위 설정 200개로 배치를 확인했어요.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>⏱️ 2.8초</h2><b>키트 전체 렌더 시간(중앙값)</b><br><sub>이미지 5장 + 안전 영역 보고서, 명령줄에서 처음 켤 때는 4.8초</sub></td>
<td align="center" width="33%"><h2>📐 200 / 200</h2><b>무작위 설정이 모바일 영역 안에 들어가요</b><br><sub>글자 크기를 150px로 고정하면 192 / 200 (96%)</sub></td>
<td align="center" width="33%"><h2>🧪 28개</h2><b>오프라인 테스트</b><br><sub>설정 규칙, 유튜브 규격 크기, 안전 영역, 프로필 원</sub></td>
</tr></table>

<p align="center"><a href="#-설치">🚀 설치</a> · <a href="#-결과">📊 결과</a> · <a href="#%EF%B8%8F-동작-방식">⚙️ 동작 방식</a> · <a href="#%EF%B8%8F-한계">⚠️ 한계</a> · <a href="README.md">🇺🇸 English</a></p>

<p align="center"><img src="assets/results.ko.png" alt="설정 파일 4개로 만든 가상 브랜드 4개" width="100%"></p>

> [!TIP]
> **먼저 써 보고 싶다면** `python render.py examples/paper-owl.json`을 실행해 보세요. `out/paper-owl/`에 키트가 한 벌 만들어져요. 파일을 복사해서 이름·색·마크만 바꾸고 다시 렌더하면 돼요.

<p align="center"><img src="assets/switch.ko.gif" alt="설정 텍스트를 바꾸면 배너, 프로필, 파일 목록이 바뀌어요" width="88%"></p>

## 전후 비교

<p align="center"><img src="assets/before-after.ko.png" alt="적용 전과 후 비교" width="100%"></p>

왼쪽은 같은 10글자 브랜드를 눈대중으로 글자 높이 150px로 고정한 배너로, 마지막 글자가 모바일 가시 영역 밖으로 나가요(91.1% 안쪽). 오른쪽은 템플릿 자동 맞춤으로 100%가 안에 들어가요. 둘 다 기기별 잘림 가이드를 켰어요. `python analysis/before_after.py`로 만들었어요.

## 🤔 왜 만들었나요

유튜브는 2560x1440 배너 한 장을 TV, 데스크톱, 태블릿, 휴대폰에서 다르게 잘라 보여 줘요. 어디서나 보이는 곳은 가운데 1546x423 상자뿐인데, 눈대중으로 놓은 글자는 자주 그 밖으로 나가요. 프로필 사진은 98·48·32px 원으로 보여서 가는 글자는 사라지기도 해요. 이 도구는 눈대중 대신 숫자로 배치해요. 전체 구성을 모바일 상자에 맞춰 넣고, 결과를 픽셀로 다시 재요.

| 직접 쓰는 것 | 얻는 것 |
|---|---|
| `name`, `mark`(2~10글자), `tagline` | 모바일 안전 영역 가운데의 워드마크와 그 아래 태그라인 |
| `colors`(`bg`, `ink`, `accent`, `muted`) | 렌더 전에 대비를 검사해요(글자 4.5:1, 나머지 3:1) |
| `fonts`(`display`, `tagline`) | 내장 OFL 글꼴 4개 중 선택, 인터넷이 필요 없어요 |
| `glyph`(`style`, `index`) | 글자 하나가 상징 마크가 돼요: `echo`, `lens`, `slit` |

| 결과물 | 크기 | 설명 |
|---|---|---|
| `banner.png` | 2560x1440 | 배너, 유튜브 한도 6MB보다 작아요(측정 0.6~1.6MB) |
| `banner_guide.png` | 2560x1440 | 데스크톱·태블릿·모바일 영역을 그려 넣은 배너 |
| `profile.png` | 800x800 | 프로필 사진, 둥근 자르기 안에 들어가요 |
| `profile_sizes.png` | 420x260 | 밝은 배경과 어두운 배경에서 98·48·32px로 본 모습 |
| `preview.png` | 1400x480 | 데스크톱 띠, 모바일 띠, 프로필을 한 장에 |
| `safe_area.json` | | 각 영역 안에 마크가 얼마나 들어가는지(픽셀로 측정) |
| `sting.mp4`(선택) | 1920x1080, 3초 | 움직이는 인트로, `--sting` 옵션, ffmpeg 필요 |

## 🚀 설치

<p align="center"><img src="assets/terminal.gif" alt="git clone, 키트 렌더, 거절되는 설정, 테스트 실행. 실제 출력이에요" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/yt-brand-kit
cd yt-brand-kit
pip install -r requirements.txt && playwright install chromium
python render.py examples/northwind-lab.json          # -> out/northwind-lab/
python render.py examples/*.json -o out --sting       # 4개 전부, 인트로 포함
python -m pytest -q                                   # 테스트 28개, 오프라인
```

Python 3.11 이상이 필요해요(TOML을 표준 라이브러리로 읽어요). 설정은 이렇게 생겼어요.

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

잘못된 설정은 렌더 전에 문제를 한꺼번에 알려 줘요(위 터미널 참고). `python render.py my.toml --check`는 렌더 없이 검사만 해요.

## 📊 결과

Ryzen 9 7950X3D 데스크톱, Windows 11, Python 3.12.8, Playwright 1.64.1(내장 Chromium)에서 2026년 12월 14일에 쟀어요. 스크립트와 원본 출력은 [`analysis/`](analysis/)에 있어요: [`bench.py`](analysis/bench.py) → [`bench.json`](analysis/bench.json), [`safe_area.py`](analysis/safe_area.py) → [`safe_area.json`](analysis/safe_area.json).

- **키트 하나에 2.8초**(따뜻한 실행 20번의 중앙값, 브랜드에 따라 1.7~2.9초). `python render.py`를 처음부터 켜면 Chromium을 띄우느라 4.8초예요. 느린 쪽은 3초짜리 인트로 영상이에요(중앙값 33초, 브랜드당 1회).
- **키트 하나에 이미지 5장과 보고서.** 배너, 가이드, 프로필, 크기표, 미리보기에 `safe_area.json`이 더해지고, 인트로를 켜면 파일이 7개예요.
- **마크가 모바일 영역 안에 머물러요.** 무작위로 만든 유효한 설정 200개(시드 고정)에서 전경 픽셀의 100%가 1546x423 상자 안에 있었어요. 자동 맞춤 대신 글자 높이를 150px로 고정하면 200개 중 8개(4%)가 밖으로 나갔고, 가장 심한 것은 픽셀 9.7%를 잃었어요.

<table><tr>
<td width="50%"><img src="assets/fig1.ko.png" alt="그림 1 렌더 시간"><br><sub><b>그림 1</b> 키트당 시간(초). 따뜻한 실행 중앙값 2.8초, 인트로를 켜면 그쪽이 대부분이에요.</sub></td>
<td width="50%"><img src="assets/fig2.ko.png" alt="그림 2 안전 영역"><br><sub><b>그림 2</b> 자동 맞춤은 200개 모두, 고정 크기는 192개가 모바일 영역 안에 들어가요.</sub></td>
</tr><tr>
<td><img src="assets/fig3.ko.png" alt="그림 3 프로필 크기"><br><sub><b>그림 3</b> 밝고 어두운 배경에서 98·48·32px로 본 프로필.</sub></td>
<td><img src="assets/fig4.ko.png" alt="그림 4 가이드"><br><sub><b>그림 4</b> <code>banner_guide.png</code> 일부: 데스크톱·태블릿·모바일 상자.</sub></td>
</tr></table>

## ⚙️ 동작 방식

- **페이지 하나가 전부 그려요.** `template.html`이 `window.CONFIG`로 SVG를 만들어요. `render.py`는 설정을 검사해 넣고, 헤드리스 Chromium으로 세 화면(배너, 프로필, 인트로)을 찍어요. 모든 프레임은 시간의 함수라서 정지 이미지는 애니메이션의 마지막 프레임이에요.
- **맞추고, 확인해요.** 마크, 잔상, 태그라인이 한 그룹이에요. 이 그룹의 경계 상자를 여백을 두고 모바일 상자에 맞춰 줄여요(템플릿의 `FIT`). 이름이 길면 잘리는 대신 작아져요. 그다음 전경만 흰색 바탕 검정으로 다시 그려 영역별 픽셀을 세요.
- **글리프 스타일 3가지.** `echo`는 마크 위쪽 소실점으로 줄어드는 윤곽선 잔상(라벨 선택), `lens`는 돋보기 고리가 글자 하나를 대신해요(`"handle": false`면 눈이나 0처럼 보여요), `slit`은 빛이 새는 막대가 글자 하나를 대신해요.
- **프로필 원 안에 맞춰요.** 마크는 800px 캔버스 중심에서 반지름 360px 안에 들어가고, 테스트가 원 밖으로 나가는 전경 픽셀이 없는지 확인해요.

바꾸려면 설정만 고치면 돼요. 글꼴을 추가하려면 OFL 파일을 `fonts/`에 넣고, 템플릿에 `@font-face`와 `FONTS` 항목을 더하고, `render.py`의 `FONT_KEYS`에 키를 넣으세요. 글꼴과 라이선스는 [CREDITS.md](CREDITS.md)에 있어요.

## ⚠️ 한계

- **지금 있는 것만 만들어요.** 배너, 프로필, 미리보기, 인트로 영상이에요. 워터마크, 썸네일, 엔드 스크린 템플릿은 아직 없어요.
- **구성은 하나예요.** 워드마크는 가운데 정렬이고, 좌우 배치나 이미지·로고 업로드는 없어요. 글리프는 마크의 글자 하나예요.
- **프로필이 잘 읽히는지는 직접 봐야 해요.** 프로필은 마크 전체를 원에 줄여 넣은 거라, 32px에서는 5글자 마크가 작아요. 아주 어두운 프로필은 어두운 페이지에서 거의 사라져요(그림 3의 Quiet Orbit). 대비 검사는 프로필 자신의 배경 기준이고 유튜브 페이지 기준이 아니에요.
- **안전 영역 수치는 배치 이야기예요.** "100%"는 픽셀이 상자 안에 있다는 뜻이지, 배너가 좋다는 뜻은 아니에요.
- **시간은 한 대의 컴퓨터 기준이에요**(16코어 데스크톱). 처음 켤 때는 Chromium 시작이 대부분이고, 인트로는 ffmpeg가 필요하며 브랜드당 1번만 쟀어요.
- **Chromium(Playwright)이 필요해요.** 내장 글꼴 4개는 라틴 문자만 지원해요. 다른 문자는 OFL 글꼴을 직접 넣어야 해요.
- 예시 브랜드는 모두 가상이에요.

## ⭐ 도움이 됐다면

저장소에 별을 눌러 주시고, 만든 배너를 이슈로 보여 주세요. 📮

## 📄 라이선스

MIT. 글꼴은 SIL OFL 1.1이고 [CREDITS.md](CREDITS.md)에 있어요.
