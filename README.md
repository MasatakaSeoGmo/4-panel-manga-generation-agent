# 4-panel Manga Generation Agent

Generate a 4-panel manga (起承転結) from input text using Gemini for plot creation and nanobanana pro for image generation. Includes dry-run placeholders, logging, and a simple vertical HTML viewer.

## Setup
- With uv (recommended):
```bash
uv sync  # creates .venv and installs deps from pyproject.toml
uv run -- python -m src.main --text "hello"
```
- With pip (manual alternative):
```bash
pip install -r requirements.txt
```

Set environment variables (or use dry-run):
- `GEMINI_API_KEY` — for plot generation.
- `GEMINI_MODEL` — optional, default `gemini-2.5-pro`.
- `GEMINI_LANGUAGE` — optional, default `ja` (plot text/titles/visuals in Japanese).
- `GEMINI_IMAGE_MODEL` — optional, default `gemini-3-pro-image-preview` (Nano Banana Pro).
- `GEMINI_IMAGE_ASPECT_RATIO` — optional, default `16:9`.
- `GEMINI_IMAGE_SIZE` — optional, default `2K` (1K/2K/4K supported per docs).
- `GEMINI_IMAGE_LAYOUT` — `multi` (default, 4 separate images) or `single` (one strip).
- `GEMINI_IMAGE_ASPECT_RATIO_SINGLE` — optional, default `103:256` (derived from doc/Google Gemini.jpg, tall strip).
- `DRY_RUN=true` — to skip external calls and create sample output.

## Run
```bash
python -m src.main --text "博士が新しいロボットを紹介するシーン"
# or using uv (runs in an isolated env):
uv run -- python -m src.main --text "博士が新しいロボットを紹介するシーン"
# or
python -m src.main --text-file input.txt
uv run -- python -m src.main --text-file input.txt
```

Artifacts are written under `outputs/`:
- `outputs/plots/<run_id>.json` — plot JSON.
- `outputs/images/<run_id>_panel_*.png` — panel images.
- `outputs/<run_id>.html` — vertical viewer.
- `outputs/logs/<run_id>.log` — run log.

## Notes
- Pipeline follows Kishotenketsu structure and uses the best-practice guidance in `doc/`.
- The HTML viewer is minimal and optimized for quick inspection of the generated panels.
