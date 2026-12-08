"""Launch the CPU-only Microsoft Edge used by every README figure renderer.

Global context: both the dashboard walkthrough (`__main__.py`) and the summary
images (`overview.py`) render real HTML in the same browser so their fonts and
form controls match. Keeping the launch here avoids two copies of the Windows
install lookup and flags.
"""

import os
from pathlib import Path


def launch(playwright):
    """Return a launched Edge browser; use it as a context manager."""
    # Playwright's channel can also use per-user Edge. Check machine-wide Windows installs first.
    # https://playwright.dev/python/docs/browsers#google-chrome--microsoft-edge
    edge_paths = (Path(os.environ[key]) / "Microsoft/Edge/Application/msedge.exe"
                  for key in ("ProgramFiles(x86)", "ProgramFiles") if key in os.environ)
    edge = next((path for path in edge_paths if path.is_file()), None)
    # --disable-gpu keeps renders CPU-only and reproducible across machines.
    return playwright.chromium.launch(
        channel="msedge", executable_path=edge, args=["--disable-gpu", "--renderer-process-limit=1"],
    )
