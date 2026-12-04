"""Hugging Face 손글씨 OCR. `core.interfaces.Recognizer` 구현.

설치: pip install -e ".[ocr]"  (transformers, torch)
"""

from __future__ import annotations

import logging
from collections.abc import Sequence

from air_canvas.config import RecognitionConfig
from air_canvas.core.types import RecognitionResult, Stroke

logger = logging.getLogger(__name__)


class HFTextRecognizer:
    """TODO(팀원 B):
    - transformers의 TrOCRProcessor + VisionEncoderDecoderModel 로드
      (config.ocr_model_id, 기본값 microsoft/trocr-small-handwritten)
    - 모델 로드는 느리니 첫 recognize() 호출 때 한 번만 (lazy load)
    - preprocess.strokes_to_image()로 만든 이미지를 넣어 텍스트 추출
    - 한글이 필요하면 한국어 손글씨 OCR 모델 후보를 조사해서 README에 정리
    - transformers가 설치 안 된 환경에서도 앱이 죽지 않도록 ImportError 처리
    """

    def __init__(self, config: RecognitionConfig) -> None:
        self.config = config
        self._model = None
        self._processor = None
        self._warned = False

    def recognize(self, strokes: Sequence[Stroke]) -> list[RecognitionResult]:
        # 구현 전까지는 글자를 인식하지 않는다. 예외를 던지면 인식 제스처 때 앱 전체가 멈추므로
        # 경고만 한 번 남기고 빈 결과를 돌려준다 (도형 인식은 그대로 동작).
        if not self._warned:
            logger.warning("OCR은 아직 구현되지 않아 글자는 인식하지 않습니다 (도형만 인식).")
            self._warned = True
        return []
