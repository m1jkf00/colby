# The purpose of this file has been taken over by sample_exhibits.py, so please refer to that script instead.

import sys
import os
import matplotlib
from colby import cb

### The following variables should be set according to individual users' file organization
# Any .otf or .ttf files will do. These examples use TeX Gyre Heros, a free Helvetica clone (https://ctan.org/pkg/tex-gyre-heros).
# If its files are not in font_folder, the DejaVu Sans fonts that ship with matplotlib are used instead.
font_folder = "."
normal_font_path = os.path.join(font_folder, "texgyreheros.gyreheros-regular.otf")
bold_font_path = os.path.join(font_folder, "texgyreheros.gyreheros-bold.otf")
italic_font_path = os.path.join(font_folder, "texgyreheros.gyreheros-italic.otf")
bold_italic_font_path = os.path.join(font_folder, "texgyreheros.gyreheros-bolditalic.otf")
if not os.path.exists(normal_font_path):
    dejavu_folder = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")
    normal_font_path = os.path.join(dejavu_folder, "DejaVuSans.ttf")
    bold_font_path = os.path.join(dejavu_folder, "DejaVuSans-Bold.ttf")
    italic_font_path = os.path.join(dejavu_folder, "DejaVuSans-Oblique.ttf")
    bold_italic_font_path = os.path.join(dejavu_folder, "DejaVuSans-BoldOblique.ttf")

exhibit = cb.Exhibit([3,2], normal_font = normal_font_path, bold_font = bold_font_path, 
                     italic_font = italic_font_path, bold_italic_font = bold_italic_font_path)
exhibit.add_panel_nonts(1, 0, 0)
exhibit.plot_panel_cs_pie(1, [.25, .5, .75, 1], ["red", "green", "blue", "orange"], label_list = ["Red", "Green", "Blue", "Orange"], auto_pct = '%1.1f%%', radius = .7)
exhibit.add_panel_text(1, .05, .9, "Title", scale = "fixed")
exhibit.save_exhibit("pie_chart.pdf")