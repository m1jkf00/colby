import pandas as pd
import pytest

from colby import cb


@pytest.mark.parametrize("freq, skip, start, end, first, last, count", [
    ("S", "", "2024-01-01 00:00", "2024-01-01 00:01", "2024-01-01 00:00:00", "2024-01-01 00:01:00", 61),
    ("MIN", "", "2024-01-01 00:00", "2024-01-01 01:00", "2024-01-01 00:00", "2024-01-01 01:00", 61),
    ("MIN", 15, "2024-01-01 00:00", "2024-01-01 01:00", "2024-01-01 00:00", "2024-01-01 01:00", 5),
    ("H", "", "2024-01-01", "2024-01-03", "2024-01-01 00:00", "2024-01-03 00:00", 49),
    ("H", 6, "2024-01-01", "2024-01-03", "2024-01-01 00:00", "2024-01-03 00:00", 9),
    ("h", "6", "2024-01-01", "2024-01-03", "2024-01-01 00:00", "2024-01-03 00:00", 9),
    ("D", "", "2024-01-01", "2024-01-31", "2024-01-01", "2024-01-31", 31),
    ("B", "", "2024-01-01", "2024-01-31", "2024-01-01", "2024-01-31", 23),
    ("W", "", "2024-01-01", "2024-03-31", "2024-01-07", "2024-03-31", 13),
    ("M", "", "2024-01-15", "2024-12-31", "2024-02-01", "2024-12-01", 11),
    ("M", 3, "2024-01-01", "2024-12-31", "2024-01-01", "2024-10-01", 4),
    ("Q", "", "2024-01-01", "2025-12-31", "2024-01-01", "2025-10-01", 8),
    ("A", "", "2019-01-01", "2020-12-31", "2019-01-01", "2020-01-01", 2),
    ("Y", "", "2019-01-01", "2020-12-31", "2019-01-01", "2020-01-01", 2),
])
def test_gen_ts_tick_label_range(freq, skip, start, end, first, last, count):
    dates = cb.gen_ts_tick_label_range(start, end, freq, skip=skip)
    assert (dates[0], dates[-1], len(dates)) == (pd.Timestamp(first), pd.Timestamp(last), count)


def test_hourly_panel_with_six_hour_ticks(make_exhibit):
    ser = pd.Series(range(48), index=pd.date_range("2024-01-01", periods=48, freq="h"), dtype=float)
    exhibit = make_exhibit()
    exhibit.add_panel_ts("p", ["2024-01-01", "2024-01-03"], 0, 0)
    exhibit.plot_panel_ts_line("p", ser)
    ticks = cb.gen_ts_tick_label_range("2024-01-01", "2024-01-03", "H", skip=6)
    exhibit.format_panel_ts_xaxis("p", minor_pos=ticks, label_dates=ticks[:-1], label_fmt="%H:%M")
    labels = [text.get_text() for text in exhibit.panel_dict["p"].texts]
    assert labels == ["00:00", "06:00", "12:00", "18:00"] * 2


def test_label_dates_without_a_format_raises(make_exhibit):
    exhibit = make_exhibit()
    exhibit.add_panel_ts("p", ["2019-01-01", "2020-12-31"], 0, 0)
    with pytest.raises(ValueError, match="label_fmt"):
        exhibit.format_panel_ts_xaxis("p", minor_pos=cb.gen_ts_tick_label_range("2019-01-01", "2020-12-31", "Q"),
                                      label_dates=cb.gen_ts_tick_label_range("2019-01-01", "2020-12-31", "Y"))
