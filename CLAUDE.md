# manga-panel-splitter

## Environment
- Always use `.venv/bin/python`; system python3 lacks dependencies (macOS externally-managed)
- First-time setup: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`
- Dev setup (adds pytest): `.venv/bin/pip install -r requirements-dev.txt`

## Directories
- `input/` — input PDFs
- `output/` — output images

## Common Commands
- Single volume: `.venv/bin/python split_panels.py "input/doraemon_vol01.pdf" -o output/vol01 --prefix vol01`
- Batch all PDFs: `.venv/bin/python batch_split.py` (scans `input/`, outputs to `output/<stem>/`)
- Run tests: `.venv/bin/pytest`
- Parameter tuning: use the `/tune-detection` skill — it renders sample pages via fitz, sweeps the parameter matrix, and cleans up temp files
- Left-to-right manga (non-Japanese): add `--ltr` flag; output format: `--format jpg`

## Output
- Files named: `{prefix}-p{page:03d}-{panel:02d}.jpg` (e.g., `vol01-p003-02.jpg`)
- Cover/single-panel pages fall back to full-page output automatically

## Known Conclusions
- Default parameters `--dpi 300 --min-ratio 0.03` perform best for this series — no adjustment needed
- Page 2 (1 panel/page) is the cover; this is expected, not a detection failure
