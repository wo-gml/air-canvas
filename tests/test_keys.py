"""키보드 단축키: 한글 입력 상태에서도 영문 키로 처리되는지 확인."""

import pytest

from air_canvas.app import KEY_COMMANDS, normalize_key


@pytest.mark.parametrize(
    ("hangul", "latin"),
    [("ㄱ", "r"), ("ㅋ", "z"), ("ㅊ", "c"), ("ㄴ", "s"), ("ㅔ", "p"), ("ㅂ", "q"), ("ㅕ", "u")],
)
def test_hangul_jamo_becomes_key_at_same_position(hangul, latin):
    assert normalize_key(ord(hangul)) == ord(latin)


def test_hangul_r_is_not_read_as_digit_one():
    # & 0xFF로 자르면 'ㄱ'(U+3131)이 '1'이 되어 녹화 도구에서 사각형 저장이 되던 문제
    assert normalize_key(ord("ㄱ")) != ord("1")


def test_every_shortcut_works_in_hangul_input():
    hangul_of = {"z": "ㅋ", "c": "ㅊ", "r": "ㄱ", "s": "ㄴ", "p": "ㅔ"}
    for key in KEY_COMMANDS:
        assert normalize_key(ord(hangul_of[key])) == ord(key)


@pytest.mark.parametrize("key", ["r", "q", "1", "0", " "])
def test_ascii_keys_unchanged(key):
    assert normalize_key(ord(key)) == ord(key)


def test_esc_and_no_key():
    assert normalize_key(27) == 27
    assert normalize_key(-1) == -1


def test_extra_flag_bits_are_dropped():
    # 일부 환경은 Num Lock 등 수정 키 정보를 윗자리 비트에 붙여 돌려준다
    assert normalize_key(0x100000 | ord("r")) == ord("r")
