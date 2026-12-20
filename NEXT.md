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
With Bazarr v1.6.0 or later, download one Whisper subtitle by hand for something short with speech.
The shim log should show exactly one `POST /asr`. This is also the first real test of the shim with
Bazarr v1.6.3.

## Things you might notice
The shim ignores Bazarr's "Pass video name to Whisper" setting. A clip with no speech gives an empty
subtitle.

## Tell me if
One click in Bazarr still starts two Whisper transcriptions, Whisper stops working with a newer
Bazarr, or the shim container restarts during a long film.

## Housekeeping
Nothing beyond the Modal token in the gitignored `.env`.

## Known rough edges
- Bazarr before v1.6.0 can send the same film twice, which pays for the GPU twice. The cause is in
  Bazarr's job queue, not the shim. bazarrwhispermodal-lkh is closed because v1.6.0 rejects
  duplicates, but no real download has confirmed it. Reopen it if it happens again.

## Feedback log
_Your answers to the session-start question, dated, newest first._
