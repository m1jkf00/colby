import numpy as np
import pandas as pd
import pytest

COUNTRIES = ["Canada", "France", "Germany", "Italy"]
FIRST = [1.5, -2.0, 3.0, 4.0]
SECOND = [0.5, 1.0, -1.0, 2.0]

CS_INPUTS = {
    "lists": lambda: [FIRST, SECOND],
    "numpy arrays": lambda: [np.array(FIRST), np.array(SECOND)],
    "Series labeled by country": lambda: [pd.Series(FIRST, index=COUNTRIES), pd.Series(SECOND, index=COUNTRIES)],
    "DataFrame columns": lambda: [column for _, column in pd.DataFrame({"a": FIRST, "b": SECOND}, index=COUNTRIES).items()],
    "Series labeled by year": lambda: [pd.Series(FIRST, index=range(2020, 2024)), pd.Series(SECOND, index=range(2020, 2024))],
}


@pytest.mark.parametrize("orientation", ["vertical", "horizontal"])
@pytest.mark.parametrize("name", list(CS_INPUTS))
def test_cs_barstack_stacks_by_position(make_exhibit, name, orientation):
    exhibit = make_exhibit()
    exhibit.add_panel_nonts("p", 0, 0)
    exhibit.plot_panel_cs_barstack("p", CS_INPUTS[name](), orientation=orientation)
    bars = exhibit.panel_dict["p"].patches
    if orientation == "vertical":
        sizes, bases = [bar.get_height() for bar in bars], [bar.get_y() for bar in bars]
    else:
        sizes, bases = [bar.get_width() for bar in bars], [bar.get_x() for bar in bars]
    assert sizes == FIRST + SECOND
    # The second series sits on the first one's positive or negative running total.
    assert bases == [0, 0, 0, 0] + [1.5, 0, 0, 4.0]


@pytest.mark.parametrize("x_obs, y_obs", [
    ([2000, 2005, 2010], [[1.0, 2.0, 3.0], [1.0, -1.0, 1.0]]),
    (pd.Series([2000, 2005, 2010], index=["a", "b", "c"]),
     [pd.Series([1.0, 2.0, 3.0], index=["a", "b", "c"]), pd.Series([1.0, -1.0, 1.0], index=["a", "b", "c"])]),
    ([2000, 2005, 2010],
     [pd.Series([1.0, 2.0, 3.0], index=[2000, 2005, 2010]), pd.Series([1.0, -1.0, 1.0], index=[2000, 2005, 2010])]),
])
def test_num_barstack_stacks_by_position(make_exhibit, x_obs, y_obs):
    exhibit = make_exhibit()
    exhibit.add_panel_nonts("p", 0, 0)
    exhibit.plot_panel_num_barstack("p", x_obs, y_obs)
    bars = exhibit.panel_dict["p"].patches
    assert [bar.get_x() + bar.get_width() / 2 for bar in bars] == [2000, 2005, 2010] * 2
    assert [bar.get_width() for bar in bars] == [5] * 6
    assert [bar.get_y() for bar in bars] == [0, 0, 0, 1.0, 0, 3.0]
