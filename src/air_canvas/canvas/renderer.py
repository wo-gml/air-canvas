"""OpenCV를 이용한 Air Canvas 획 렌더링."""

from __future__ import annotations

from collections.abc import Sequence

import cv2
import numpy as np

from air_canvas.core.types import Color, Point, RecognitionResult, ShapeKind, Stroke

_DEFAULT_COLOR: Color = (0, 0, 255)
_DEFAULT_THICKNESS = 4


class OpenCVRenderer:
    """저장된 Stroke와 인식 결과를 카메라 프레임 위에 표시한다.

    도형으로 인식된 획은 손그림 대신 보정된 도형(RecognitionResult.outline)을 그린다.
    보정된 도형은 원래 획의 색과 굵기를 그대로 쓴다.
    """

    def render(
        self,
        frame: np.ndarray,
        strokes: Sequence[Stroke],
        results: Sequence[RecognitionResult],
    ) -> np.ndarray:
        """프레임 위에 손그림 획과 인식 결과를 그린 이미지를 반환한다."""

        output = frame.copy()

        # 보정된 도형으로 바뀐 획은 손그림을 그리지 않는다
        replaced = {i for result in results if not result.is_text for i in result.stroke_indices}

        for index, stroke in enumerate(strokes):
            if index in replaced or not stroke.points:
                continue
            self._draw_stroke(output, stroke)

        for result in results:
            if result.is_text:
                self._draw_text(output, result)
            else:
                self._draw_shape(output, result, strokes)

        return output

    def _draw_stroke(self, output: np.ndarray, stroke: Stroke) -> None:
        points = _to_pixels(stroke.points)
        color = _bgr(stroke.color)
        thickness = max(1, int(stroke.thickness))

        if len(points) == 1:
            cv2.circle(output, tuple(points[0]), max(1, thickness // 2), color, -1, cv2.LINE_AA)
        else:
            cv2.polylines(
                output,
                [points],
                isClosed=False,
                color=color,
                thickness=thickness,
                lineType=cv2.LINE_AA,
            )

    def _draw_shape(
        self, output: np.ndarray, result: RecognitionResult, strokes: Sequence[Stroke]
    ) -> None:
        """보정된 도형을 그린다. 보정 정보(outline)가 없으면 bbox를 사각형으로 그린다."""
        source = _first_stroke(result, strokes)
        color = _bgr(source.color) if source else _DEFAULT_COLOR
        thickness = max(1, int(source.thickness)) if source else _DEFAULT_THICKNESS

        if result.outline:
            points = _to_pixels(result.outline)
            closed = result.shape is not ShapeKind.LINE
        else:
            box = result.bbox
            corners = [
                Point(box.x, box.y),
                Point(box.x + box.width, box.y),
                Point(box.x + box.width, box.y + box.height),
                Point(box.x, box.y + box.height),
            ]
            points = _to_pixels(corners)
            closed = True

        cv2.polylines(
            output,
            [points],
            isClosed=closed,
            color=color,
            thickness=thickness,
            lineType=cv2.LINE_AA,
        )

    def _draw_text(self, output: np.ndarray, result: RecognitionResult) -> None:
        """인식한 글자를 bbox 위쪽에 적는다. 손그림 획은 그대로 둔다."""
        x, y = int(result.bbox.x), max(20, int(result.bbox.y) - 10)
        cv2.putText(output, result.text or "", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 4)
        cv2.putText(
            output, result.text or "", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2
        )


def _first_stroke(result: RecognitionResult, strokes: Sequence[Stroke]) -> Stroke | None:
    """결과를 만든 첫 번째 획. 인덱스가 범위를 벗어나면 None."""
    for i in result.stroke_indices:
        if 0 <= i < len(strokes):
            return strokes[i]
    return None


def _to_pixels(points: Sequence[Point]) -> np.ndarray:
    return np.array([(int(round(p.x)), int(round(p.y))) for p in points], dtype=np.int32)


def _bgr(color: Color) -> tuple[int, int, int]:
    return tuple(int(c) for c in color)  # type: ignore[return-value]
