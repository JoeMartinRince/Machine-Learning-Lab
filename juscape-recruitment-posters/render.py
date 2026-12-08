"""Render a recruitment poster HTML to a 1080x1350 PNG with headless Chrome.

Usage:  python render.py 01-holiday-consultants
Reads <folder>/poster.html, writes <folder>/poster.png
"""
import subprocess, os, sys, tempfile
from pathlib import Path

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
HERE = os.path.dirname(os.path.abspath(__file__))

for name in sys.argv[1:]:
    folder = os.path.join(HERE, name)
    page = Path(folder, "poster.html").as_uri()
    out = os.path.join(folder, "poster.png")
    for attempt in range(3):
        if os.path.exists(out):
            os.remove(out)
        args = [CHROME, "--headless=new", "--hide-scrollbars", "--allow-file-access-from-files",
                "--force-device-scale-factor=1", "--window-size=1080,1350", "--virtual-time-budget=8000",
                "--user-data-dir=%s" % os.path.join(tempfile.gettempdir(), "juscape_recruit_%d" % attempt),
                "--screenshot=" + out, page]
        try:
            subprocess.run(args, capture_output=True, timeout=120)
        except subprocess.TimeoutExpired:
            pass
        if os.path.exists(out) and os.path.getsize(out) > 20000:
            break
    print(name, os.path.getsize(out) if os.path.exists(out) else "MISSING", flush=True)
