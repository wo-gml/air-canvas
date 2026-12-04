"""웹캠으로 직접 그려 저장한 손그림(tests/fixtures/real_strokes/)이 정답대로 인식되는지 확인.

데이터 만들기: PYTHONPATH=. .venv/bin/python -m tests.record_strokes
한 파일 = 한 도형 (여러 획이면 모두 묶여 도형 하나로 인식돼야 함). UNKNOWN이면 결과가 없어야 함.
"""

from pathlib import Path

import pytest

from air_canvas.config import RecognitionConfig
from air_canvas.core.types import ShapeKind
from air_canvas.recognition import ShapeRecognizer
from tests.record_strokes import FIXTURE_DIR, load_case

CASES = sorted(FIXTURE_DIR.glob("*.json"))


@pytest.mark.skipif(not CASES, reason="저장된 실제 손그림이 없음")
@pytest.mark.parametrize("path", CASES, ids=[p.stem for p in CASES])
def test_real_stroke_is_recognized_as_labelled(path: Path):
    expected, strokes = load_case(path)
    results = ShapeRecognizer(RecognitionConfig()).recognize(strokes)

    got = [(r.shape, r.stroke_indices, round(r.confidence, 2)) for r in results]
    if expected is ShapeKind.UNKNOWN:
        assert results == [], got
    else:
        assert [(r.shape, r.stroke_indices) for r in results] == [
            (expected, tuple(range(len(strokes))))
        ], got


def test_saved_case_loads_back(tmp_path):
    from tests import strokes as fs
    from tests.record_strokes import save_case

    original = fs.split_stroke(fs.circle(seed=1), 2, seed=1)
    path = save_case(original, ShapeKind.CIRCLE, (1280, 720), directory=tmp_path)
    expected, strokes = load_case(path)

    assert expected is ShapeKind.CIRCLE
    assert [len(s.points) for s in strokes] == [len(s.points) for s in original]
    assert strokes[0].points[0].x == pytest.approx(original[0].points[0].x, abs=0.05)
