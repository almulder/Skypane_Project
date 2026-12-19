# EchoMuse add-on package (Skypane Voice, a29)

Skypane Voice downloads EchoMuse (the Echo Dot add-on) only when the owner turns on **Echo Dot support**. This
folder builds that download from EchoMuse's own published image, pinned by digest, on the same Python base as Voice.

- `.github/workflows/addon-echomuse.yml`: build (no secrets, read-only), release (a **draft**, needs approval in the
  `addons` environment), pages (checks the signature, then updates the feed). Run by hand: Actions, "Add-on:
  EchoMuse", Run workflow.
- Signing happens offline on Albert's PC: `skypane-ai/tools/sign_addon.py addon-echomuse-<version>` checks the
  draft, signs `manifest.json` (Ed25519) and publishes the release. The private key never touches GitHub.
- Feed: `https://almulder.github.io/Skypane_Project/addons/echomuse/manifest.json` (gh-pages `addons/echomuse/`).
  Release tags: `addon-echomuse-<version>`, like `addon-echomuse-2.27.1-s1`. Published assets are never deleted
  (Voice pins the first one).

| File | What |
|---|---|
| `echomuse_build.py` | bundles the wizard's USB library (`adb/`, SHA-256 checked) and writes `csp.json` |
| `tool.py` | the build and release checks (byte code, fit facts, licences, pack, members, signature) |
| `adb/`, `NOTICE.md` | the three ya-webadb bundles and their notices (MIT) |
| `base-image.txt` | Voice's `runtime-core` base image digest (the build runs on it) |
| `addon-keys.json` | the public signing key(s): `{"<key_id>": "<base64 Ed25519 public key>"}`; empty until Albert makes the key |
| `models.json` | redistribution decisions for EchoMuse's model files; the licence step fails without one |
