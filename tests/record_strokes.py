"""웹캠으로 실제 손그림을 그려 도형 인식을 확인하고, 정답을 붙여 테스트 데이터로 저장한다.

제스처 판정 없이 키보드로 펜을 올리고 내린다. 손 추적과 떨림 보정은 앱과 같은 코드를 쓴다.

실행: PYTHONPATH=. .venv/bin/python -m tests.record_strokes
      (models/hand_landmarker.task 필요, 처음 실행하면 터미널의 카메라 권한을 허용해야 함)

키
  space  펜 내리기 / 올리기 (검지 끝으로 그림)
  r      지금 그린 획을 인식해서 보정된 도형을 파란 선으로 표시
  1~4    정답을 붙여 저장하고 화면 비우기 (1 사각형, 2 삼각형, 3 원, 4 직선)
  0      "도형이 아님" 정답으로 저장 (낙서, 글자 등)
  u      마지막 획 지우기      c  모두 지우기      q, esc  종료

저장 위치: tests/fixtures/real_strokes/<정답>-<시각>.json
  -> tests/test_real_strokes.py가 자동으로 읽어서 검사한다.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import cv2
import numpy as np

from air_canvas.app import normalize_key
from air_canvas.config import AppConfig
from air_canvas.core.types import INDEX_TIP, Point, RecognitionResult, ShapeKind, Stroke
from air_canvas.recognition import ShapeRecognizer

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "real_strokes"
LABEL_KEYS = {
    ord("1"): ShapeKind.RECTANGLE,
    ord("2"): ShapeKind.TRIANGLE,
    ord("3"): ShapeKind.CIRCLE,
    ord("4"): ShapeKind.LINE,
    ord("0"): ShapeKind.UNKNOWN,
}


def save_case(
    strokes: list[Stroke],
    expected: ShapeKind,
    frame_size: tuple[int, int],
    directory: Path = FIXTURE_DIR,
) -> Path:
    """획들을 정답과 함께 JSON으로 저장한다."""
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{expected.name.lower()}-{time.strftime('%Y%m%d-%H%M%S')}.json"
    data = {
        "expected": expected.name,
        "frame_size": list(frame_size),
        "strokes": [[[round(p.x, 1), round(p.y, 1)] for p in s.points] for s in strokes],
    }
    path.write_text(json.dumps(data))
    return path


def load_case(path: Path) -> tuple[ShapeKind, list[Stroke]]:
    data = json.loads(path.read_text())
    strokes = [Stroke(points=[Point(x, y) for x, y in s]) for s in data["strokes"]]
    return ShapeKind[data["expected"]], strokes


def _draw(frame, strokes, current, results: list[RecognitionResult], pen_down, message):
    for stroke in [*strokes, current]:
        if len(stroke.points) >= 2:
            pts = np.array(stroke.points, dtype=np.int32)
            cv2.polylines(frame, [pts], False, (60, 60, 230), 4, cv2.LINE_AA)
    for r in results:
        pts = np.array(r.outline, dtype=np.int32)
        cv2.polylines(frame, [pts], r.shape is not ShapeKind.LINE, (230, 140, 0), 3, cv2.LINE_AA)
        x, y = int(r.bbox.x), int(r.bbox.y) - 8
        label = f"{r.shape.name} {r.confidence:.2f} {list(r.stroke_indices)}"
        cv2.putText(frame, label, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (230, 140, 0), 2)
    status = "PEN DOWN" if pen_down else "pen up (space)"
    cv2.putText(frame, status, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 200, 0), 2)
    cv2.putText(frame, message, (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 200, 0), 2)
    help_text = "r: recognize  1-4: save rect/tri/circle/line  0: save not-a-shape  u c q"
    cv2.putText(
        frame, help_text, (20, frame.shape[0] - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 200, 0), 2
    )


def main() -> None:
    # 카메라/MediaPipe는 여기서만 불러온다 (테스트가 load_case만 쓸 때 가볍게)
    from air_canvas.tracking.camera import Camera
    from air_canvas.tracking.hand_tracker import MediaPipeHandTracker
    from air_canvas.tracking.smoothing import PointSmoother

    config = AppConfig()
    recognizer = ShapeRecognizer(config.recognition)
    smoother = PointSmoother(config.tracking.smoothing_alpha)
    strokes: list[Stroke] = []
    current = Stroke()
    results: list[RecognitionResult] = []
    pen_down = False
    message = ""

    def end_stroke():
        nonlocal current
        if len(current.points) >= 2:
            strokes.append(current)
        current = Stroke()

    tracker = MediaPipeHandTracker(config.tracking)
    with Camera(config.camera) as camera:
        try:
            while True:
                frame = camera.read()
                if frame is None:
                    continue
                h, w = frame.shape[:2]
                hand = tracker.detect(frame)
                if hand is None:
                    # 손을 놓치면 획이 끊긴다 (앱에서도 같은 일이 생긴다)
                    smoother.reset()
                    end_stroke()
                else:
                    tip = smoother.update(hand.to_pixel(INDEX_TIP, w, h))
                    cv2.circle(frame, (int(tip.x), int(tip.y)), 8, (0, 200, 0), -1)
                    if pen_down:
                        current.points.append(tip)

                _draw(frame, strokes, current, results, pen_down, message)
                cv2.imshow("record strokes", frame)
                key = normalize_key(cv2.waitKeyEx(1))

                if key in (ord("q"), 27):
                    break
                if key == ord(" "):
                    pen_down = not pen_down
                    if not pen_down:
                        end_stroke()
                elif key == ord("r"):
                    end_stroke()
                    results = recognizer.recognize(strokes)
                    found = ", ".join(f"{r.shape.name} {r.confidence:.2f}" for r in results)
                    message = found or "no shape"
                    print(f"{len(strokes)} strokes -> {message}")
                elif key in LABEL_KEYS:
                    end_stroke()
                    if strokes:
                        path = save_case(strokes, LABEL_KEYS[key], (w, h))
                        message = f"saved {path.name}"
                        print(message)
                    strokes, results, pen_down = [], [], False
                elif key == ord("u"):
                    end_stroke()
                    strokes, results = strokes[:-1], []
                elif key == ord("c"):
                    strokes, current, results = [], Stroke(), []
        finally:
            tracker.close()
            cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
