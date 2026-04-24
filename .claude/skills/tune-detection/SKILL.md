---
name: tune-detection
description: Test different panel detection parameter combinations on specified PDF pages, output a comparison report, and recommend the optimal configuration
---

# Panel Detection Parameter Tuning

## Task

Run `split_panels.py` with different parameter combinations on a user-specified PDF, collect detection statistics, and recommend the best configuration.

## Usage

The user must provide:

- Target PDF (e.g. "vol05")
- Optional: page range of interest (default: first 5 pages)

## Steps

1. Confirm the target PDF path (`input/<name>.pdf`)
2. Create a temporary output directory `/tmp/tune_test/`
3. Test each combination in the following matrix:

| DPI | min-ratio |
| --- | --------- |
| 150 | 0.01      |
| 150 | 0.03      |
| 150 | 0.05      |
| 300 | 0.01      |
| 300 | 0.03      |
| 300 | 0.05      |

4. Command per combination:
   ```
   .venv/bin/python split_panels.py "<pdf>" -o /tmp/tune_test/<tag>/ --prefix test --dpi <dpi> --min-ratio <ratio>
   ```
5. Per combination, collect: total panel count, average panels per page, failed pages (full-page fallback)
6. Output a comparison table and mark the recommended configuration (reasonable panel count, fewest failures)
7. Clean up `/tmp/tune_test/`

## Evaluation Criteria

- 4–8 panels per page on average is normal manga density
- Too many full-page outputs (1 panel/page) indicates `--min-ratio` is too large or `--dpi` too low
- Abnormally high panel count (>15/page) indicates `--min-ratio` is too small
