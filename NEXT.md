# NEXT

## Where we are
The public release is confirmed end to end: on 2026-12-20 a full-length film went from Bazarr through
the published shim to Modal, and the subtitle was saved. The image can be pulled without a login.
Tests and lint now run in CI.

## How to run
- Backend: `modal deploy modal_whisper.py`; smoke test (uses a Modal GPU): `modal run modal_whisper.py`
- Shim: `docker compose pull`, then `docker compose up -d`
- Tests and lint: `pip install -r requirements-dev.txt`, then `pytest`, `ruff check .` and
  `ruff format --check .`

## How it behaves
Bazarr sends audio to the shim, which compresses it and passes it to Modal, and an SRT comes back.
The first request after a deploy is slow while the model downloads.

## Try this
Pull the rebuilt shim image when convenient. It behaves the same as the old one.

## Things you might notice
The shim ignores Bazarr's "Pass video name to Whisper" setting. A clip with no speech gives an empty
subtitle.

## Tell me if
One click in Bazarr starts two Whisper transcriptions again, or the shim container restarts during a
long film.

## Housekeeping
Nothing beyond the Modal token in the gitignored `.env`.

## Known rough edges
- One manual search made Bazarr send the same film twice, so the GPU time was paid for twice
  (bazarrwhispermodal-lkh).

## Feedback log
_Your answers to the session-start question, dated, newest first._
