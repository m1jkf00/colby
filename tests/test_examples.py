import os
import shutil
import subprocess
import sys

import pypdf

EXAMPLES = os.path.join(os.path.dirname(__file__), os.pardir, "examples")


def test_sample_exhibits_runs_without_warnings(tmp_path):
    # Run in an empty folder: without the TeX Gyre Heros files there, the example falls back to matplotlib's DejaVu fonts.
    shutil.copy(os.path.join(EXAMPLES, "sample_exhibits.py"), tmp_path)
    result = subprocess.run([sys.executable, "-W", "error::Warning:colby.cb", "sample_exhibits.py"],
                            cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert "Warning" not in result.stderr
    assert len(pypdf.PdfReader(str(tmp_path / "sample_exhibits.pdf")).pages) == 5
