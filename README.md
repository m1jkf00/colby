# colby
Python module for line graphs, scatterplots, bar charts, tables, and pie charts.

Github repo: https://github.com/m1jkf00/colby

This package facilitates the construction of chartpackets (single- or multi-page long pdfs of charts or tables).
The code is built on top of matplotlib and imposes certain stylistic choices. See the examples folder.

## Install

colby needs Python 3.10 or newer, matplotlib 3.9+, pandas 2.2+, and pypdf 3.1+. Install it with pip:

```
pip install git+https://github.com/m1jkf00/colby
```

or, from a clone, `pip install .` (`pip install -e .` if you plan to edit the code). Either way it is imported as `from colby import cb`.

## Quick start

Each `Exhibit` is one page. Add panels to its grid, plot on them, save each page, and join the pages into a packet:

```python
import matplotlib
import pandas as pd
from colby import cb

fonts = matplotlib.get_data_path() + "/fonts/ttf/"
exhibit = cb.Exhibit([1, 1], normal_font = fonts + "DejaVuSans.ttf", bold_font = fonts + "DejaVuSans-Bold.ttf",
                     italic_font = fonts + "DejaVuSans-Oblique.ttf", bold_italic_font = fonts + "DejaVuSans-BoldOblique.ttf")
exhibit.add_exhibit_title("Quarterly sales")

sales = pd.Series([3, 4, 6, 5, 7, 8, 7, 9], index = pd.date_range("2019-01-01", periods = 8, freq = "QE"))
exhibit.add_panel_ts("sales", ["2019-01-01", "2020-12-31"], 0, 0)
exhibit.plot_panel_ts_barstack("sales", [sales])
exhibit.format_panel_numaxis("sales", num_range = [0, 10], tick_pos = range(0, 12, 2))
exhibit.format_panel_ts_xaxis("sales", minor_pos = cb.gen_ts_tick_label_range("2019-01-01", "2020-12-31", "Q"),
                              label_dates = cb.gen_ts_tick_label_range("2019-01-01", "2020-12-31", "Y"), label_fmt = "%Y")
exhibit.save_exhibit("page1.pdf")
exhibit.close()

cb.concat_pdf(["page1.pdf"], "packet.pdf")
```

examples/sample_exhibits.py builds a five-page packet that uses every kind of panel. `help(cb)` lists the functions, and `help(cb.Exhibit)` the methods.

Time series may have a DatetimeIndex or a PeriodIndex. Their frequency is read from the index, or inferred when the index has none (as with data read by `pd.read_csv(..., parse_dates = True)`); pass `ser_freq` when a series is too short to infer it.

## Fonts

Each `Exhibit` takes paths to four font files (normal, bold, italic, and bold-italic). Any .ttf or .otf files work. The examples use TeX Gyre Heros, a free Helvetica clone available from [CTAN](https://ctan.org/pkg/tex-gyre-heros), and fall back to the DejaVu Sans fonts that ship with matplotlib when its files are not found.

## matplotlib settings

Creating an `Exhibit` switches matplotlib to its "classic" style and changes a few rcParams (the figure background color, top spines, and line widths) for the rest of the Python session. In a notebook, plain matplotlib figures made afterward pick up that style; `matplotlib.rcdefaults()` restores the defaults.

## Tests

```
pip install -e ".[test]"
pytest
```

The tests use matplotlib's bundled fonts, so no fonts need to be installed.

## Changes

Unreleased  
Fixes for pandas 3, Python 3.13, and series whose index has no stored frequency, plus packaging and tests.

pyproject.toml  
colby can be installed with pip and is imported as `from colby import cb`

tests/, .github/workflows/tests.yml  
New pytest suite, run on Python 3.10 through 3.14 with the latest packages and with the oldest supported ones

center_ts_obs(), calc_ts_bar_width()  
Frequencies are read as pandas offsets instead of being looked up in tables of names. Series read from CSV (no stored freq), weekly, semiannual, multi-minute and multi-hour, fiscal-quarter, and month-, quarter-, and year-start series now plot instead of raising KeyError  
Positions of series that plotted before are unchanged  
An unsupported frequency is returned unchanged, as documented, and an unrecognized one raises ValueError

impose_ts_xrange()  
Removed the unit argument that made pandas 3 warn twice on every time-series plot

gen_ts_tick_label_range()  
Fixed "S", "MIN", and "H" ranges, which raised ValueError

concat_pdf()  
Switched from the deprecated PyPDF2 to pypdf

Exhibit.close()  
New method that closes an exhibit's figure after its last save, so long packets do not keep every page open

Exhibit.plot_panel_ts_line(), Exhibit.plot_panel_ts_scatter(), Exhibit.plot_panel_ts_barstack()  
ser_freq also accepts pandas frequency aliases and DateOffsets, and any multiple of the shorthand (ie "3m")

Exhibit.plot_panel_cs_barstack(), Exhibit.plot_panel_num_barstack()  
Accept pandas Series with labels (ie DataFrame columns indexed by category)

Exhibit.format_panel_numaxis()  
The label at the end of the axis is no longer drawn twice, and tick_pos = [] works  
tick_pos given as a numpy array gets the same labels as the same ticks in a list

Exhibit.format_panel_ts_xaxis()  
Raises ValueError, instead of printing a message, when label_dates is given without label_fmt

examples/  
Font paths come from one font_folder variable and fall back to matplotlib's DejaVu Sans fonts  
sample_exhibits.py closes each page after saving it

2024-11-18 Update  
Update was necessary to maintain functionality following the removal of freq from pandas Timestamps.  
See details below.

code/cb.py:  
Updated latest Python and package versions used for testing

impose_ts_xrange()  
Changed freq argument to unit

form_partition()  
Corrected typo in docstring

center_ts_obs()  
Added support for "y" freq shorthand and expanded acceptable freq str to include str versions of pd.period.freq
Conformed to new conventions for frequency shorthand (case-sensitivity and "Y" for annual)

concat_pdf()  
Switched to using PdfMerger

Exhibit.plot_panel_cs_pie()  
Corrected default value for start_angle

Exhibit.gen_ts_tick_label_range()  
Added dict to deal with "A" shorthand for annual being deprecated in favor of "Y"  
Fixed capitalization for intraday frequencies with dict entries

Exhibit.plot_panel_ts_line()  
Added code to check for presence of freq parameter in ser's index. If it's not there, it tries to use pd.infer_freq.  
Conformed to new conventions for frequency shorthand (case-sensitivity and "Y" for annual)

Exhibit.plot_panel_ts_scatter()  
Added code to check for presence of freq parameter in ser's index. If it's not there, it tries to use pd.infer_freq.  
Conformed to new conventions for frequency shorthand (case-sensitivity and "Y" for annual)

Exhibit.plot_panel_ts_barstack()  
Added code to check for presence of freq parameter in ser's index. If it's not there, it tries to use pd.infer_freq.  
Conformed to new conventions for frequency shorthand (case-sensitivity and "Y" for annual)

Exhibit.format_panel_ts_xaxis()  
Switched dummy_date to dummy_range using pd.date_range to ensure freq attribute is available  
Added optional label_dates_freqs and infer_freq_from_fmt (preferred) to help give more control over placement of labels  
  If these arguments are not given, the function tries to infer frequencies from label_dates if possible  
Conforms to new conventions for frequency shorthand (case-sensitivity and "Y" for annual))


examples/pie_chart.py  
Corrected default for auto_pct parameter  
Marked this file as obsolete since a pie chart has been added to sample_exhibits.py


examples/sample_exhibits.py  
Adjusted panel aliases to be more convenient (recommended use)  
Added use of label_date_freqs argument for Exhibit 1's panel 0 format_panel_ts_xaxis() call  
Added footnotes to tables on pages 3 and 4 to mark their code as obsolete  
Added fifth page featuring a pie chart and a table made with cb.form_partition() (recommended)