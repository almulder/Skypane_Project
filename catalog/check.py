"""Skypane's model list checks (used by .github/workflows/catalog-check.yml and catalog-pages.yml).

Stdlib only, except `verify` (cryptography). The rules match docs/PLAN-model-catalog.md section (a) "CI rules" in
Skypane Voice, and Voice checks the list again on its side (app/catalog.py, app/catalog_trust.py).

    check.py rules  catalog/models.json                       the schema and list rules (no network)
    check.py remote catalog/models.json [--changed-only BASE]  each file at its pinned revision: path, size, sha256
    check.py verify models.json --keys catalog/catalog-keys.json   signature (label "skypane-catalog v1"), then rules
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from typing import Any

LABEL = b"skypane-catalog v1\n"
MAX_BYTES = 1 << 20
MAX_RANK = 10
PINNED_LLAMA_BUILD = 12464  # Voice's llama.cpp (d3c3e242c); raise with Voice's own pin
PINNED_ENGINES = {"sherpa-onnx": (1, 12, 40)}
HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
ID = re.compile(r"^[a-z0-9._-]{1,100}$")
REPO = re.compile(r"^[A-Za-z0-9][\w.-]{0,95}/(?!\.{1,2}$)[\w.-]{1,96}$")
REQUIRE_KEYS = {"llama_build_min", "llama_arch", "tokenizer_pre", "voice_min", "capabilities", "engine", "device",
                "license_accept"}
CAPABILITIES = {"split-gguf", "override-tensor", "second-llama-server", "streaming-stt", "canary-config",
                "sense-voice-config", "whisper-cpu", "parakeet-cli", "onnx-external-data"}
FLAGS = {"fa": {"on", "off", "auto"}, "reasoning": {"on", "off"}, "reasoning_effort": {"none", "low", "medium", "high"},
         "ot": {"per_layer_token_embd=CPU", "exps=CPU"}, "load_mode": {"auto", "mmap"}}
STATUS = {"runs", "test", "needs-update", "needs-code", "needs-engine"}
SIDECAR_ONLY = ("moonshine-voice", "openvino", "arcangel", "sherpa-onnx (cuda", "sherpa-onnx-cuda")
TRUSTED_ORGS = {"ggml-org", "unsloth", "bartowski", "k2-fsa"}
GPU_MAX_VRAM = {"llm-gpu-low": 9, "llm-gpu-mid": 18, "llm-gpu-high": 24}
THINKING_ALWAYS = {"always", "cannot-off"}  # always-low (gpt-oss, low effort) thinks briefly: not counted
NON_THINKING = {None, "none", "off", "opt-in", "on-by-default"}  # Voice starts these with thinking off
TOOLS_ORDER = {"great": 3, "good": 2, "fair": 1}
TYPES: dict[str, tuple] = {
    "id": (str,), "name": (str,), "publisher": (str,), "released": (str,), "license": (str,), "repo": (str, type(None)),
    "revision": (str, type(None)), "quant": (str,), "engine": (str,), "files": (list,), "size_bytes": (int,),
    "arch": (str, type(None)), "tokenizer_pre": (str, type(None)), "block_count": (int, type(None)),
    "kv_bytes_per_token": (int, type(None)), "kv_swa_bytes": (int,), "expert_bytes": (int,), "ple_bytes": (int,),
    "active_params_b": (int, float, type(None)), "total_params_b": (int, float, type(None)), "moe": (bool,),
    "house": (str, type(None)), "tools": (str, type(None)), "quality": (str, type(None)), "languages": (str,),
    "speed_cpu": (str, type(None)), "speed_gpu": (str, type(None)), "thinking": (str, type(None)),
    "min_vram_gb": (int, float), "min_ram_gb": (int, float), "backends": (dict,), "requires": (dict,),
    "flags": (dict,), "ranks": (dict,), "variants": (list,), "hidden_by_default": (bool, type(None)),
    "legacy": (bool,), "verified": (bool,), "notes": (str,), "sources": (list,), "supersedes": (list,),
}


class Fail(Exception):
    pass


def canonical(obj: dict[str, Any]) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _version(v: str) -> tuple[int, ...] | None:
    m = re.match(r"^(\d+)\.(\d+)(?:\.(\d+))?", v or "")
    return tuple(int(x or 0) for x in m.groups()) if m else None


# ---------------------------------------------------------------- the rules (each a named check)

def check_file(where: str, f: Any) -> None:
    if not isinstance(f, dict):
        raise Fail(f"schema: {where}: a files item must be an object, never a string")
    if isinstance(f.get("size"), bool) or not isinstance(f.get("size"), int) or f["size"] <= 0:
        raise Fail(f"schema: {where}: size must be whole bytes")
    if f.get("sha256") is not None and not (isinstance(f["sha256"], str) and HEX64.match(f["sha256"])):
        raise Fail(f"schema: {where}: sha256 must be 64 hex")
    path, url = f.get("path"), f.get("url")
    if isinstance(path, str) and path:
        if path.startswith("/") or "\\" in path or ".." in path.split("/"):
            raise Fail(f"schema: {where}: unsafe path {path!r}")
    elif not (isinstance(url, str) and url.startswith("https://github.com/") and f.get("archive")):
        raise Fail(f"schema: {where}: a file is {{path, size, sha256}} or {{url, size, sha256, archive}}")


def check_entry(kind: str, e: Any, tiers: dict[str, Any]) -> None:
    if not isinstance(e, dict):
        raise Fail(f"schema: a {kind} entry must be an object")
    where = f"{kind} {e.get('id')}"
    for k, v in e.items():
        t = TYPES.get(k)
        if t is None:
            continue
        if isinstance(v, bool) and bool not in t:
            raise Fail(f"schema: {where}: {k} must not be true/false")
        if not isinstance(v, t):
            raise Fail(f"schema: {where}: {k} has the wrong type")
    if not isinstance(e.get("id"), str) or not ID.match(e["id"]) or ".." in e["id"]:
        raise Fail(f"schema: {where}: bad id")
    if e.get("repo") is not None and (not REPO.match(e["repo"]) or ".." in e["repo"]):
        raise Fail(f"schema: {where}: bad repo")
    if not str(e.get("license") or "").strip():
        raise Fail(f"license: {where}: no license")
    if not [s for s in e.get("sources") or [] if isinstance(s, str) and s.startswith("https://")]:
        raise Fail(f"sources: {where}: needs at least one source URL")
    files = e.get("files")
    if not isinstance(files, list) or (not files and e.get("ranks")):
        raise Fail(f"schema: {where}: no files")
    for f in files:
        check_file(where, f)
    for v in e.get("variants") or []:
        if not isinstance(v, dict):
            raise Fail(f"schema: {where}: a variant must be an object")
        for f in v.get("files") or []:
            check_file(f"{where} variant {v.get('quant')}", f)
        if v.get("repo") is not None and (not isinstance(v["repo"], str) or not REPO.match(v["repo"])):
            raise Fail(f"schema: {where}: bad variant repo")
    sup = e.get("supersedes") or []
    if len(sup) > 50 or not all(isinstance(x, str) and HEX64.match(x) for x in sup):
        raise Fail(f"schema: {where}: supersedes must be a list of up to 50 sha256 strings (64 hex)")
    own = {f.get("sha256") for f in files} | {f.get("sha256") for v in e.get("variants") or [] for f in v.get("files") or []}
    if set(sup) & own:
        raise Fail(f"schema: {where}: an entry can't supersede its own files")
    req = e.get("requires") or {}
    for k, v in req.items():
        if k not in REQUIRE_KEYS:
            raise Fail(f"requires: {where}: unknown key {k}")
        if k == "capabilities" and (not isinstance(v, list) or any(c not in CAPABILITIES for c in v)):
            raise Fail(f"requires: {where}: unknown capability in {v}")
    if req.get("license_accept") and (not e.get("hidden_by_default") or e.get("ranks")):
        raise Fail(f"license: {where}: a license accept needs hidden_by_default and no rank")
    for k, v in (e.get("flags") or {}).items():
        vals = v if isinstance(v, list) else [v]
        if k not in FLAGS or any(x not in FLAGS[k] for x in vals) or (k == "ot") != isinstance(v, list):
            raise Fail(f"flags: {where}: {k}={v!r} isn't in the closed set")
    for vendor, b in (e.get("backends") or {}).items():
        st = b.get("status") if isinstance(b, dict) else None
        if st not in STATUS:
            raise Fail(f"status: {where}: backend {vendor} has status {st!r}")
        if st == "runs":
            if int(req.get("llama_build_min") or 0) > PINNED_LLAMA_BUILD:
                raise Fail(f"status: {where}: 'runs' but needs llama.cpp build {req['llama_build_min']}")
            eng = str(req.get("engine") or "")
            m = re.match(r"^([a-z0-9.-]+)>=(.+)$", eng)
            if eng and (not m or m.group(1) not in PINNED_ENGINES
                        or (_version(m.group(2)) or (99,)) > PINNED_ENGINES[m.group(1)]):
                raise Fail(f"status: {where}: 'runs' but needs engine {eng}")
    ranks = e.get("ranks") or {}
    if ranks:
        if e.get("hidden_by_default"):
            raise Fail(f"ranked: {where}: hidden_by_default can't be ranked")
        if kind == "llm" and e.get("kv_bytes_per_token") is None:
            raise Fail(f"ranked: {where}: needs kv_bytes_per_token")
        hf = any(f.get("path") for f in files)
        if hf and not (isinstance(e.get("revision"), str) and HEX40.match(e["revision"])):
            raise Fail(f"ranked: {where}: Hugging Face files need a 40-hex revision")
        if any(not f.get("sha256") for f in files):
            raise Fail(f"ranked: {where}: every file needs a sha256")
        eng = str(e.get("engine") or "").lower()
        if any(s in eng for s in SIDECAR_ONLY) or "npu" in str(req.get("device") or ""):
            raise Fail(f"ranked: {where}: sidecar-only engine or NPU device can't be ranked")
        for key in ranks:
            base = key.split(":")[0]
            rule = tiers.get(base) if isinstance(tiers.get(base), dict) else {}
            if base.startswith("llm-cpu-") and e.get("active_params_b") is not None \
                    and e["active_params_b"] > float(rule.get("cpu_max_active_b") or 99):
                raise Fail(f"speed: {where}: {e['active_params_b']}B active is too slow for {key}")
            if base in GPU_MAX_VRAM and not e.get("moe") and float(e.get("min_vram_gb") or 0) > GPU_MAX_VRAM[base]:
                raise Fail(f"gpu-tier: {where}: dense, needs {e['min_vram_gb']} GiB, over {key}'s bound")


def check_ranks(kind: str, entries: list[dict[str, Any]], problems: list[str]) -> None:
    lists: dict[str, list[tuple[int, dict[str, Any]]]] = {}
    for e in entries:
        for key, n in (e.get("ranks") or {}).items():
            if isinstance(n, bool) or not isinstance(n, int) or n < 1:
                raise Fail(f"ranks: {kind} {e.get('id')}: rank {key} must be a whole number from 1")
            lists.setdefault(key, []).append((n, e))
    for key, ns in lists.items():
        if len(ns) > MAX_RANK:
            raise Fail(f"ranks: {key} has more than {MAX_RANK} entries")
        if sorted(n for n, _ in ns) != list(range(1, len(ns) + 1)):
            raise Fail(f"ranks: {key} must be numbered 1..{len(ns)} with no gaps or duplicates")
        # speed (the plan's "in llm-cpu-* lists" rule): on a processor a model that always thinks can't rank above a
        # non-thinking one with the same or better tools; card lists are ranked by hand and aren't checked here
        if not key.startswith("llm-cpu-"):
            continue
        for n, e in ns:
            if e.get("thinking") not in THINKING_ALWAYS:
                continue
            for m, o in ns:
                if m > n and o.get("thinking") in NON_THINKING \
                        and TOOLS_ORDER.get(o.get("tools") or "", 0) >= TOOLS_ORDER.get(e.get("tools") or "", 0):
                    problems.append(f"speed: {key}: {e['id']} always thinks and ranks above {o['id']} "
                                    "(same or better tools)")


def rules(m: Any) -> None:
    """Raises Fail with every problem found (one per line)."""
    problems = rule_problems(m)
    if problems:
        raise Fail("\n".join(problems))


def rule_problems(m: Any) -> list[str]:
    if not isinstance(m, dict) or m.get("format") != 2:
        return ["schema: not a format-2 list"]
    if len(canonical(m)) > MAX_BYTES:
        return ["schema: over 1 MB (Voice refuses it)"]
    for k in ("stt", "llm"):
        if not isinstance(m.get(k), list):
            return [f"schema: {k} must be a list"]
    problems: list[str] = []
    tiers = m.get("tiers") if isinstance(m.get("tiers"), dict) else {}
    ids = [e.get("id") for k in ("stt", "llm") for e in m[k] if isinstance(e, dict)]
    if len(ids) != len(set(ids)):
        problems.append("ids: duplicate ids")
    for k in ("stt", "llm"):
        for e in m[k]:
            try:
                check_entry(k, e, tiers)
            except Fail as err:
                problems.append(str(err))
        try:
            check_ranks(k, [e for e in m[k] if isinstance(e, dict)], problems)
        except Fail as err:
            problems.append(str(err))
    for w in m.get("withdrawn") or []:
        if not (isinstance(w, dict) and isinstance(w.get("id"), str) and HEX64.match(str(w.get("sha256")))):
            problems.append("withdrawn: each item is {id, sha256}")
    return problems


def verify(m: dict[str, Any], keys: dict[str, str]) -> None:
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    kid = m.get("key_id")
    if not isinstance(kid, str) or kid not in keys:
        raise Fail("signature: signed with a key that isn't in catalog-keys.json")
    if not isinstance(m.get("serial"), int) or m["serial"] < 1:
        raise Fail("signature: no serial")
    try:
        sig = base64.b64decode(m.get("sig") or "", validate=True)
        Ed25519PublicKey.from_public_bytes(base64.b64decode(keys[kid])).verify(
            sig, LABEL + canonical({k: v for k, v in m.items() if k != "sig"}))
    except (InvalidSignature, ValueError):
        raise Fail("signature: doesn't match") from None
    exp = m.get("expires")
    if not isinstance(exp, str) or dt.date.fromisoformat(exp) < dt.date.today():
        raise Fail("signature: the list is expired; sign it again")


# ---------------------------------------------------------------- remote: each file at its pinned revision

def _get(url: str, token: str | None = None) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": "skypane-catalog-check", "Accept": "application/json",
                                               **({"Authorization": f"Bearer {token}"} if token else {})})
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:  # noqa: S310 - fixed https hosts
                return json.loads(r.read(50 << 20))
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and i < 2:
                time.sleep(5 * (i + 1))
                continue
            raise
    return None


def remote(m: dict[str, Any], only: set[str] | None = None) -> list[str]:
    """Problems with files at their pinned revision ([] when all match): Hugging Face tree path/size/lfs sha256, and
    GitHub release asset size/digest."""
    token = os.environ.get("GITHUB_TOKEN")
    trees: dict[tuple[str, str], dict[str, dict]] = {}
    assets: dict[str, dict[str, dict]] = {}
    out = []

    def tree(repo: str, rev: str) -> dict[str, dict]:
        if (repo, rev) not in trees:
            rows, url = [], f"https://huggingface.co/api/models/{repo}/tree/{rev}?recursive=true"
            rows = _get(url) or []
            trees[(repo, rev)] = {r["path"]: r for r in rows if isinstance(r, dict) and "path" in r}
        return trees[(repo, rev)]

    def release(url: str) -> dict[str, Any] | None:
        mm = re.match(r"^https://github\.com/([^/]+/[^/]+)/releases/download/([^/]+)/([^/]+)$", url)
        if not mm:
            return None
        repo, tag, name = mm.groups()
        if f"{repo}|{tag}" not in assets:
            rel = _get(f"https://api.github.com/repos/{repo}/releases/tags/{tag}", token) or {}
            assets[f"{repo}|{tag}"] = {a["name"]: a for a in rel.get("assets") or []}
        return assets.get(f"{repo}|{tag}", {}).get(name)

    for kind in ("llm", "stt"):
        for e in m.get(kind) or []:
            if only is not None and e.get("id") not in only:
                continue
            sets = [(e.get("repo"), e.get("revision"), e.get("files") or [])]
            sets += [(v.get("repo"), v.get("revision"), v.get("files") or []) for v in e.get("variants") or []]
            for repo, rev, files in sets:
                for f in files:
                    if f.get("path"):
                        if not (repo and rev and HEX40.match(str(rev))):
                            continue  # unpinned (never ranked; Voice won't download it)
                        try:
                            got = tree(repo, rev).get(f["path"])
                        except urllib.error.HTTPError as err:
                            out.append(f"{e['id']}: {repo}@{rev[:8]} answered {err.code}")
                            break
                        if got is None:
                            out.append(f"{e['id']}: {f['path']} isn't in {repo} at {rev[:8]}")
                            continue
                        lfs = got.get("lfs") or {}
                        if int(lfs.get("size") or got.get("size") or 0) != f["size"]:
                            out.append(f"{e['id']}: {f['path']} size differs at {rev[:8]}")
                        if f.get("sha256") and lfs.get("oid") and lfs["oid"] != f["sha256"]:
                            out.append(f"{e['id']}: {f['path']} sha256 differs at {rev[:8]}")
                    elif f.get("url"):
                        a = release(f["url"])
                        if a is None:
                            out.append(f"{e['id']}: {f['url']} isn't a release asset")
                            continue
                        if a.get("size") != f["size"]:
                            out.append(f"{e['id']}: {f['url']} size differs")
                        dig = str(a.get("digest") or "")
                        if f.get("sha256") and dig.startswith("sha256:") and dig[7:] != f["sha256"]:
                            out.append(f"{e['id']}: {f['url']} digest differs (the asset was re-uploaded)")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("rules", "remote", "verify"):
        p = sub.add_parser(name)
        p.add_argument("file")
        if name == "verify":
            p.add_argument("--keys", required=True)
        if name == "remote":
            p.add_argument("--changed-only", default="", help="a base copy of the file: check only changed entries")
    a = ap.parse_args(argv)
    raw = open(a.file, "rb").read()
    if len(raw) > MAX_BYTES:
        print("::error::over 1 MB")
        return 1
    m = json.loads(raw)
    try:
        if a.cmd == "verify":
            keys = json.load(open(a.keys, encoding="utf-8"))
            if not isinstance(keys, dict) or not keys:
                raise Fail("signature: catalog-keys.json has no keys yet")
            verify(m, keys)
        rules(m)
        if a.cmd == "remote":
            only = None
            if a.changed_only:
                base = json.load(open(a.changed_only, encoding="utf-8"))
                old = {e["id"]: e for k in ("llm", "stt") for e in base.get(k) or [] if isinstance(e, dict)}
                only = {e["id"] for k in ("llm", "stt") for e in m[k] if old.get(e["id"]) != e}
            problems = remote(m, only)
            if problems:
                for p in problems:
                    print(f"::error::{p}")
                return 1
    except Fail as e:
        for line in str(e).splitlines():
            print(f"::error::{line}")
        return 1
    print(f"{a.cmd}: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
