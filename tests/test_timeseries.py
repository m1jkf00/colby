import io
import warnings

import matplotlib.dates as mdates
import numpy as np
import pandas as pd
import pytest

from colby import cb


def make_series(freq, periods=8, start="2019-01-01"):
    index = pd.date_range(start, periods=periods, freq=freq)
    return pd.Series(np.arange(periods, dtype=float), index=index)


def from_csv(ser):
    """Round-trip through CSV, the way data is usually loaded: the index comes back with no freq."""
    buffer = io.StringIO()
    ser.rename("value").to_csv(buffer)
    buffer.seek(0)
    return pd.read_csv(buffer, index_col=0, parse_dates=True)["value"]


def plot_positions(make_exhibit, ser, kind, **kwargs):
    """Plot ser on a fresh panel and return the x positions (matplotlib date numbers) that were drawn."""
    exhibit = make_exhibit()
    dates = cb.period_to_ts(ser).index
    start = (dates[0] - pd.Timedelta(days=400)).strftime("%Y-%m-%d")
    end = (dates[-1] + pd.Timedelta(days=400)).strftime("%Y-%m-%d")
    exhibit.add_panel_ts("p", [start, end], 0, 0)
    ax = exhibit.panel_dict["p"]
    if kind == "barstack":
        exhibit.plot_panel_ts_barstack("p", [ser], **kwargs)
        return np.array([bar.get_x() + bar.get_width() / 2 for bar in ax.patches])
    if kind == "line":
        exhibit.plot_panel_ts_line("p", ser, **kwargs)
    else:
        exhibit.plot_panel_ts_scatter("p", ser, **kwargs)
    return np.asarray(ax.get_lines()[-1].get_xdata(orig=False), dtype=float)


# Half of the nominal period each observation is moved back by, so it sits mid-period
# (a month counts as 30 days, a quarter 91, a year 365).
HALF_PERIOD = {
    "ME": pd.Timedelta(days=15),
    "6ME": pd.Timedelta(days=90),
    "QE": pd.Timedelta(days=45.5),
    "QE-SEP": pd.Timedelta(days=45.5),
    "2QE": pd.Timedelta(days=91),
    "YE": pd.Timedelta(days=182.5),
    "W": pd.Timedelta(days=3.5),
    "D": pd.Timedelta(hours=12),
    "B": pd.Timedelta(hours=12),
    "h": pd.Timedelta(minutes=30),
    "2h": pd.Timedelta(hours=1),
    "6h": pd.Timedelta(hours=3),
    "5min": pd.Timedelta(seconds=150),
    "15min": pd.Timedelta(seconds=450),
}
# pd.infer_freq cannot tell these apart from the dates alone.
INFERRED = {"6ME": "2QE", "QE-SEP": "QE"}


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


@pytest.mark.parametrize("kind", ["line", "scatter", "barstack"])
@pytest.mark.parametrize("source", ["stored freq", "read from CSV"])
@pytest.mark.parametrize("freq", list(HALF_PERIOD))
def test_ts_plots_put_each_observation_mid_period(make_exhibit, freq, source, kind):
    ser = make_series(freq, periods=12, start="2018-12-31")
    half = HALF_PERIOD[freq]
    if source == "read from CSV":
        ser = from_csv(ser)
        assert ser.index.freq is None
        half = HALF_PERIOD[INFERRED.get(freq, freq)]
    expected = mdates.date2num(ser.index - half)
    np.testing.assert_allclose(plot_positions(make_exhibit, ser, kind), expected, rtol=0, atol=1e-6)


@pytest.mark.parametrize("kind", ["line", "barstack"])
@pytest.mark.parametrize("ser_freq, freq", [
    ("m", "ME"), ("6m", "6ME"), ("q", "QE"), ("2q", "2QE"), ("y", "YE"), ("a", "YE"), ("w", "W"),
    ("d", "D"), ("b", "B"), ("h", "h"), ("2h", "2h"), ("min", "min"), ("5min", "5min"),
    ("M", "ME"), ("Q", "QE"), ("5MIN", "5min"),
    ("ME", "ME"), ("QE-DEC", "QE"), ("W-SUN", "W"), ("6ME", "6ME"),
])
def test_explicit_ser_freq(make_exhibit, ser_freq, freq, kind):
    ser = from_csv(make_series(freq, periods=12, start="2018-12-31"))
    days = {"min": 1 / 1440}.get(freq) or HALF_PERIOD[freq] / pd.Timedelta(days=1) * 2
    expected = mdates.date2num(ser.index - pd.Timedelta(days=days / 2))
    positions = plot_positions(make_exhibit, ser, kind, ser_freq=ser_freq)
    np.testing.assert_allclose(positions, expected, rtol=0, atol=1e-6)


def test_weekly_period_index_plots_like_its_datetime_twin(make_exhibit):
    periods = pd.Series(np.arange(10.0), index=pd.period_range("2019-01-06", periods=10, freq="W"))
    dates = pd.Series(np.arange(10.0), index=pd.date_range("2019-01-06", periods=10, freq="W"))
    for kind in ["line", "barstack"]:
        np.testing.assert_allclose(plot_positions(make_exhibit, periods, kind),
                                   plot_positions(make_exhibit, dates, kind), rtol=0, atol=1e-6)


# Positions center_ts_obs gave for a Jan 31, 2019 observation before this change, plus the
# shorthand that used to fail ("w" and "6m").
@pytest.mark.parametrize("ser_freq, first", [
    ("min", "2019-01-30 23:59:30"), ("5min", "2019-01-30 23:57:30"), ("h", "2019-01-30 23:30"),
    ("2h", "2019-01-30 23:00"), ("d", "2019-01-30 12:00"), ("b", "2019-01-30 12:00"),
    ("m", "2019-01-16"), ("q", "2018-12-16 12:00"), ("2q", "2019-01-31"), ("a", "2018-08-01 12:00"),
    ("y", "2018-08-01 12:00"), ("w", "2019-01-27 12:00"), ("6m", "2018-11-02"),
])
def test_center_ts_obs_shorthand(ser_freq, first):
    centered = cb.center_ts_obs(make_series("ME"), ser_freq)
    assert centered.index[0] == pd.Timestamp(first)


@pytest.mark.parametrize("freq, days", [
    ("<MonthEnd>", 30), ("<6 * MonthEnds>", 180), ("<QuarterEnd: startingMonth=12>", 91),
    ("<2 * QuarterEnds: startingMonth=12>", 182), ("<YearEnd: month=12>", 365),
    ("<Week: weekday=6>", 7), ("Week: weekday=6>", 7), ("<Day>", 1), ("<BusinessDay>", 1),
    ("<Hour>", 1 / 24), ("<2 Hours>", 2 / 24), ("<2 * Hours>", 2 / 24),
    ("<Minute>", 1 / 1440), ("<5 Minutes>", 5 / 1440), ("<5 * Minutes>", 5 / 1440),
    ("ME", 30), ("QE-DEC", 91), ("QE-SEP", 91), ("YE-DEC", 365), ("W-SUN", 7), ("D", 1), ("B", 1), ("15min", 15 / 1440),
    ("m", 30), ("6m", 180), ("q", 91), ("2q", 182), ("a", 365), ("w", 7),
    (pd.offsets.MonthEnd(), 30), (pd.offsets.Hour(6), 0.25),
])
def test_calc_ts_bar_width(freq, days):
    assert cb.calc_ts_bar_width(freq) == pytest.approx(days)


def test_unsupported_frequency_is_returned_unchanged():
    ser = make_series("bh", periods=12, start="2019-01-02 09:00")
    pd.testing.assert_series_equal(cb.center_ts_obs(ser), ser)
    with pytest.raises(ValueError):
        cb.calc_ts_bar_width(ser.index.freq)


def test_unrecognized_frequency_raises_value_error():
    with pytest.raises(ValueError):
        cb.center_ts_obs(make_series("ME"), "fortnightly")
    with pytest.raises(ValueError):
        cb.calc_ts_bar_width("fortnightly")


# Month-, quarter- and year-start dates (how FRED and pd.date_range(freq="MS") give them)
# should plot exactly where the same periods' end dates do.
@pytest.mark.parametrize("kind", ["line", "scatter", "barstack"])
@pytest.mark.parametrize("source", ["stored freq", "read from CSV"])
@pytest.mark.parametrize("start_freq, end_freq", [
    ("MS", "ME"), ("QS", "QE"), ("QS-OCT", "QE-SEP"), ("YS", "YE"), ("6MS", "6ME"),
])
def test_period_start_dates_plot_like_period_end_dates(make_exhibit, start_freq, end_freq, source, kind):
    starts = make_series(start_freq, periods=12, start="2019-01-01")
    # The same periods, dated by their last day (the first 6ME period here is Jan-Jun 2019).
    ends = make_series(end_freq, periods=12, start="2019-06-30" if end_freq == "6ME" else "2019-01-01")
    if source == "read from CSV":
        if start_freq == "6MS":
            pytest.skip("pd.infer_freq reads 6-month starts as 2 quarters")
        starts = from_csv(starts)
    np.testing.assert_allclose(plot_positions(make_exhibit, starts, kind),
                               plot_positions(make_exhibit, ends, kind), rtol=0, atol=1e-6)


def test_center_ts_obs_month_start_shorthand():
    centered = cb.center_ts_obs(make_series("MS", start="2019-02-01"), "MS")
    assert centered.index[0] == pd.Timestamp("2019-02-13")
