"""The EchoMuse add-on package's build and release checks (used by .github/workflows/addon-echomuse.yml).

Stdlib only, except `members` (zstandard) and `verify` (cryptography). Every rule here matches what Skypane Voice
checks again on its side (app/addons.py, app/addon_store.py, app/addon_trust.py), so a package that passes here
installs there, and one that doesn't never reaches a release.

    tool.py pyc-check TREE...                       every .py has an unchecked-hash .pyc that matches it
    tool.py loaded-check                            (run inside the import gate) every loaded module had its .pyc
    tool.py facts SITE --python "Python 3.12.13"    abi/glibc/python/arch as JSON (fails on a non-cp312 wheel)
    tool.py licences SITE APP --models models.json --out THIRD_PARTY.md
    tool.py pack-tar PKG OUT.tar --version V --upstream vX --mtime EPOCH
    tool.py manifest ARCHIVE --pkg PKG --facts F --version V --upstream vX --upstream-image I --base-image B --url U
    tool.py members ARCHIVE --manifest M            the release job's re-check (the same rules as Voice)
    tool.py verify MANIFEST --keys addon-keys.json  the Pages job's signature check
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
import tarfile
from pathlib import Path

NAME = "echomuse"
VERSION_RE = re.compile(r"^(\d{1,4})\.(\d{1,4})\.(\d{1,4})-s(\d{1,4})$")
MAX_FILES = 20_000
MAX_BYTES = 700_000_000
TOPS = {"app", "site-packages", "csp.json", "NOTICE.md", "LICENSE", "THIRD_PARTY.md", "package.json", "SOURCE.md"}
LABEL = b"skypane addon-manifest v1 "
MIN_VOICE = "0.3.0-dev.93"
API = 1
IMPORTS = "numpy, onnxruntime, scipy, sklearn, openwakeword, aiohttp, websockets, cryptography, bcrypt, zeroconf"
# licences that may be redistributed publicly (lower case, matched as words in the licence text)
ALLOWED = ("mit", "bsd", "apache", "psf", "python software foundation", "isc", "mpl", "mozilla public license",
           "lgpl", "hpnd", "unlicense", "zlib", "cc0", "0bsd")


def fail(msg: str) -> None:
    print(f"::error::{msg}")
    sys.exit(1)


def plain(name: str) -> bool:
    if "\x00" in name or name.startswith("/") or "\\" in name or len(name.encode("utf-8")) > 255:
        return False
    return all(p not in ("", ".", "..") for p in name.rstrip("/").split("/"))


def files_of(pkg: Path) -> list[Path]:
    """Every file of the package tree; refuses links, devices and odd names."""
    out = []
    for top, dirs, files in os.walk(pkg, followlinks=False):
        for n in dirs + files:
            p = Path(top) / n
            st = os.lstat(p)
            rel = p.relative_to(pkg).as_posix()
            if stat.S_ISLNK(st.st_mode):
                fail(f"a link in the package: {rel}")
            if not (stat.S_ISDIR(st.st_mode) or stat.S_ISREG(st.st_mode)):
                fail(f"not a file or folder: {rel}")
            if st.st_mode & (stat.S_ISUID | stat.S_ISGID):
                fail(f"setuid/setgid bit: {rel}")
            if not plain("echomuse/" + rel):
                fail(f"a name Voice won't accept: {rel!r}")
            if stat.S_ISREG(st.st_mode):
                out.append(p)
    return sorted(out, key=lambda p: p.relative_to(pkg).as_posix())


def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


# ---- byte code
def cmd_pyc_check(a: argparse.Namespace) -> None:
    from importlib.util import cache_from_source, source_hash
    bad, n = [], 0
    for tree in a.trees:
        for p in Path(tree).rglob("*.py"):
            n += 1
            pyc = Path(cache_from_source(str(p)))
            try:
                head = pyc.read_bytes()[:16]
            except OSError:
                bad.append(f"{p} (no .pyc)")
                continue
            flags = int.from_bytes(head[4:8], "little")
            if flags != 0b01:
                bad.append(f"{p} (not unchecked-hash: flags {flags})")
            elif head[8:16] != source_hash(p.read_bytes()):
                bad.append(f"{p} (.pyc doesn't match)")
    if bad:
        fail(f"{len(bad)} of {n} modules have no valid unchecked-hash .pyc, first: {bad[:5]}")
    print(f"pyc-check: {n} modules, every one with its unchecked-hash .pyc")


def cmd_loaded_check(a: argparse.Namespace) -> None:
    """Imports the gate's modules, then checks every loaded source module came with its .pyc."""
    import importlib
    for m in IMPORTS.split(", "):
        importlib.import_module(m)
    missing = []
    for name, mod in list(sys.modules.items()):
        f = getattr(mod, "__file__", None) or ""
        cached = getattr(mod, "__cached__", None)
        if f.endswith(".py") and (not cached or not os.path.exists(cached)):
            missing.append(name)
    if missing:
        fail(f"compiled from source at import (no .pyc): {missing[:10]}")
    print(f"loaded-check: {len(sys.modules)} modules, none compiled from source")


# ---- fit facts
def cmd_facts(a: argparse.Namespace) -> None:
    m = re.fullmatch(r"Python (3\.12\.\d+)", a.python.strip())
    if not m:
        fail(f"the upstream image's Python isn't 3.12: {a.python!r}")
    site = Path(a.site)
    for wheel in site.glob("*.dist-info/WHEEL"):
        for line in wheel.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("Tag:"):
                tag = line.split(":", 1)[1].strip()
                py, abi, _ = tag.split("-", 2)
                if not (py == "cp312" or abi == "abi3" or py.startswith("py3") or py.startswith("py2.py3")):
                    fail(f"{wheel.parent.name} is built for {tag}, not cp312/abi3/py3")
    high = (2, 0)
    for so in site.rglob("*.so*"):
        if not so.is_file() or so.is_symlink():
            continue
        r = subprocess.run(["objdump", "-T", str(so)], capture_output=True, text=True)
        for v in re.findall(r"GLIBC_(\d+)\.(\d+)", r.stdout):
            high = max(high, (int(v[0]), int(v[1])))
    facts = {"abi": "cp312", "python": m.group(1), "glibc": f"{high[0]}.{high[1]}", "arch": os.uname().machine}
    Path(a.out).write_text(json.dumps(facts), encoding="utf-8")
    print(json.dumps(facts))


# ---- licences
def _licence_of(dist: Path) -> str:
    meta = (dist / "METADATA").read_text(encoding="utf-8", errors="replace") if (dist / "METADATA").exists() else ""
    head = meta.split("\n\n", 1)[0]
    found = []
    for line in head.splitlines():
        if line.startswith("License-Expression:"):
            found.append(line.split(":", 1)[1].strip())
        elif line.startswith("Classifier: License ::"):
            found.append(line.split("::")[-1].strip())
        elif line.startswith("License:") and len(line) < 120:
            found.append(line.split(":", 1)[1].strip())
    if not found:
        for lic in list(dist.glob("LICEN[CS]E*")) + list(dist.glob("licenses/*")):
            if lic.is_file():
                found.append(lic.read_text(encoding="utf-8", errors="replace")[:300].replace("\n", " "))
                break
    return "; ".join(dict.fromkeys(x for x in found if x)) or "UNKNOWN"


def _ok(text: str) -> bool:
    low = text.lower()
    return any(re.search(rf"\b{re.escape(w)}\b", low) for w in ALLOWED) and "non-commercial" not in low \
        and "noncommercial" not in low


def cmd_licences(a: argparse.Namespace) -> None:
    site, app = Path(a.site), Path(a.app)
    rows, bad = [], []
    for dist in sorted(site.glob("*.dist-info")):
        lic = _licence_of(dist)
        rows.append((dist.name.removesuffix(".dist-info"), lic))
        if not _ok(lic):
            bad.append(f"{dist.name}: {lic[:80]}")
    try:
        models = json.loads(Path(a.models).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        models = {}
    model_rows = []
    for p in sorted((app / "models").rglob("*")) if (app / "models").is_dir() else []:
        if not p.is_file():
            continue
        rel = p.relative_to(app).as_posix()
        info = models.get(rel) or next((v for k, v in models.items() if k.endswith("/*") and rel.startswith(k[:-1])),
                                       None)
        if not isinstance(info, dict) or info.get("redistribute") is not True:
            bad.append(f"{rel}: no redistribution decision in models.json")
            continue
        model_rows.append((rel, info.get("source", ""), info.get("licence", "")))
    out = ["# Third-party software in this EchoMuse package", "",
           "EchoMuse itself is MIT (see LICENSE and NOTICE.md). Every distribution's own licence files are kept in",
           "site-packages/*.dist-info. Wheels may bundle native libraries (for example OpenBLAS and libgfortran in",
           "numpy.libs and scipy.libs: BSD and GPL-3.0 with the GCC Runtime Library Exception); their notices are in",
           "those distributions' licence files.", "", "| Distribution | Licence |", "|---|---|"]
    out += [f"| {n} | {lic.replace('|', '/')[:200]} |" for n, lic in rows]
    out += ["", "## Model files", "", "| File | Source | Licence |", "|---|---|---|"]
    out += [f"| {r} | {s} | {lic} |" for r, s, lic in model_rows]
    Path(a.out).write_text("\n".join(out) + "\n", encoding="utf-8")
    if bad:
        fail("licences that aren't known to be redistributable (add a decision, never guess): " + "; ".join(bad[:15]))
    print(f"licences: {len(rows)} distributions and {len(model_rows)} model files listed")


# ---- packing
def cmd_pack_tar(a: argparse.Namespace) -> None:
    pkg = Path(a.pkg)
    if not VERSION_RE.match(a.version) or not re.fullmatch(r"v\d+\.\d+\.\d+", a.upstream):
        fail("bad version or upstream")
    for p in ("FILES.sha256", "package.json"):
        (pkg / p).unlink(missing_ok=True)
    (pkg / "package.json").write_text(json.dumps({"name": NAME, "version": a.version, "upstream": a.upstream,
                                                  "api": API}, sort_keys=True) + "\n", encoding="utf-8")
    files = files_of(pkg)
    lines, total = [], 0
    for p in files:
        rel = p.relative_to(pkg).as_posix()
        if rel.split("/", 1)[0] not in TOPS:
            fail(f"unexpected top-level entry: {rel}")
        mode = 0o755 if os.stat(p).st_mode & 0o111 else 0o644
        size = p.stat().st_size
        total += size
        lines.append(f"{sha_file(p)} {size} {mode:04o} {rel}")
    listing = ("\n".join(lines) + "\n").encode()
    (pkg / "FILES.sha256").write_bytes(listing)
    if len(files) + 1 > MAX_FILES or total + len(listing) > MAX_BYTES:
        fail(f"too big for Voice: {len(files) + 1} files, {total + len(listing)} bytes")
    mtime = int(a.mtime)

    def info(name: str, typ: bytes, mode: int, size: int = 0) -> tarfile.TarInfo:
        ti = tarfile.TarInfo(name)
        ti.type, ti.mode, ti.size, ti.mtime = typ, mode, size, mtime
        ti.uid = ti.gid = 0
        ti.uname = ti.gname = ""
        return ti
    entries = sorted(files + [pkg / "FILES.sha256"], key=lambda p: p.relative_to(pkg).as_posix())
    dirs = sorted({d.as_posix() for p in entries for d in p.relative_to(pkg).parents if d.as_posix() != "."} | {""})
    with tarfile.open(a.out, "w", format=tarfile.PAX_FORMAT) as tf:
        items = [(f"echomuse/{d}".rstrip("/"), None) for d in dirs] + \
                [(f"echomuse/{p.relative_to(pkg).as_posix()}", p) for p in entries]
        for name, p in sorted(items, key=lambda x: x[0]):
            if p is None:
                tf.addfile(info(name, tarfile.DIRTYPE, 0o755))
            else:
                mode = 0o755 if os.stat(p).st_mode & 0o111 else 0o644
                with open(p, "rb") as f:
                    tf.addfile(info(name, tarfile.REGTYPE, mode, p.stat().st_size), f)
    print(f"pack-tar: {len(entries)} files, {total + len(listing)} bytes, FILES.sha256 {hashlib.sha256(listing).hexdigest()}")


def cmd_manifest(a: argparse.Namespace) -> None:
    pkg, arch = Path(a.pkg), Path(a.archive)
    facts = json.loads(Path(a.facts).read_text(encoding="utf-8"))
    files = files_of(pkg)
    m = {"format": 1, "name": NAME, "version": a.version, "upstream": a.upstream, "upstream_image": a.upstream_image,
         "url": a.url, "size": arch.stat().st_size, "sha256": sha_file(arch),
         "files_sha256": sha_file(pkg / "FILES.sha256"), "unpacked": sum(p.stat().st_size for p in files),
         "files": len(files), "arch": facts["arch"], "python": facts["python"], "abi": facts["abi"],
         "glibc": facts["glibc"], "base_image": a.base_image, "api": API, "min_voice": MIN_VOICE,
         "notes": a.notes[:300]}
    Path(a.out).write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(m, indent=2))


def cmd_members(a: argparse.Namespace) -> None:
    import zstandard
    m = json.loads(Path(a.manifest).read_text(encoding="utf-8"))
    arch = Path(a.archive)
    if arch.stat().st_size != m["size"] or sha_file(arch) != m["sha256"]:
        fail("the archive's size or sha256 isn't the manifest's")
    seen, listing, count, total = {}, b"", 0, 0
    with open(arch, "rb") as raw:
        reader = zstandard.ZstdDecompressor(max_window_size=2 ** 27).stream_reader(raw)
        with tarfile.open(fileobj=reader, mode="r|") as tf:
            for t in tf:
                if t.name in ("echomuse", "echomuse/") and t.isdir():
                    continue
                if not t.name.startswith("echomuse/") or not plain(t.name):
                    fail(f"bad member name {t.name!r}")
                if t.type not in (tarfile.REGTYPE, tarfile.AREGTYPE, tarfile.DIRTYPE):
                    fail(f"not a plain file or folder: {t.name}")
                if t.mode & 0o6000:
                    fail(f"setuid/setgid: {t.name}")
                if t.isdir():
                    continue
                count += 1
                total += t.size
                if count > MAX_FILES or total > MAX_BYTES:
                    fail("over Voice's limits")
                data = tf.extractfile(t).read() if t.size < 50_000_000 else None
                h = hashlib.sha256()
                if data is None:
                    f = tf.extractfile(t)
                    while chunk := f.read(1 << 20):
                        h.update(chunk)
                else:
                    h.update(data)
                rel = t.name[len("echomuse/"):]
                if rel == "FILES.sha256":
                    listing = data or b""
                else:
                    seen[rel] = (h.hexdigest(), t.size, f"{t.mode & 0o777:04o}")
    if hashlib.sha256(listing).hexdigest() != m["files_sha256"]:
        fail("FILES.sha256 isn't the one the manifest names")
    want = {}
    for line in listing.decode().splitlines():
        d, n, mode, rel = line.split(" ", 3)
        want[rel] = (d, int(n), mode)
    if want != seen:
        fail(f"FILES.sha256 doesn't list exactly the archive's files ({len(want)} listed, {len(seen)} in it)")
    if count != m["files"] or total != m["unpacked"]:
        fail("files/unpacked in the manifest aren't the archive's")
    print(f"members: {count} files, {total} bytes, every one listed and matching; sha256 {m['sha256']}")


def cmd_verify(a: argparse.Namespace) -> None:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    m = json.loads(Path(a.manifest).read_text(encoding="utf-8"))
    keys = json.loads(Path(a.keys).read_text(encoding="utf-8"))
    if not keys:
        fail("addons/echomuse/addon-keys.json has no public key yet (tools/make_addon_key.py prints it)")
    if m.get("format") != 1 or m.get("name") != NAME or not VERSION_RE.match(str(m.get("version"))):
        fail("not an EchoMuse manifest")
    if a.version and m["version"] != a.version:
        fail(f"the manifest is for {m['version']}, not {a.version}")
    kid = m.get("key_id")
    if kid not in keys:
        fail(f"signed with an unknown key: {kid}")
    body = {k: v for k, v in m.items() if k != "sig"}
    data = LABEL + NAME.encode() + b"\n" + json.dumps(body, sort_keys=True, separators=(",", ":"),
                                                     ensure_ascii=False).encode("utf-8")
    try:
        Ed25519PublicKey.from_public_bytes(base64.b64decode(keys[kid])).verify(base64.b64decode(m["sig"]), data)
    except Exception:  # noqa: BLE001
        fail("the manifest's signature doesn't match")
    exp = dt.date.fromisoformat(m["expires"])
    if exp < dt.date.today():
        fail(f"the manifest expired on {exp}; re-sign it (tools/sign_addon.py --refresh)")
    print(f"verify: {m['version']} signed by {kid}, expires {exp}")
    gh_out = os.environ.get("GITHUB_OUTPUT")
    if gh_out:
        with open(gh_out, "a", encoding="utf-8") as f:
            f.write(f"url={m['url']}\nsize={m['size']}\nversion={m['version']}\nexpires={m['expires']}\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pyc-check")
    p.add_argument("trees", nargs="+")
    sub.add_parser("loaded-check")
    p = sub.add_parser("facts")
    p.add_argument("site")
    p.add_argument("--python", required=True)
    p.add_argument("--out", required=True)
    p = sub.add_parser("licences")
    p.add_argument("site")
    p.add_argument("app")
    p.add_argument("--models", required=True)
    p.add_argument("--out", required=True)
    p = sub.add_parser("pack-tar")
    p.add_argument("pkg")
    p.add_argument("out")
    for k in ("--version", "--upstream", "--mtime"):
        p.add_argument(k, required=True)
    p = sub.add_parser("manifest")
    p.add_argument("archive")
    for k in ("--pkg", "--facts", "--version", "--upstream", "--upstream-image", "--base-image", "--url", "--out"):
        p.add_argument(k, required=True)
    p.add_argument("--notes", default="")
    p = sub.add_parser("members")
    p.add_argument("archive")
    p.add_argument("--manifest", required=True)
    p = sub.add_parser("verify")
    p.add_argument("manifest")
    p.add_argument("--keys", required=True)
    p.add_argument("--version", default="")
    a = ap.parse_args()
    {"pyc-check": cmd_pyc_check, "loaded-check": cmd_loaded_check, "facts": cmd_facts, "licences": cmd_licences,
     "pack-tar": cmd_pack_tar, "manifest": cmd_manifest, "members": cmd_members, "verify": cmd_verify}[a.cmd](a)


if __name__ == "__main__":
    main()
