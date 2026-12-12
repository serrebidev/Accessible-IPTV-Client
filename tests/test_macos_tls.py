import subprocess
import sys
from pathlib import Path
from textwrap import dedent

import pytest


@pytest.mark.skipif(sys.platform != "darwin", reason="macOS system certificate store")
def test_macos_launcher_enables_system_trust_before_gui_startup():
    startup = dedent("""
        import runpy
        import ssl
        import sys

        # Stop just before the GUI loads. Run in a separate process because the
        # launcher changes the default SSL context for the entire application.
        sys.modules['wx'] = None
        try:
            runpy.run_path('main.py', run_name='__main__')
        except ModuleNotFoundError as error:
            assert error.name == 'wx', error

        import truststore
        context = ssl.create_default_context()
        assert isinstance(context, truststore.SSLContext)
        assert context.verify_mode == ssl.CERT_REQUIRED
        assert context.check_hostname
    """)
    subprocess.run([sys.executable, "-c", startup], cwd=Path(__file__).resolve().parents[1],
                   check=True, timeout=30)
