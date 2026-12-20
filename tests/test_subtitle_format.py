"""Subtitle formatting in modal_whisper.py."""

from types import SimpleNamespace

import pytest

from modal_whisper import _format, _ts


def seg(start: float, end: float, text: str) -> SimpleNamespace:
    return SimpleNamespace(start=start, end=end, text=text)


SEGMENTS = [seg(0.0, 1.5, " Hello there."), seg(3661.25, 3662.0, " Olá, João. ")]


@pytest.mark.parametrize(
    ("seconds", "expected"),
    [
        (0, "00:00:00,000"),
        (1.5, "00:00:01,500"),
        (3661.25, "01:01:01,250"),
        (59.9996, "00:01:00,000"),  # rounding must carry into the minutes
        (3599.9999, "01:00:00,000"),
        (-0.2, "00:00:00,000"),  # never a negative timestamp
        (360000, "100:00:00,000"),
    ],
)
def test_ts_formats_srt_timestamp(seconds, expected):
    assert _ts(seconds) == expected


def test_ts_uses_given_separator():
    assert _ts(1.5, ".") == "00:00:01.500"


def test_format_srt_numbers_and_strips_cues():
    assert _format(SEGMENTS, "srt") == (
        "1\n00:00:00,000 --> 00:00:01,500\nHello there.\n\n"
        "2\n01:01:01,250 --> 01:01:02,000\nOlá, João.\n"
    )


def test_format_vtt_has_header_and_dot_timestamps():
    assert _format(SEGMENTS, "vtt") == (
        "WEBVTT\n\n00:00:00.000 --> 00:00:01.500\nHello there.\n\n"
        "01:01:01.250 --> 01:01:02.000\nOlá, João.\n"
    )


def test_format_txt_joins_text():
    assert _format(SEGMENTS, "txt") == "Hello there. Olá, João.\n"


@pytest.mark.parametrize("output", ["SRT", "", None, "unknown"])
def test_format_falls_back_to_srt(output):
    assert _format(SEGMENTS, output) == _format(SEGMENTS, "srt")


def test_format_srt_without_speech_is_empty():
    assert _format([], "srt") == ""
