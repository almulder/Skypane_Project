"""Point EchoMuse's setup wizard at the bundled USB library and record its pages' inline-script hashes.

Moved here from Skypane Voice's tools/echomuse_build.py (a29); the paths are arguments now:

    python echomuse_build.py --app PKG/app --vendor addons/echomuse/adb --csp PKG/csp.json

- Copies the three wizard bundles into <app>/static/vendor/adb/ after checking each one's SHA-256, and replaces the
  three esm.sh addresses in <app>/static/dashboard.js with them (fails unless it finds exactly those three, once
  each), so the wizard loads no outside code.
- Writes <csp> with the SHA-256 of every inline <script> in EchoMuse's two pages, so Voice's proxy can allow exactly
  those and nothing else.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

FILES = {
    "https://esm.sh/@yume-chan/adb-daemon-webusb@2.1.0?bundle&deps=@yume-chan/adb@2.1.0":
        ("adb-daemon-webusb.bundle.mjs", "7a2616fe4f2030127aa9a62cde28f8b8fb0479a08a576ce8819e6b0b06b90188"),
    "https://esm.sh/@yume-chan/adb@2.1.0?bundle":
        ("adb.bundle.mjs", "4a864809741d1734c89d93457077d7df1c029f8660b27629e126c8ba32e16337"),
    "https://esm.sh/@yume-chan/adb-credential-web@2.1.0?bundle&deps=@yume-chan/adb@2.1.0":
        ("adb-credential-web.bundle.mjs", "124ebd04291bc3f827acf3cd40bc73332fa0010fa662a60056e60496e4a08659"),
}


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", type=Path, required=True)
    ap.add_argument("--vendor", type=Path, required=True)
    ap.add_argument("--csp", type=Path, required=True)
    a = ap.parse_args(argv)
    dest = a.app / "static" / "vendor" / "adb"
    dest.mkdir(parents=True, exist_ok=True)
    js_path = a.app / "static" / "dashboard.js"
    js = js_path.read_text(encoding="utf-8")
    for url, (name, want) in FILES.items():
        got = hashlib.sha256((a.vendor / name).read_bytes()).hexdigest()
        if got != want:
            sys.exit(f"bundled {name} changed: {got}")
        shutil.copyfile(a.vendor / name, dest / name)
        n = js.count(url)
        if n != 1:
            sys.exit(f"expected the wizard to load {url} once, found {n}")
        js = js.replace(url, f"/static/vendor/adb/{name}")
    left = re.findall(r"https?://esm\.sh/[^\"'`]+", js)
    if left:
        sys.exit(f"other esm.sh addresses left: {left}")
    js_path.write_text(js, encoding="utf-8")
    hashes = []
    for page in ("dashboard.html", "index.html"):
        html = (a.app / "static" / page).read_text(encoding="utf-8")
        for body in re.findall(r"<script>(.*?)</script>", html, re.S):
            hashes.append("sha256-" + base64.b64encode(hashlib.sha256(body.encode("utf-8")).digest()).decode())
    if len(hashes) < 2:
        sys.exit("expected inline scripts in EchoMuse's pages")
    a.csp.write_text(json.dumps({"script_hashes": hashes}), encoding="utf-8")
    print(f"echomuse: wizard library bundled, {len(hashes)} inline scripts hashed")


if __name__ == "__main__":
    main()
