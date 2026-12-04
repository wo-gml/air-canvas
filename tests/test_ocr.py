"""OCR이 구현되기 전에도 인식 제스처 때 앱이 멈추지 않는지 확인."""

import logging

from air_canvas.config import RecognitionConfig
from air_canvas.core.types import ShapeKind
from air_canvas.recognition import CompositeRecognizer, ShapeRecognizer
from air_canvas.recognition.ocr import HFTextRecognizer
from tests import strokes as fs


def test_unimplemented_ocr_returns_nothing_and_warns_once(caplog):
    ocr = HFTextRecognizer(RecognitionConfig())
    with caplog.at_level(logging.WARNING):
        assert ocr.recognize([fs.scribble()]) == []
        assert ocr.recognize([fs.scribble()]) == []
    assert len(caplog.records) == 1


def test_shapes_are_still_recognized_with_ocr_enabled():
    config = RecognitionConfig()
    recognizer = CompositeRecognizer(ShapeRecognizer(config), HFTextRecognizer(config))
    results = recognizer.recognize([fs.circle(seed=1), fs.scribble(seed=1)])
    assert [r.shape for r in results] == [ShapeKind.CIRCLE]
