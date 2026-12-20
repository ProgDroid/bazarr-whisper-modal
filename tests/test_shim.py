"""The shim's FLAC streaming and the HTTP contract Bazarr relies on."""

import asyncio
import io
from types import SimpleNamespace

import numpy as np
import pytest
import soundfile as sf
from fastapi.testclient import TestClient

import main


class FakeUpload:
    """An upload that records how much is asked for on each read."""

    def __init__(self, data: bytes):
        self._buf = io.BytesIO(data)
        self.reads: list[int] = []

    async def read(self, size: int = -1) -> bytes:
        self.reads.append(size)
        return self._buf.read(size)


class FakeMethod:
    """Stands in for a Modal method: records the call made via .remote.aio()."""

    def __init__(self, result):
        self.calls: list[tuple] = []

        async def aio(*args):
            self.calls.append(args)
            return result

        self.remote = SimpleNamespace(aio=aio)


def pcm(samples: int) -> bytes:
    rng = np.random.default_rng(0)
    return rng.integers(-32768, 32768, samples, dtype=np.int16).tobytes()


def encode(upload: FakeUpload, max_bytes: int | None = None) -> bytes:
    return asyncio.run(main._upload_to_flac(upload, max_bytes))


def decode(flac: bytes) -> bytes:
    data, rate = sf.read(io.BytesIO(flac), dtype="int16")
    assert rate == main.SAMPLE_RATE
    assert data.ndim == 1
    return data.tobytes()


@pytest.fixture
def whisper(monkeypatch):
    fake = SimpleNamespace(
        transcribe=FakeMethod("1\n00:00:00,000 --> 00:00:01,000\nOlá\n"),
        detect_language=FakeMethod(
            {
                "language_code": "en",
                "detected_language": "english",
                "confidence": 0.9,
            }
        ),
    )
    monkeypatch.setattr(main, "_whisper", fake)
    return fake


@pytest.fixture
def client():
    return TestClient(main.api)


# Odd chunk sizes split int16 samples across reads, which the carry must rejoin.
@pytest.mark.parametrize("chunk", [3, 999, 1000, 1 << 22])
def test_flac_is_lossless_for_any_chunk_size(monkeypatch, chunk):
    monkeypatch.setattr(main, "READ_CHUNK", chunk)
    audio = pcm(5000)
    assert decode(encode(FakeUpload(audio))) == audio


def test_flac_drops_only_a_trailing_half_sample():
    audio = pcm(100)
    assert decode(encode(FakeUpload(audio + b"\x7f"))) == audio


def test_flac_reads_upload_in_bounded_chunks(monkeypatch):
    # Reading the whole upload at once is what OOM-killed the container:
    # docs/incident-2026-06-29-shim-oom.md
    monkeypatch.setattr(main, "READ_CHUNK", 1000)
    upload = FakeUpload(pcm(5000))
    encode(upload)
    assert len(upload.reads) == 11  # ten full chunks, then end of file
    assert set(upload.reads) == {1000}


def test_flac_max_bytes_keeps_only_the_head(monkeypatch):
    monkeypatch.setattr(main, "READ_CHUNK", 1000)
    audio = pcm(5000)
    upload = FakeUpload(audio)
    assert decode(encode(upload, max_bytes=2500)) == audio[:2500]
    assert sum(upload.reads) == 2500


def test_asr_forwards_flac_and_params_and_returns_raw_srt(client, whisper):
    audio = pcm(1600)
    response = client.post(
        "/asr?task=translate&language=pt&output=srt&encode=false",
        files={"audio_file": audio},
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/plain; charset=utf-8"
    assert response.content == "1\n00:00:00,000 --> 00:00:01,000\nOlá\n".encode()
    [(flac, *params)] = whisper.transcribe.calls
    assert decode(flac) == audio
    assert params == ["translate", "pt", "srt"]


def test_asr_defaults_to_transcribe_srt_with_language_detection(client, whisper):
    client.post("/asr?language=", files={"audio_file": pcm(16)})
    [(_flac, *params)] = whisper.transcribe.calls
    assert params == ["transcribe", None, "srt"]


def test_detect_language_sends_only_the_first_30_seconds(client, whisper):
    audio = pcm(main.SAMPLE_RATE * 31)
    response = client.post("/detect-language?encode=false", files={"audio_file": audio})
    assert response.status_code == 200
    assert response.json() == {
        "language_code": "en",
        "detected_language": "english",
        "confidence": 0.9,
    }
    [(flac,)] = whisper.detect_language.calls
    assert decode(flac) == audio[: 30 * 16000 * 2]


def test_status_reports_a_version_for_bazarrs_connection_test(client):
    response = client.get("/status")
    assert response.status_code == 200
    assert response.json()["version"]
