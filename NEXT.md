# NEXT

## Where we are
The public release is out and the project-start ritual has been run (2026-12-20). The published
release has not yet been confirmed with a real Bazarr request.

## How to run
- Backend: `modal deploy modal_whisper.py`; smoke test (uses a Modal GPU): `modal run modal_whisper.py`
- Shim: `docker compose pull`, then `docker compose up -d`
- Lint: `ruff check .` and `ruff format --check .`. There are no automated tests.

## How it behaves
Bazarr sends audio to the shim, which compresses it and passes it to Modal, and an SRT comes back.
The first request after a deploy is slow while the model downloads.

## Try this
Request a Whisper subtitle in Bazarr through the published shim image (bazarrwhispermodal-1zm).

## Things you might notice
The shim ignores Bazarr's "Pass video name to Whisper" setting.

## Tell me if
The subtitle request fails or times out, or the shim container restarts during a long film.

## Housekeeping
Nothing beyond the Modal token in the gitignored `.env`.

## Known rough edges
- `ruff check .` reports two findings in `shim/main.py` (bazarrwhispermodal-o9c).
- There are no automated tests (bazarrwhispermodal-xf7).

## Feedback log
_Your answers to the session-start question, dated, newest first._
