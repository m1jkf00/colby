import matplotlib.pyplot as plt
import pandas as pd
import pypdf

from colby import cb


def build_ts_page(make_exhibit):
    exhibit = make_exhibit((1, 1))
    exhibit.add_exhibit_title("Quarterly series")
    exhibit.add_panel_ts("ts", ["2019-01-01", "2020-12-31"], 0, 0)
    ser = pd.Series(range(8), index=pd.date_range("2019-01-01", periods=8, freq="QE"))
    exhibit.plot_panel_ts_line("ts", ser)
    exhibit.plot_panel_ts_barstack("ts", [ser])
    exhibit.format_panel_numaxis("ts", num_range=[0, 10], tick_pos=range(0, 12, 2))
    exhibit.format_panel_ts_xaxis("ts", minor_pos=cb.gen_ts_tick_label_range("2019-01-01", "2020-12-31", "Q"),
                                  label_dates=cb.gen_ts_tick_label_range("2019-01-01", "2020-12-31", "Y"), label_fmt="%Y")
    return exhibit


def build_cs_page(make_exhibit):
    exhibit = make_exhibit((2, 1), orientation="landscape")
    exhibit.add_panel_nonts("bars", 0, 0)
    exhibit.plot_panel_cs_barstack("bars", [[1.5, -2.0, 3.0], [0.5, 1.0, -1.0]], face_color_list=["black", "dodgerblue"])
    exhibit.format_panel_numaxis("bars", num_range=[-4, 6], tick_pos=range(-4, 8, 2))
    exhibit.format_panel_cs_cataxis("bars", ["A", "B", "C"])
    exhibit.add_panel_table("table", 1, 0)
    grid = cb.form_partition(0, 1, 0, 1, 2, 2)
    exhibit.add_panel_text("table", grid["cols"][0], grid["rows"][1], "Cell")
    exhibit.add_panel_hline("table", grid["rows"][1])
    return exhibit


def test_two_page_packet(make_exhibit, tmp_path):
    pages = []
    for number, build in enumerate([build_ts_page, build_cs_page], start=1):
        page = tmp_path / f"page{number}.pdf"
        build(make_exhibit).save_exhibit(str(page))
        pages.append(str(page))
    packet = tmp_path / "packet.pdf"
    cb.concat_pdf(pages, str(packet))
    assert len(pypdf.PdfReader(str(packet)).pages) == 2


def test_close_releases_the_figure(make_exhibit, tmp_path):
    open_before = len(plt.get_fignums())
    exhibit = build_cs_page(make_exhibit)
    assert len(plt.get_fignums()) == open_before + 1
    exhibit.save_exhibit(str(tmp_path / "page.pdf"))
    exhibit.close()
    assert len(plt.get_fignums()) == open_before


def test_long_packet_keeps_no_figures_open(make_exhibit, tmp_path):
    # Without close(), every page stayed in memory and matplotlib warned after 20 figures.
    pages = []
    for number in range(25):
        exhibit = build_cs_page(make_exhibit)
        pages.append(str(tmp_path / f"page{number}.pdf"))
        exhibit.save_exhibit(pages[-1])
        exhibit.close()
    cb.concat_pdf(pages, str(tmp_path / "packet.pdf"))
    assert plt.get_fignums() == []
    assert len(pypdf.PdfReader(str(tmp_path / "packet.pdf")).pages) == 25
