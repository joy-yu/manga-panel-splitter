# Contributing

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt -r requirements-dev.txt
```

## Running Tests

```bash
.venv/bin/python -m pytest tests/ -v
```

## Reporting Issues

Please include:
- OS and Python version
- A sample PDF page (or a description of its layout)
- The command you ran and the full output
- Expected vs. actual panel count per page

## Pull Requests

1. Fork the repo and create a feature branch
2. Add or update tests for any logic you change
3. Ensure `pytest` passes before opening the PR
4. Keep each PR focused on a single change

## Key Files

- `split_panels.py` — all logic lives here: PDF rendering, panel detection, sorting, cropping
- `tests/` — unit tests for detection and sorting helpers
