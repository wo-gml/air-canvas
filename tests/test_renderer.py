"""OpenCVRenderer: 손그림 획과 인식 결과(보정된 도형)를 화면에 그리는지 확인."""

import numpy as np

from air_canvas.canvas.renderer import OpenCVRenderer
from air_canvas.core.types import BBox, Point, RecognitionResult, ShapeKind, Stroke

RED = (0, 0, 255)
GREEN = (0, 200, 0)


def blank():
    return np.zeros((200, 200, 3), dtype=np.uint8)


def has_color(image, x, y, color, radius=2):
    """(x, y) 주변 작은 영역에 color 픽셀이 있는지."""
    patch = image[y - radius : y + radius + 1, x - radius : x + radius + 1]
    return bool((patch == np.array(color, dtype=np.uint8)).all(axis=2).any())


def wobbly_square_stroke(color=RED):
    # 사각형 (40,40)-(160,160)을 손으로 그린 것처럼 변 가운데가 안쪽으로 살짝 휜 획
    pts = [(40, 40), (100, 46), (160, 40), (154, 100), (160, 160), (100, 154), (40, 160), (46, 100)]
    return Stroke(points=[Point(x, y) for x, y in [*pts, pts[0]]], color=color, thickness=3)


def square_result(indices=(0,)):
    outline = (Point(40, 40), Point(160, 40), Point(160, 160), Point(40, 160))
    return RecognitionResult(
        bbox=BBox(40, 40, 120, 120),
        confidence=0.95,
        shape=ShapeKind.RECTANGLE,
        stroke_indices=indices,
        outline=outline,
    )


def test_strokes_are_drawn_without_results():
    out = OpenCVRenderer().render(blank(), [wobbly_square_stroke()], [])
    assert has_color(out, 100, 46, RED)


def test_recognized_stroke_is_replaced_by_corrected_shape():
    out = OpenCVRenderer().render(blank(), [wobbly_square_stroke()], [square_result()])

    assert has_color(out, 100, 40, RED)  # 보정된 사각형의 윗변
    assert has_color(out, 40, 100, RED)  # 왼쪽 변 (닫힌 도형)
    assert not has_color(out, 100, 46, RED, radius=1)  # 안쪽으로 휜 손그림은 안 그림


def test_corrected_shape_keeps_stroke_color():
    stroke = wobbly_square_stroke(color=GREEN)
    out = OpenCVRenderer().render(blank(), [stroke], [square_result()])
    assert has_color(out, 100, 40, GREEN)


def test_unrecognized_strokes_are_still_drawn():
    other = Stroke(points=[Point(10, 190), Point(190, 190)], color=GREEN, thickness=3)
    out = OpenCVRenderer().render(blank(), [wobbly_square_stroke(), other], [square_result()])
    assert has_color(out, 100, 190, GREEN)


def test_line_is_drawn_open():
    stroke = Stroke(points=[Point(20, 100), Point(180, 104)], color=RED, thickness=3)
    line = RecognitionResult(
        bbox=BBox(20, 100, 160, 0),
        confidence=0.95,
        shape=ShapeKind.LINE,
        stroke_indices=(0,),
        outline=(Point(20, 100), Point(180, 100)),
    )
    out = OpenCVRenderer().render(blank(), [stroke], [line])
    assert has_color(out, 100, 100, RED)
    assert not has_color(out, 100, 104, RED, radius=0)


def test_result_without_outline_draws_bbox():
    result = RecognitionResult(
        bbox=BBox(40, 40, 120, 120), confidence=0.9, shape=ShapeKind.RECTANGLE, stroke_indices=(0,)
    )
    out = OpenCVRenderer().render(blank(), [wobbly_square_stroke()], [result])
    assert has_color(out, 100, 40, RED)


def test_stale_stroke_index_does_not_crash():
    out = OpenCVRenderer().render(blank(), [], [square_result(indices=(5,))])
    assert out.any()


def test_text_result_keeps_strokes_and_writes_text():
    stroke = wobbly_square_stroke()
    text = RecognitionResult(
        bbox=BBox(40, 40, 120, 120), confidence=0.9, text="hi", stroke_indices=(0,)
    )
    out = OpenCVRenderer().render(blank(), [stroke], [text])
    assert has_color(out, 100, 46, RED)
    assert (out[10:40, 40:120] == 255).all(axis=2).any()


def test_input_frame_is_not_modified():
    frame = blank()
    OpenCVRenderer().render(frame, [wobbly_square_stroke()], [square_result()])
    assert not frame.any()
