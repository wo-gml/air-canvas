# Air Canvas ✋🖊️

손동작으로 그리는 스마트 화이트보드

웹캠 앞에서 검지로 허공에 그림을 그리면 화면에 선이 그려지고,
손으로 대충 그린 원과 삼각형을 **깨끗한 도형으로 자동 보정**해 보여주는 화이트보드입니다.

### 🎬 Demo Video

https://github.com/user-attachments/assets/ce870ba9-eeb9-4edd-bf34-b71e0c9b7d87

---

### ✨ Features

- **에어 드로잉**: 검지 끝을 펜처럼 써서 허공에 그리기 (MediaPipe Hand Landmarker)
- **펜 들고 이동**: 검지 + 중지를 펴면 선을 끊고 다른 곳으로 이동
- **색 변경**: 키보드로 펜 색 바꾸기 (빨강 → 초록 → 파랑 → 검정 순서로 반복)
- **도형 자동 보정**: 손으로 그린 원·삼각형을 인식해 깨끗한 도형으로 바꿔 표시 (OpenCV)
- **되돌리기 / 전체 지우기**: 키보드로 마지막 획 취소, 화면 비우기

### ✋ 조작 방법

**손동작**

| 손 모양 | 동작 |
|---|---|
| ☝️ 검지만 펴기 | 그리기 |
| ✌️ 검지 + 중지 | 펜 들고 이동 |

**키보드** (영문·한글 입력 상태 모두 동작)

| 키 | 동작 |
|---|---|
| `r` | 도형 인식 및 보정 |
| `p` | 색 변경 |
| `z` | 마지막 획 되돌리기 |
| `c` | 전체 지우기 |
| `q` / `ESC` | 종료 |

---

### 🛠 Tech Stack

아래 버전으로 설치와 테스트를 확인했습니다.

- **Language**: Python `v3.11.18`
- **Hand Tracking**: MediaPipe `v1.2.3` (Hand Landmarker)
- **Vision**: OpenCV (opencv-contrib-python) `v5.1.0.95`
- **Array**: NumPy `v2.4.6`
- **Test / Lint**: pytest `v9.2.0`, Ruff `v0.17.6`, pre-commit `v4.7.0`
- **CI**: GitHub Actions

### 🧱 Architecture

```mermaid
flowchart LR
    Cam[웹캠] --> Track[tracking<br/>손 랜드마크]
    Track --> Gest[gestures<br/>손 모양 → 커맨드]
    Gest --> Canvas[canvas<br/>획 저장]
    Canvas --> Rec[recognition<br/>도형 인식 · 보정]
    Rec --> Render[canvas.renderer<br/>화면 출력]
```

자세한 설계와 모듈 간 계약은 [docs/architecture.md](docs/architecture.md)를 참고하세요.

### 📁 Project Structure

```
src/air_canvas/
├── core/          공통 타입과 인터페이스 (모듈 간 계약)
├── tracking/      웹캠, MediaPipe 손 추적, 좌표 떨림 보정
├── canvas/        획 저장소와 OpenCV 렌더링
├── gestures/      손 모양 판정과 제스처 → 커맨드 상태 머신
├── recognition/   도형 인식과 자동 보정 (OpenCV)
├── app.py         파이프라인 조립과 메인 루프
└── config.py      튜닝 값 모음
tests/             가짜 객체 기반 단위·통합 테스트
docs/              설계 문서, 로드맵
```

---

### 🚀 Getting Started

> **Python 3.11** 사용을 권장합니다. CI에서 테스트하는 버전입니다.
> macOS: `brew install python@3.11`

**1. 설치**

```bash
git clone https://github.com/wo-gml/air-canvas.git
cd air-canvas
python3.11 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"            # numpy, opencv-contrib-python, mediapipe + 개발 도구
```

**2. 손 추적 모델 다운로드**

[MediaPipe Hand Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker) 모델(`hand_landmarker.task`)을 받아
`models/hand_landmarker.task` 에 저장합니다.

**3. 실행**

가상환경을 켠 상태에서 실행합니다. 웹캠 창이 뜨면 검지로 그리고, 키보드로 인식·색 변경·지우기를 합니다.

```bash
python -m air_canvas               # 실행 (기본 웹캠)
python -m air_canvas --camera 1    # 다른 웹캠 사용
python -m air_canvas -v            # 디버그 로그 출력
```

가상환경을 켜지 않았다면 가상환경의 Python으로 바로 실행할 수 있습니다.

```bash
.venv/bin/python -m air_canvas                # macOS / Linux
.\.venv\Scripts\python.exe -m air_canvas      # Windows (PowerShell)
```

**4. 테스트**

```bash
pytest
```

### 🌳 Branch Strategy

`main` 하나에 이슈별 작업 브랜치를 PR로 병합합니다. (GitHub Flow)

- 이슈를 만들면 `feat/#3-손-랜드마크-추적-구현` 같은 브랜치가 **자동으로 생성**됩니다.
- 커밋은 `[FEAT] #3 작업 내용` 형식으로 작성합니다.
- PR은 승인 1명 + CI 통과 후 **merge commit** 으로 병합합니다.

자세한 절차는 [CONTRIBUTING.md](CONTRIBUTING.md)를 참고하세요.

---

### 📚 참고 자료

참고한 문서, 논문, 블로그, 영상, 코드는 모두 여기에 추가합니다.

**손 추적**
- [MediaPipe Hand Landmarker 가이드](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker): 21개 손 랜드마크 정의와 모델 파일
- [MediaPipe Hand Landmarker Python 가이드](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker/python): Tasks API 사용법
- [지수 평활(Exponential smoothing)](https://en.wikipedia.org/wiki/Exponential_smoothing): 손가락 좌표 떨림 보정에 쓴 지수이동평균(EMA) (`tracking/smoothing.py`)

**인식**
- [OpenCV Contour Features](https://docs.opencv.org/4.x/dd/d49/tutorial_py_contour_features.html): 도형 인식에 쓴 `convexHull`, `minAreaRect`, `fitLine`, 윤곽 넓이·둘레
- [OpenCV Structural Analysis and Shape Descriptors](https://docs.opencv.org/4.x/d3/dc0/group__imgproc__shape.html): `minEnclosingTriangle`, `pointPolygonTest`
- [타원 둘레 라마누잔 근사식](https://en.wikipedia.org/wiki/Ellipse#Circumference): 타원의 원형도 계산 (`recognition/shape.py`)

**개발 도구**
- [Ruff](https://docs.astral.sh/ruff/)

### 📄 License

[MIT](LICENSE)

사용하는 외부 모델의 라이선스는 각 모델 카드를 따릅니다.
- MediaPipe Hand Landmarker: Apache-2.0
