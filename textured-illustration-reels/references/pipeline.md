# 실행과 설정

## 준비

Python 3.10+, 전용 가상환경 안에서 `pip install -r <스킬>/scripts/requirements.txt`, gstack `/browse` 실행파일. `runtime.json`의 `python`이 있으면 우선 사용한다. FFmpeg가 PATH에 없으면 `--ffmpeg`로 주거나 `imageio-ffmpeg`가 제공하는 바이너리를 쓴다. 이 프로젝트의 특정 사용자 경로를 새 프로젝트에 하드코딩하지 않는다.

```text
python <스킬>/scripts/build.py --project <출력폴더> --scene <scene.png> --config <config.json>
python <스킬>/scripts/render.py --project <출력폴더> --browse <browse 실행파일> --ffmpeg <ffmpeg 실행파일>
```

설치 패키지의 `install.py --root <경로>`로 별도 스킬 루트에 시험 설치할 수 있다. 기본값은 Claude/Codex 두 곳. `--dry-run`은 변경 없이 계획을 보여준다. `--download`는 공식 URL을 다시 받고 새 해시를 표시한다. `--deps`는 Python 의존성 설치까지 한다. 기존 폴더에 다른 내용이 있으면 백업 후 복사하며 원본 ColorFigures 코드는 수정하지 않는다.

## config.json

`assets/example-config.json`은 승인된 차 한 잔 장면에 맞는 예시다. 장면이 바뀌면 좌표를 다시 맞춘다.

- `title`, `quote`: 접근성·저장 설명용. 실제 표시 문구는 원화에 포함한다.
- `width`, `height`, `fps`, `duration`: 기본 1080,1920,30,20. 이 렌더러는 9:16, 짝수 크기, 15초 이상을 확인한다.
- `lamp.on`, `lamp.off`, `lamp.fade`: 초 단위. 켜기/끄기 전환이 끝에서 완료되어야 한다.
- `lamp.beam`: 빛 원뿔의 좌상·우상·우하·좌하 4좌표. `lamp.pool`: [중심x,중심y,반경x,반경y].
- `steam.origin`: 잔 테두리 중앙 [x,y]. `steam.height`, `steam.width`, `steam.period`: 곡선 높이·폭·주기. 루프 길이/주기는 정수여야 한다.
- `hearts.anchors`: [x,y,크기] 배열. `hearts.events`: [시작초,지속초] 배열. 끝나기 전에 완전히 사라져야 한다.
- `poster_time`: PNG로 뽑을 시간. 조명과 하트가 함께 보이는 구간을 고른다.

## 원화와 HTML

`build.py`는 원화 파일을 `scene.png`로 복사하고 data URI로 삽입한다. 공식 ColorFigures 빌더로 `core.js`를 인라인한다. `<script>` 탈출 문자는 JSON 인코딩 시 처리한다. 결과는 `file://`에서도 외부 HTTP 요청 없이 동작한다. HTML에는 한국어 조명·찻김·하트·루프 버튼, PNG 저장, 초기화가 있다. 인물과 글자는 정지하고 효과만 움직인다.

## 렌더

`render.py`는 localhost 임시 서버를 127.0.0.1에만 열고 임의 포트를 쓴다. 프레임 POST에는 임의 토큰이 필요하다. gstack `/browse`로 HTML을 열어 동일 캔버스를 시간별 렌더한다. JPEG 프레임은 `.render/frames`에, PNG는 무손실로 저장한다. `--reuse-frames`는 완성된 프레임과 설정·원화·HTML 해시가 일치할 때만 재사용한다. 다른 브라우저 도구로 프레임을 만들 경우에도 `renderAt(t)`로 결정론적 시각을 사용하고 같은 검증을 수행한다.

브라우저 자동화는 준비 완료·오류·진행 상태를 확인하며 타임아웃 시 실패한다. 실패한 렌더를 완료로 보고하지 않는다. 렌더 중인 캔버스에서 UI가 포함되지 않으므로 화면 녹화나 브라우저 크기와 출력 픽셀을 혼동하지 않는다.

## 오디오

`audio.py`는 설정의 이벤트를 읽어 오리지널 합성 배경음과 스위치·차임을 만든다. 외부 라이브러리 곡을 쓴 것처럼 표시하지 않는다. 외부 음원은 `--music 파일 --music-credit "곡명 / 저작자 / 출처 / 조건"`으로 전달하며 원본은 변경하지 않는다. 렌더러는 입력 음악을 PCM으로 디코딩하고 짧은 순환 크로스페이드로 이어 붙인다. 사용 가능 여부는 에이전트가 출처를 확인한다. 라이선스 검증을 코드가 했다고 주장하지 않는다.

## 검증

`validation.json`에 해상도·길이·fps·시각 루프 해시·조명/찻김/하트 픽셀 변화·전체 디코딩 결과를 남긴다. 브라우저 자동 체크 외에 실제 버튼 클릭을 확인한다. `audio-report.json`에 소스, 이벤트, 피크와 경계 차이를 남긴다. 0과 duration의 픽셀이 같아도 인코딩된 음질과 시각 품질을 자동으로 보증하지는 않으므로 PNG와 대표 영상 프레임을 눈으로 확인한다.
