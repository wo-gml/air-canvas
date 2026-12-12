# 아키텍처

## 파이프라인

매 프레임마다 아래 순서로 처리합니다. 도형 인식은 인식 커맨드(`r` 키 등)가 나올 때만 실행합니다.

```mermaid
sequenceDiagram
    participant Cam as Camera
    participant T as HandTracker
    participant G as GestureClassifier
    participant I as CommandInterpreter
    participant C as Canvas
    participant R as ShapeRecognizer
    participant V as Renderer

    Cam->>T: frame
    T->>G: HandLandmarks (21점, 정규화 좌표)
    G->>I: Gesture
    I->>C: Command (PEN_DOWN / MOVE / PEN_UP / ERASE ...)
    I-->>R: RECOGNIZE 일 때 canvas.strokes
    C->>V: strokes
    R-->>V: RecognitionResult (보정된 도형, 손그림 대신 표시)
```

조립과 루프는 `app.py` 의 `Pipeline` 이 담당합니다.
`Pipeline` 은 `core/interfaces.py` 의 Protocol에만 의존하므로,
`tests/test_pipeline.py` 처럼 가짜 객체를 끼워 카메라 없이 통합 테스트할 수 있습니다.

## 모듈 간 계약

| 인터페이스 | 입력 | 출력 | 구현 |
|---|---|---|---|
| `HandTracker` | BGR 프레임 | `HandLandmarks \| None` | `tracking/hand_tracker.py` |
| `PointFilter` | `Point` (픽셀) | `Point` (픽셀) | `tracking/smoothing.py` |
| `GestureClassifier` | `HandLandmarks` | `Gesture` | `gestures/classifier.py` |
| `CommandInterpreter` | `Gesture`, 검지 끝 `Point` | `list[Command]` | `gestures/commands.py` |
| `Canvas` | `Command` | `strokes` 갱신 | `canvas/air_canvas.py` |
| `Renderer` | 프레임, 획, 인식 결과 | 프레임 | `canvas/renderer.py` |
| `Recognizer` | `list[Stroke]` | `list[RecognitionResult]` | `recognition/shape.py` |

### 좌표 규칙
- `HandLandmarks.points` 만 정규화 좌표(0~1)입니다. MediaPipe 출력을 그대로 담습니다.
- 그 외 모든 `Point` (획, 커맨드, bbox)는 **화면 픽셀 좌표**입니다. 변환은 `Pipeline` 이 합니다.
- 색상은 OpenCV 기준 **BGR** 입니다.

## 설계 결정

### 도형 인식은 학습 모델 없이 OpenCV 기하 연산으로
원·삼각형 같은 단순 도형은 볼록 껍질(`cv2.convexHull`), 최소 외접 도형
(`cv2.minAreaRect`, `cv2.minEnclosingTriangle`), 넓이·둘레 비율만으로 충분히 구분되고,
모델 추론보다 훨씬 빠릅니다. "그리자마자 깨끗한 도형으로 변환"을 실시간으로 보여주기 위해
도형은 기하 연산으로 판정하고, 판정한 도형의 꼭짓점·둘레 점(`RecognitionResult.outline`)을
렌더러가 손그림 대신 그립니다.

### 제스처는 '판정'과 '해석'을 분리
`GestureClassifier` 는 한 프레임만 보고 손 모양을 판정하고,
`CommandInterpreter` 는 프레임 흐름을 보고 debounce와 상태 전환을 처리합니다.
판정 로직과 상태 머신을 따로 테스트할 수 있습니다.
