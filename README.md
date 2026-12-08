# 질감 일러스트 릴스 · Textured Illustration Reels

**A Claude Code / Codex skill that turns one line of text into a textured illustration with a small amount of motion, and delivers the whole set: a PNG still, an interactive HTML page with Korean buttons, and a 20-second vertical loop MP4 with music and sound effects.**

ColorFigures supplies the buttons and the interaction; `textured-illustration-reels` guides the work from generating the base artwork through to the video export.

## What you get

| Output | Detail |
|---|---|
| PNG still | Share-ready image at the project resolution |
| Interactive HTML | Korean button UI: lamp on/off, steam, small hearts, loop preview, save as PNG |
| Loop MP4 | Default spec **1080×1920 · 20 s · 30 fps**, no control buttons in the video |

Example project, ready to look at:

- [20-second reel MP4](example/results/reels.mp4)
- [PNG still](example/results/illustration.png)
- [Interactive HTML](example/results/illustration.html) — download and open in a browser
- [8-card news draft](docs/card-news-draft.md)

## Install

Python 3.10 or newer, then:

```bash
git clone https://github.com/rasin21/textured-illustration-reels.git
cd textured-illustration-reels
python install.py --deps
```

A [ZIP of the install](https://github.com/rasin21/textured-illustration-reels/releases/latest) works too: unpack it and run the same command. The installer copies the skill into

1. `~/.claude/skills/colorfigures`
2. `~/.claude/skills/textured-illustration-reels`
3. `~/.codex/skills/colorfigures`
4. `~/.codex/skills/textured-illustration-reels`

and honours `CODEX_HOME` when it is set. `--deps` installs the Python dependencies into a `.venv` inside this repository instead of touching your global Python. Existing skills are backed up if they differ and skipped if they are identical.

```bash
python install.py --dry-run        # show what would be installed
python install.py --root ./local-skills   # install somewhere else
```

Codex picks the skill up from the next turn (start a new conversation if the list does not refresh); in Claude Code call `/textured-illustration-reels` in a new session. If you move the repository after creating the virtual environment, run `python install.py --deps` again.

## Use

```text
$textured-illustration-reels
"Today / that's enough / well done." Draw a small person holding a cup
with sage-green light. Make the background a textured wallpaper and the
table torn paper. Let the lamp, the steam and the hearts move slowly and
a little. Save as a PNG, a Korean-button HTML page, and a 20-second reel
MP4 with music and sound effects.
```

The agent generates the base artwork with its image tool and then runs the bundled production code; the installer alone does not call any image API. Producing the artwork needs image generation in the environment, and the default video renderer is **gstack `/browse`** — on a machine where only another browser is allowed, adapt the canvas call described in the skill.

### Rebuilding the example

```powershell
.venv/Scripts/python.exe textured-illustration-reels/scripts/build.py --project output --scene example/scene.png --config example/config.json
.venv/Scripts/python.exe textured-illustration-reels/scripts/render.py --project output --browse "BROWSE_PATH"
```

```bash
.venv/bin/python textured-illustration-reels/scripts/build.py --project output --scene example/scene.png --config example/config.json
.venv/bin/python textured-illustration-reels/scripts/render.py --project output --browse "BROWSE_PATH"
```

Replace `BROWSE_PATH` with the real path to the gstack browse executable. FFmpeg comes from `imageio-ffmpeg` or can be set with `--ffmpeg`. With new artwork, adjust the lamp, cup and heart coordinates in the config to the new scene.

Deeper reference: [설치와-사용법.md](설치와-사용법.md), [pipeline](textured-illustration-reels/references/pipeline.md), [visual style guide](textured-illustration-reels/references/visual-style.md).

## Audio and verification

The default background music is an original piano-style loop synthesized in code — no free-sample download — and the switch and heart sound effects are generated at the same timestamps as the video events. With your own music, check its terms and pass it through `--music` and `--music-credit`.

The bundled example was checked for full 600-frame decoding, pixel-identical first and last canvas frames, pixel change for all three effects, and PNG resolution; the reports are in [validation.json](example/results/validation.json) and [audio-report.json](example/results/audio-report.json). That verifies the example only — new artwork has to be checked again.

```bash
.venv/bin/python test_package.py
```

## License

MIT for this project's own code and documentation — see [LICENSE](LICENSE). Copyright (c) 2026 Jeongmin Na (rasin21).

Third-party material keeps its own terms: the original ColorFigures (by April Zhu, MIT) is reproduced in [LICENSE.ColorFigures](LICENSE.ColorFigures) and inside the distributed archive, with provenance, SHA-256 and scope in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The upstream MIT license covers the upstream ColorFigures material and does not extend to this project's own authoring or to artwork generated with it.

---

한 줄의 한국어 문구를 질감 있는 그림과 작은 움직임으로 표현하는 Claude Code / Codex 스킬입니다. **PNG·한국어 버튼 HTML·음악과 효과음이 포함된 세로 루프 MP4**를 함께 제작합니다.

ColorFigures는 버튼과 상호작용을 제공하고, `textured-illustration-reels`는 원화 생성부터 영상 출력까지의 작업을 안내합니다.

<img src="example/results/illustration.png" width="360" alt="전체 벽지 질감, 오늘 하루 이만하면 잘했어요 문구, 차를 감싸 쥔 사람과 작은 조명">

## 예시 결과물

- [20초 릴스 MP4](example/results/reels.mp4)
- [공유용 PNG](example/results/illustration.png)
- [한국어 버튼 HTML](example/results/illustration.html), 파일을 내려받아 브라우저에서 여세요.
- [8장 카드뉴스 초안](docs/card-news-draft.md)

기본 규격은 **1080×1920 · 20초 · 30fps**입니다. 영상에는 조작 버튼이 포함되지 않습니다. HTML에서는 조명 켜기/끄기, 찻김, 작은 하트, 루프 미리보기, PNG 저장을 사용할 수 있습니다.

## 설치

Python 3.10 이상을 준비한 뒤 저장소를 내려받아 실행하세요.

```bash
git clone https://github.com/rasin21/textured-illustration-reels.git
cd textured-illustration-reels
python install.py --deps
```

[설치 ZIP 다운로드](https://github.com/rasin21/textured-illustration-reels/releases/latest)도 가능합니다. 압축을 푼 폴더에서 같은 설치 명령을 실행하세요.

설치 대상:

1. `~/.claude/skills/colorfigures`
2. `~/.claude/skills/textured-illustration-reels`
3. `~/.codex/skills/colorfigures`
4. `~/.codex/skills/textured-illustration-reels`

`CODEX_HOME`이 있으면 Codex 설치 경로는 해당 설정을 따릅니다. `--deps`는 이 저장소의 `.venv`에 Python 의존성을 분리 설치합니다. 공용 Python 패키지는 변경하지 않습니다. 기존 스킬이 다르면 백업하고, 같으면 중복 설치하지 않습니다.

```bash
python install.py --dry-run
python install.py --root ./local-skills
```

Codex는 설치 후 다음 턴부터 사용할 수 있으며, 목록이 갱신되지 않으면 새 대화에서 실행하세요. Claude Code는 새 세션에서 `/textured-illustration-reels`로 호출하세요. 가상환경 생성 후 저장소를 이동했다면 `python install.py --deps`를 다시 실행하세요.

## 요청 예시

```text
$textured-illustration-reels
오늘 하루 / 이만하면 / 잘했어요. 문구로
차를 감싸 쥔 작은 사람과 세이지색 조명을 그려줘.
전체 배경은 질감 있는 벽지, 테이블은 찢은 종이로 표현해줘.
조명·찻김·하트는 느리고 작게 움직이게 해줘.
PNG, 한국어 버튼 HTML, 음악과 효과음이 있는 20초 릴스 MP4로 저장해줘.
```

AI 에이전트가 이미지 생성 도구로 원화를 만들고 제공된 제작 코드를 실행합니다. 설치 명령 자체가 이미지를 AI 생성하는 것은 아닙니다. 원화 제작에는 실행 환경의 이미지 생성 기능이 필요하며, 기본 영상 렌더러는 **gstack `/browse`**를 사용합니다. 다른 브라우저만 허용된 환경에서는 스킬에 적힌 동일 캔버스 호출 방식으로 조정해야 합니다.

## 예시 다시 만들기

Windows PowerShell:

```powershell
.venv/Scripts/python.exe textured-illustration-reels/scripts/build.py --project output --scene example/scene.png --config example/config.json
.venv/Scripts/python.exe textured-illustration-reels/scripts/render.py --project output --browse "BROWSE_PATH"
```

macOS / Linux:

```bash
.venv/bin/python textured-illustration-reels/scripts/build.py --project output --scene example/scene.png --config example/config.json
.venv/bin/python textured-illustration-reels/scripts/render.py --project output --browse "BROWSE_PATH"
```

`BROWSE_PATH`는 실제 gstack browse 실행파일 경로로 바꾸세요. FFmpeg는 `imageio-ffmpeg`가 제공하는 실행파일을 사용하거나 `--ffmpeg`로 지정할 수 있습니다. 새 원화에서는 설정의 조명·찻잔·하트 좌표를 장면에 맞춰 조정하세요.

상세 내용은 [설치와 사용법](설치와-사용법.md), [제작 파이프라인](textured-illustration-reels/references/pipeline.md), [시각 스타일 가이드](textured-illustration-reels/references/visual-style.md)를 참고하세요.

## 소리와 검증

기본 배경음은 코드로 합성한 오리지널 피아노풍 루프이며, 외부 무료음원을 내려받은 것이 아닙니다. 스위치·하트 효과음은 설정의 영상 이벤트와 같은 시간에 생성합니다. 외부 음악을 사용할 때는 이용 조건을 확인하고 `--music`과 `--music-credit`으로 전달하세요.

제공된 예시는 600프레임 전체 디코딩, 시작/끝 캔버스 픽셀 일치, 세 효과의 픽셀 변화, PNG 해상도를 확인했습니다. 보고서는 [validation.json](example/results/validation.json)과 [audio-report.json](example/results/audio-report.json)에 있습니다. 이 결과는 예시의 검증이며, 새로운 원화는 다시 확인해야 합니다.

```powershell
.venv/Scripts/python.exe test_package.py
```

## ColorFigures 출처

원본 ColorFigures: [April Zhu의 ColorFigures](https://april-zhu.com/colorfigures/). 설치 파일의 출처와 SHA-256은 `install.py`에 기록되어 있습니다. 원본 MIT 라이선스는 [LICENSE.ColorFigures](LICENSE.ColorFigures)와 배포 아카이브에 포함됩니다. 제3자 고지 내용은 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)에 있습니다.
