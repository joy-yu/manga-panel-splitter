# manga-panel-splitter

A CLI tool that splits manga PDF pages into individual panel images.

## How It Works

1. Render each PDF page to a high-resolution image via PyMuPDF
2. Detect panel contours using OpenCV (Otsu binarization + morphological closing)
3. Sort panels in reading order (right-to-left, top-to-bottom by default)
4. Crop and save each panel as JPG / PNG

## Installation

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Dependencies: `pymupdf` `opencv-python-headless` `numpy` `Pillow`

## Usage

### Single PDF (`split_panels.py`)

```bash
.venv/bin/python split_panels.py <input.pdf> [options]
```

### Single PDF Options

| Flag            | Default      | Description                                         |
| --------------- | ------------ | --------------------------------------------------- |
| `-o / --output` | `./output`   | Output directory                                    |
| `--dpi`         | `300`        | PDF render resolution                               |
| `--min-ratio`   | `0.03`       | Minimum panel area as a fraction of page area       |
| `--prefix`      | PDF filename | Output filename prefix                              |
| `--format`      | `jpg`        | Output format: `jpg` or `png`                       |
| `--ltr`         | off          | Enable left-to-right reading order (default is RTL) |
| `--scale`       | `0.5`        | Output image scale factor (e.g. `1.0` for original size) |

### Single PDF Example

```bash
.venv/bin/python split_panels.py "input/doraemon_vol01.pdf" -o output/vol01 --prefix vol01
```

Output filenames follow the pattern `{prefix}-p{page:03d}-{panel:02d}.jpg`, e.g. `vol01-p002-03.jpg`.

### Batch PDFs (`batch_split.py`)

Use `batch_split.py` to process all PDFs under `input/` in one run. Each PDF is written to `output/<pdf_filename>/`.

```bash
.venv/bin/python batch_split.py [options]
```

### Batch Options

| Flag       | Default  | Description                                       |
| ---------- | -------- | ------------------------------------------------- |
| `--input`  | `input`  | Input directory containing `*.pdf`                |
| `--output` | `output` | Output root directory                             |
| `--dpi`    | `300`    | PDF render resolution passed to `split_panels.py` |
| `--format` | `jpg`    | Output format: `jpg` or `png`                     |
| `--scale`  | `0.5`    | Output image scale factor, passed to `split_panels.py` |

### Batch Example

```bash
.venv/bin/python batch_split.py --input input --output output --dpi 300 --format jpg
```

If no PDF files are found, the script exits with code `1`.

## Directory Structure

```
manga-panel-splitter/
├── split_panels.py   # main script
├── requirements.txt
├── input/            # place input PDFs here
└── output/           # split results (one subdirectory per volume)
```

## Notes

- Pages with no detected panels (e.g. covers) are saved as a single full-page image — this is expected behavior
- Default parameters `--dpi 300 --min-ratio 0.03` work best for black-and-white manga with clear panel borders
- Color manga works as long as panel borders have sufficient contrast against the background
