#!/usr/bin/env python3
"""brand_tools.py contrast HEX HEX             contrast of two colours (WCAG)
brand_tools.py shot page.html out.png W H    picture of a page at the exact size, through Chrome"""
import os, pathlib, shutil, subprocess, sys, tempfile


def lum(h):
    h = h.lstrip("#")
    if len(h) != 6:
        sys.exit(f"not a six-digit colour: {h}")
    r, g, b = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))]
    return .2126 * r + .7152 * g + .0722 * b


def contrast(a, b):
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    r = (hi + .05) / (lo + .05)
    print(f"{r:.2f}  " + ("small and large text" if r >= 4.5 else "large text only" if r >= 3 else "not for text"))


def chrome():
    known = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", r"C:\Program Files\Google\Chrome\Application\chrome.exe"]
    for p in known + [shutil.which(n) for n in ("google-chrome", "chromium", "chrome")]:
        if p and os.path.exists(p):
            return p
    sys.exit("Google Chrome is needed for pictures of pages.")


def shot(page, out, w, h):
    out = os.path.abspath(out)
    tmp = tempfile.mkdtemp()
    try:
        new = os.path.join(tmp, "shot.png")
        subprocess.run([chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                        f"--user-data-dir={tmp}/profile", "--force-device-scale-factor=1", "--virtual-time-budget=8000",
                        f"--window-size={w},{h}", f"--screenshot={new}", pathlib.Path(page).resolve().as_uri()],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
        if not os.path.exists(new):
            sys.exit("Chrome made no picture.")
        shutil.move(new, out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(out)


a = sys.argv[1:]
if len(a) == 3 and a[0] == "contrast":
    contrast(*a[1:])
elif len(a) == 5 and a[0] == "shot":
    shot(*a[1:])
else:
    sys.exit(__doc__)
