from split_panels import _sort_rtl, _sort_ltr

# Boxes: (x, y, w, h)
# Simulate a two-row layout:
#   Row 1 (y≈10):  right panel (x=300), left panel (x=50)
#   Row 2 (y≈200): right panel (x=300), left panel (x=50)
TWO_ROW = [
    (50,  10, 200, 150),
    (300, 10, 200, 150),
    (50,  200, 200, 150),
    (300, 200, 200, 150),
]
PAGE_H = 400


def test_sort_rtl_order():
    result = _sort_rtl(TWO_ROW, PAGE_H)
    # Row 1: right (x=300) before left (x=50)
    assert result[0] == (300, 10, 200, 150)
    assert result[1] == (50,  10, 200, 150)
    # Row 2: right (x=300) before left (x=50)
    assert result[2] == (300, 200, 200, 150)
    assert result[3] == (50,  200, 200, 150)


def test_sort_rtl_count():
    result = _sort_rtl(TWO_ROW, PAGE_H)
    assert len(result) == 4


def test_sort_ltr_order():
    result = _sort_ltr(TWO_ROW, PAGE_H)
    # Row 1: left (x=50) before right (x=300)
    assert result[0] == (50,  10, 200, 150)
    assert result[1] == (300, 10, 200, 150)
    # Row 2: left (x=50) before right (x=300)
    assert result[2] == (50,  200, 200, 150)
    assert result[3] == (300, 200, 200, 150)


def test_sort_rtl_single_row():
    boxes = [(100, 10, 80, 80), (300, 15, 80, 80), (500, 12, 80, 80)]
    result = _sort_rtl(boxes, PAGE_H)
    xs = [b[0] for b in result]
    assert xs == sorted(xs, reverse=True)


def test_sort_ltr_single_row():
    boxes = [(500, 10, 80, 80), (100, 15, 80, 80), (300, 12, 80, 80)]
    result = _sort_ltr(boxes, PAGE_H)
    xs = [b[0] for b in result]
    assert xs == sorted(xs)


def test_sort_empty():
    assert _sort_rtl([], PAGE_H) == []
    assert _sort_ltr([], PAGE_H) == []
