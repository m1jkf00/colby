import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pytest

from colby import cb

# The fonts that ship with matplotlib, so the tests need no system fonts.
FONT_DIR = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")
FONTS = {"normal_font": os.path.join(FONT_DIR, "DejaVuSans.ttf"),
         "bold_font": os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"),
         "italic_font": os.path.join(FONT_DIR, "DejaVuSans-Oblique.ttf"),
         "bold_italic_font": os.path.join(FONT_DIR, "DejaVuSans-BoldOblique.ttf")}


@pytest.fixture
def make_exhibit():
    """Build Exhibits with the bundled fonts; every figure is closed after the test."""
    def make(layout=(1, 1), **kwargs):
        return cb.Exhibit(list(layout), **FONTS, **kwargs)
    yield make
    plt.close("all")
