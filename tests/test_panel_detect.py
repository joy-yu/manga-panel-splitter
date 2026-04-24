import numpy as np
import cv2
from split_panels import panel_detect


def _make_page(panels: list[tuple[int, int, int, int]], h: int = 600, w: int = 400) -> np.ndarray:
    """Create a synthetic white page with black-bordered panels."""
    img = np.full((h, w, 3), 255, dtype=np.uint8)
    for x, y, pw, ph in panels:
        cv2.rectangle(img, (x, y), (x + pw, y + ph), (0, 0, 0), thickness=4)
    return img


def test_detect_two_panels():
    # Two side-by-side panels
    img = _make_page([(10, 10, 170, 580), (210, 10, 170, 580)])
    boxes = panel_detect(img, min_ratio=0.03, page_h=600, page_w=400)
    assert len(boxes) == 2


def test_detect_single_panel():
    img = _make_page([(10, 10, 380, 580)])
    boxes = panel_detect(img, min_ratio=0.03, page_h=600, page_w=400)
    assert len(boxes) == 1


def test_detect_four_panels():
    # 2×2 grid
    img = _make_page([
        (10,  10,  170, 270),
        (210, 10,  170, 270),
        (10,  320, 170, 270),
        (210, 320, 170, 270),
    ])
    boxes = panel_detect(img, min_ratio=0.03, page_h=600, page_w=400)
    assert len(boxes) == 4


def test_min_ratio_filters_small_panels():
    # One large panel + one tiny box that should be filtered out
    img = _make_page([(10, 10, 370, 570), (10, 585, 30, 10)])
    boxes = panel_detect(img, min_ratio=0.03, page_h=600, page_w=400)
    assert len(boxes) == 1


def test_returns_list_on_blank_page():
    img = np.full((600, 400, 3), 255, dtype=np.uint8)
    boxes = panel_detect(img, min_ratio=0.03, page_h=600, page_w=400)
    assert isinstance(boxes, list)
