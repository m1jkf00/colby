import subprocess
import sys


def test_import_does_not_load_pypdf2():
    # PyPDF2 is deprecated and warned "PyPDF2 is deprecated" every time cb was imported.
    code = "import sys; from colby import cb; print('PyPDF2' in sys.modules)"
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "False"
