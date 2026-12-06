from collections import Counter

import numpy as np
import pytest

Y_TICKS = list(range(-25, 30, 5))
X_TICKS = list(range(0, 12, 2))
# Six ticks ending at the end of the axis
SIX = {"num_range": [0, 25], "tick_pos": range(0, 30, 5)}


def labels(numbers):
    return Counter(str(number) for number in numbers)


def drawn(exhibit):
    return Counter(text.get_text() for text in exhibit.panel_dict["p"].texts)


@pytest.mark.parametrize("kwargs, expected", [
    ({}, Y_TICKS),
    ({"side_list": ["right"]}, Y_TICKS),
    ({"side_list": ["left"]}, Y_TICKS),
    ({"major_at_end": False}, Y_TICKS),
    ({"label_skip": 2}, [-25, -15, -5, 5, 15, 25]),
    ({"invert": True}, Y_TICKS),
    ({"invert": True, "label_skip": 2}, [-25, -15, -5, 5, 15, 25]),
    ({"tick_pos": range(-20, 25, 5)}, list(range(-20, 25, 5)) + [25]),
    ({"tick_pos": []}, [25]),
    ({"add_major_label": False}, Y_TICKS),
    # With six ticks, the end of the axis is labeled after the label_skip pattern, as it always has been.
    ({**SIX, "label_skip": 2}, [0, 10, 20, 25]),
    ({**SIX, "label_skip": 3}, [0, 15, 25]),
    ({**SIX, "label_skip": 2, "add_minor_labels": False}, [25]),
    ({**SIX, "label_skip": 2, "invert": True}, [0, 10, 20]),
])
def test_y_numaxis_labels_each_tick_once(make_exhibit, kwargs, expected):
    exhibit = make_exhibit()
    exhibit.add_panel_nonts("p", 0, 0)
    kwargs = {"num_range": [-25, 25], "tick_pos": Y_TICKS, **kwargs}
    exhibit.format_panel_numaxis("p", axis=1, **kwargs)
    assert drawn(exhibit) == labels(expected)


@pytest.mark.parametrize("kwargs, expected", [
    ({}, X_TICKS),
    ({"major_at_end": True}, X_TICKS),
    ({"major_at_end": True, "side_list": ["bottom", "top"]}, X_TICKS),
    ({"major_at_end": True, "label_skip": 2}, [0, 4, 8, 10]),
    ({"major_at_end": True, "tick_pos": []}, [10]),
])
def test_x_numaxis_labels_each_tick_once(make_exhibit, kwargs, expected):
    exhibit = make_exhibit()
    exhibit.add_panel_nonts("p", 0, 0)
    kwargs = {"num_range": [0, 10], "tick_pos": X_TICKS, **kwargs}
    exhibit.format_panel_numaxis("p", axis=0, **kwargs)
    assert drawn(exhibit) == labels(expected)


@pytest.mark.parametrize("axis, kwargs", [
    (1, {"label_skip": 2}),
    (1, {"label_skip": 3, "add_minor_labels": False}),
    (1, {"add_major_label": False}),
    (1, {"label_skip": 2, "invert": True}),
    (0, {"label_skip": 2, "major_at_end": True}),
])
def test_numpy_ticks_get_the_same_labels_as_a_list(make_exhibit, axis, kwargs):
    results = []
    for ticks in (list(range(0, 30, 5)), np.arange(0, 30, 5)):
        exhibit = make_exhibit()
        exhibit.add_panel_nonts("p", 0, 0)
        exhibit.format_panel_numaxis("p", axis=axis, num_range=[0, 25], tick_pos=ticks, **kwargs)
        results.append(drawn(exhibit))
    assert results[0] == results[1]
