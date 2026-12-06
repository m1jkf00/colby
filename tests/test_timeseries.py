import warnings

import matplotlib.dates as mdates
import numpy as np
import pandas as pd
import pytest

from colby import cb


def make_series(freq, periods=8, start="2019-01-01"):
    index = pd.date_range(start, periods=periods, freq=freq)
    return pd.Series(np.arange(periods, dtype=float), index=index)


@pytest.mark.parametrize("x_range", [
    ["2019-06-01", "2019-12-31"],
    [mdates.date2num(pd.Timestamp("2019-06-01")), mdates.date2num(pd.Timestamp("2019-12-31"))],
])
def test_impose_ts_xrange_does_not_warn(x_range):
    ser = make_series("ME", periods=24)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        result = cb.impose_ts_xrange(ser, x_range)
    assert list(result.index.month) == [6, 7, 8, 9, 10, 11, 12]
