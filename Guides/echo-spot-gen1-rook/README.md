# Echo Spot (1st gen, 2017, "rook") to Skypane Voice speaker

This guide covers every step from a stock Amazon Echo Spot (1st gen, 2017, codename rook) to a working Skypane
Voice speaker: the amonet unlock and TWRP, saving the Spot's identity (idme), flashing LineageOS 18.1 (the
maintainer's v0.3 or our own signed Skypane build), the Spot-specific tweaks (mute key, no-bars overlay), Skypane
Satellite and the panel, plus how to update, check and recover it. It follows what we did on a Spot in November
and December 2026. Sources are cited in short brackets, for example [rom-rook-install.md]. Bracketed sources named after
Skypane files are our internal notes, which are not published. Anything that could not
be confirmed from the sources is marked "(unconfirmed)".

[Back to the Guides index](../README.md)

Placeholders used below: `<SPOT_IP>` (the Spot's Wi-Fi address), `<SPOT_SERIAL>` (its serial number),
`<SPOT_WIFI_MAC>` / `<SPOT_BT_MAC>` (its own MAC addresses), `<DOWNLOADS>` (the PC folder where you keep
downloads), `<BACKUP_DIR>` (a private folder on your PC, outside any git repo, for device backups). Never write your real PINs,
Wi-Fi password, MQTT login or signing keys into any guide or repo.

Our ROM build: [release `echo-spot-rook-20261214`](https://github.com/almulder/Skypane_Project/releases/tag/echo-spot-rook-20261214)
(the zip and its sha256). How it is built: [`Speakers/echo-spot-gen1-rook/`](../../Speakers/echo-spot-gen1-rook/README.md).

---

## 1. What this device is

| Item | Value |
|---|---|
| Name | Amazon Echo Spot, 1st generation (2017) |
| Codename | `rook` (fastboot reports `product: ROOK`) [amonet fastbrick.ps1] |
| SoC | MediaTek MT8163 (shares the mt8163-common trees with the Echo Show 5 1st gen and Show 8 1st gen) [rom-rook-build.md] |
| Screen | Round, 480x480, about 2.5 inch [ECHO-SETTINGS.md] |
| CPU ABI | 32-bit only (armeabi-v7a): only 32-bit or universal APKs install [project notes] |
| Buttons | Three on top: Volume Down, Volume Up, Mute |
| Ports | Barrel power jack, 3.5 mm audio out, and a **hidden micro-USB data port** under an adhesive panel on the back between the power and audio jacks. That USB port carries no power [research/echo-spot-rook.md] |
| Mute light | None. No "gating" hardware mute driver. Skypane Satellite draws a red ring on screen instead [ECHO-SETTINGS.md] |

**How to identify it:** round screen with a camera above it, on a ball-shaped base. The **2024 Echo Spot**
(half-round screen, no camera) is a different device and is NOT covered: never use rook files on it.
Once in fastboot, `fastboot getvar product` must say `ROOK`.

---

## 2. What you need

### Hardware
1. The Echo Spot (2017) and **its own barrel power adapter**. The adapter must stay plugged in the whole
   time, because the micro-USB port does not power the Spot [research/echo-spot-rook.md].
2. A **micro-USB data cable** (many cheap cables only charge).
3. A small plastic pry tool or fingernail to lift the adhesive panel on the back that hides the micro-USB
   port. The panel is a small plastic cover on the back, between the power jack and the audio jack. A strip of
   glue holds it. Lift one edge with a small flat screwdriver or a plastic pry tool, then peel the panel off.
   The micro-USB port is behind it. Do not pry the case itself
   [research/echo-spot-rook.md, https://www.aftvnews.com/amazons-echo-spot-has-a-hidden-usb-port-concealed-behind-a-removable-panel/].
4. A Windows 10/11 PC. You need admin rights for the driver step only.
5. Not needed on a working Spot: test-point shorting or a teardown. The test point (TM18 near TP30, to GND)
   is only for **unbricking** a dead Spot. That route only works from Linux, and on most Spots it does not
   work at all (section 13) [research/echo-spot-rook.md, firebreak docs].

### PC software
1. **Android platform-tools** (adb + fastboot): `winget install Google.PlatformTools`, then open a new
   PowerShell window [Skypane setup kit guide]. amonet also ships its own `fastboot.exe` in `amonet\bin`.
2. **Google USB driver r13** (`usb_driver_r13-windows.zip`). Used for "Android Bootloader Interface"
   (USB ID `0BB4:0C01`) in fastboot and later "Android ADB Interface" [project notes].
   Official: https://developer.android.com/studio/run/win-usb
3. Optional alternative: the Kindle Fire USB driver (`kindle_fire_usb_driver.zip`); the unlock thread
   accepts either. We used Google's [research/echo-spot-rook.md].
4. An XDA forum account (the amonet download is an attachment on the unlock thread's first post).

### Files (versions and sha256)

| File | Version | Size (bytes) | sha256 | Where |
|---|---|---|---|---|
| `amonet-rook-v2.0.0.zip` (unlock kit) | 2.0.0 | 42,696,815 zipped, 150,504,658 unzipped | `be856ba4c880fc2b8664d326d7b9cbe8e2f74d2cc82718cc4aa6a895c0e2418f` (not on the thread; the firebreak project checks for the same value) | Only from the [XDA unlock thread](https://xdaforums.com/t/unlock-root-twrp-unbrick-amazon-echo-spot-2017-rook.4754878/), first post (needs an XDA login). We don't host it. |
| `lineage-18.1-20251108-UNOFFICIAL-rook.zip` (maintainer build) | rook v0.3, Build 3 | 474,757,106 | `2755428c124df88ffd3bc6a9c36db16bbe3b7e639883fd1092dc839ac5ae9d13` | [amazon-oss/releases, tag `lineage-18.1-rook-v0.3`](https://github.com/amazon-oss/releases/releases/tag/lineage-18.1-rook-v0.3) |
| `lineage-18.1-20261214-SKYPANE-rook-signed.zip` (**our build, the one we run now**) | 20261214, release-keys | 484,292,074 | `e01e8efb52c69faaa06af08e2cb6d41ad671784c5884769d906681ed9cabb72e` | [Skypane release `echo-spot-rook-20261214`](https://github.com/almulder/Skypane_Project/releases/tag/echo-spot-rook-20261214) |
| `usb_driver_r13-windows.zip` | r13 | 8,682,039 | `360b01d3dfb6c41621a3a64ae570dfac2c9a40cca1b5a1f136ae90d02f5e9e0b` | https://developer.android.com/studio/run/win-usb |
| `mtk-kpd.kl` (mute key layout) | 2026-11-29 | 211 | `7ffea4dca6322592641331abf0c0b11fa5852fd7564d03cb7ccd944695265708` | Built into our ROM; source copy in [`Speakers/echo-spot-gen1-rook/build/scripts/files/rook/`](../../Speakers/echo-spot-gen1-rook/build/scripts/files/rook/mtk-kpd.kl); also in the Skypane USB setup kit (not published yet) |
| `SkypaneNoBarsRook.apk` (no-bars overlay) | 1.0 | 8,538 | `93cd9916303b5131bbdde91169339718cbe27f951fe6151dcac66c8cc7f6e275` | Skypane USB setup kit (**not published yet**, so section 10.3 can't be done from this guide alone) |
| `SkypaneSatellite-0.7.1.apk` (current Satellite) | 0.7.1 (code 24) | 40,911,871 | `be433748c8910966655e175c2e6032a5e395c462f1c345bd65e2bd2ad42ee067` | Bundled in Skypane Voice 1.0; Voice installs it, and the USB setup kit installs the same copy |
| `freekiosk-v2.1.0-beta.4.apk` (used at first; later replaced by Satellite's own panel) | 2.1.0-beta.4 | 31,109,542 | `5bf429d1d6bc1fad49393b7cf3e2bdad18518b6ef7889073108b3a44d0e7f99e` | https://github.com/RushB-fr/freekiosk/releases |
| Setup kit scripts `1-...` to `5-...ps1`, `SkypaneSetup.psm1` | setup kit main | small | | Skypane USB setup kit (**not published yet**; use 11A) |

`FILES.json` next to this guide lists the public files above with their sources.

Note on the v0.3 checksum: the release page text says `ae89b552...855c`, but the real file hashes to
`2755428c...9d13`; the release text is stale [project notes; the hash script 2 used for v0.3 before 20261214].

**About the amonet package.** The unzipped amonet-rook-v2.0.0 folder has
`META-INF/com/google/android/update-binary` at its root, so the zip is also a TWRP-flashable "amonet
updater". That updater restores the GPT, writes `preloader.img` to eMMC boot0 (the same area that holds
idme), `lk.bin`, `tz.img`, `tee-payload.bin` (TEE1), `rook-kaeru.bin` (expdb) and `twrp.img` (recovery),
then wipes MISC [amonet update-binary]. We never flashed it in TWRP; the unlock ran only through
`fastbrick` (section 6). Keep the original zip byte-for-byte. **Never** make your own zip from the
unzipped folder (a wrong layout, or Windows line endings in `update-binary`, can leave a half-written
bootloader area). If you archive the folder, store it as `.7z` or `.tar` (and mark it binary in
`.gitattributes` if it goes into a private git repo), so it can never be mistaken for a flashable zip.

---

## 3. Rules that keep the Spot alive (read first)

1. **Never flash LK, Preloader, TZ or TEE1 yourself** (or anything raw to the bootloader area). Only
   amonet's own process writes them (and firebreak's, if you go back to stock, section 13). Doing it by
   hand risks a permanent brick
   [research/echo-spot-rook.md, Skypane setup kit guide]. This includes the amonet package: it
   contains preloader/LK/TZ/TEE images and an updater that writes them (see "About the amonet package"
   in section 2). Do not pick it in TWRP **Install** unless the unlock thread tells you to for that exact
   version and model.
2. Only use **rook** files. amonet for the Show 5 (checkers) or other models must never touch a Spot.
3. Before the unlock, keep the Spot **off Wi-Fi** on Amazon's software and turn off updates, so Amazon cannot
   push a Fire OS that blocks the exploit. The v1 guide needed Fire OS 5.5.6.9, 5.5.5.2 or 5.5.3.4; v2.0.0
   picks a payload per LK build, so it is more forgiving [research/echo-spot-rook.md].
4. A worn eMMC that has gone read-only cannot be unlocked; fastbrick detects it ("eMMC is in permanent
   read-only mode") and leaves the Spot untouched [amonet fastbrick.ps1].
5. Our signed zip writes only `system` and `boot`, the same as v0.3, never LK/preloader/TZ/TEE/recovery
   [rom-rook-install.md "Updater-script check"]. Before flashing any **new** build, repeat that check.
6. Never write a boot0 dump (section 7) back to the Spot. boot0 holds the preloader, not only idme.

---

## 4. Optional: full backup of the stock Spot (before unlocking)

The unlock thread recommends a full dump first with **mtkclient** or **SP Flash Tool**
[research/echo-spot-rook.md]. We did **not** do this (unconfirmed for the 2026-11-29 unlock; the TWRP
backup was confirmed skipped on 2026-12-14 [rom-rook-install.md]). If you want it, follow the thread; it
needs Linux/Python and is out of scope here.

---

## 5. Prepare the PC

1. Install platform-tools: `winget install Google.PlatformTools`. Close and reopen PowerShell. Check with
   `adb version`.
2. Unzip `usb_driver_r13-windows.zip` somewhere permanent (for example `<DOWNLOADS>\usb_driver_r13-windows\`).
3. Log in to XDA, open the rook unlock thread
   (https://xdaforums.com/t/unlock-root-twrp-unbrick-amazon-echo-spot-2017-rook.4754878/) and download
   `amonet-rook-v2.0.0.zip` from the first post (or newer, if the thread says so). **Keep the zip as
   downloaded** (see "About the amonet package" in section 2). Unzip a copy into a **new, empty** folder,
   for example `<DOWNLOADS>\amonet-rook-v2.0.0\`. It contains `META-INF\` (the TWRP updater: do not use
   it by hand), `amonet\fastbrick.bat`, `fastbrick.ps1`, `profile.ps1` and `bin\` (fastboot.exe,
   fastbrick.img, twrp.img, gpt-rook.bin, preloader.img, lk.bin, tz.img, ...).
4. Close anything else that uses adb (Android Studio, other adb windows): `adb kill-server`.

---

## 6. Unlock with amonet-rook v2.0.0 ("fastbrick") and get TWRP

This is how the unlock went on our Spot on 2026-11-29 [project notes, research/echo-spot-rook.md,
amonet fastbrick.ps1].

1. Unplug the Spot's power.
2. Peel back the small adhesive panel on the back and plug the micro-USB cable into the Spot and the PC.
3. In File Explorer open `<DOWNLOADS>\amonet-rook-v2.0.0\amonet` and double-click **fastbrick.bat**
   (no admin needed; admin is only for the driver in step 5). Or in PowerShell:
   `cd <DOWNLOADS>\amonet-rook-v2.0.0\amonet; powershell -ExecutionPolicy Bypass -File .\fastbrick.ps1`.
   It shows the amonet banner and waits ("Make sure device is in fastboot mode and connected!").
4. **Enter fastboot:** hold **Volume Down + Volume Up + Mute** (all three top buttons) and plug the barrel
   power back in. Keep holding until the fastboot screen appears.
5. **First time only, the driver.** Windows shows "Android" with a yellow mark in Device Manager (on our
   PC fastboot first failed with **error code 28**, no driver; it worked on the second try after the
   driver) [project notes]:
   1. Device Manager > right-click **Android** > Update driver > Browse my computer for drivers >
      Let me pick from a list of available drivers on my computer.
   2. If asked for a device type: **Show All Devices** > Next.
   3. **Have Disk... > Browse...** > open `usb_driver\android_winusb.inf` from the unzipped driver > OK.
   4. Pick **Android Bootloader Interface** > Next > answer **Yes** to the warning (untick "Show compatible
      hardware" if the entry is missing).
   5. Device Manager now shows Android Bootloader Interface without a mark. The USB ID is `0BB4:0C01`.
6. The script prints `Detected: ROOK - Echo Spot 1st Generation - 2017`, checks `unlock_status` (if already
   unlocked it says so and stops), reads `lk_build_desc` and picks the payload (`bin\fastbrick.img` is the rook
   default).
7. It asks `Run amonet-fastbrick to unlock the bootloader? (Type "YES" to continue)`. Type **YES** (capitals).
8. "Sending payload, this might take a few attempts..." then "Exploit most likely successful!" and
   "Please wait until the process finishes and DO NOT INTERRUPT IT." **Do not touch or unplug anything**
   for up to about 5 minutes. The Spot reboots by itself into **TWRP** (TWRP 3.7.0 on our Spot
   [project notes]).
9. If it says **Device mismatch**: wrong payload or wrong model; stop and re-read the thread.
10. In TWRP's first screen choose **Swipe to Allow Modifications**.

You are now in TWRP with no LineageOS yet. Next: section 7, path A.

Getting back into TWRP later: from Android, `adb reboot recovery` (works with USB debugging on).

If Android doesn't start: unplug the power, hold **Volume Up** only, and plug the power back in. That starts
TWRP. **Volume Down** only starts the unlock's own fastboot (the screen says HACKED FASTBOOT). Holding all three
buttons was for the locked Spot only. (Read from the unlock's bootloader source; not tried by us.)

---

## 7. Save the Spot's identity (idme) and back up

The idme area holds the factory serial and the Wi-Fi/Bluetooth MAC addresses. Our build reads the MAC
from idme at boot, so keep a copy off the device. On rook there is **no `idme` partition by name**; idme
lives in eMMC **boot0** [rom-rook-install.md]. Store the copy in `<BACKUP_DIR>\rook-<SPOT_SERIAL>\idme-save\`.
That folder must never be committed or uploaded (personal data).

**Never write the boot0 dump back** to the Spot. boot0 starts with the preloader; after the unlock it may
already hold amonet's preloader rather than Amazon's (unconfirmed which). The dump is a read-only record.

Pick the path that fits where you are:

### Path A: fresh from the unlock (in TWRP, no LineageOS yet)
In TWRP, `adb shell` is already root, so no `adb root` is needed:

```powershell
adb shell "dd if=/dev/block/mmcblk0boot0 of=/tmp/mmcblk0boot0.img"
adb pull /tmp/mmcblk0boot0.img <BACKUP_DIR>\rook-<SPOT_SERIAL>\idme-save\mmcblk0boot0.img
adb shell "ls /proc/idme"
```

If the last command lists files, TWRP exposes idme too (unconfirmed whether rook's TWRP does); save them:

```powershell
adb shell 'mkdir -p /tmp/idme-save; for f in /proc/idme/*; do cat $f > /tmp/idme-save/$(basename $f).txt; done'
adb pull /tmp/idme-save <BACKUP_DIR>\rook-<SPOT_SERIAL>\idme-save
```

Then go to section 8B (skip its step 3, you are already in TWRP).

### Path B: LineageOS (for example v0.3) already running
Needs USB debugging and Rooted debugging on (section 9 steps 2-4). This is what we did on 2026-12-14
while v0.3 was running [rom-rook-install.md]:

```powershell
adb root
adb shell 'mkdir -p /sdcard/idme-save; for f in /proc/idme/*; do cat $f > /sdcard/idme-save/$(basename $f).txt; done'
adb shell "dd if=/dev/block/mmcblk0boot0 of=/sdcard/idme-save/mmcblk0boot0.img"
adb pull /sdcard/idme-save <BACKUP_DIR>\rook-<SPOT_SERIAL>\idme-save
```

(The `dd` only reads; 1 MB.)

**TWRP backup (recommended on a Spot that already has data; we skipped it on 2026-12-14):** in TWRP
**Backup** > tick Boot, System, Data > swipe. Pull it to the PC **before** any Format Data, because Format
Data erases `/data/media` where TWRP keeps backups:

```powershell
adb pull /data/media/0/TWRP <BACKUP_DIR>\rook-<SPOT_SERIAL>\twrp
```

Check the pulled folder has `.win` files. Keep it private: it holds the Spot's data.

---

## 8. Flash LineageOS 18.1

There are two builds. We first ran the maintainer's **v0.3**, then switched to **our own signed build**.
For a new Spot, go to **8B** (our build) after section 7 unless you have a reason to use v0.3.

Why our build: v0.3 gives every Spot the same shared Broadcom placeholder Wi-Fi MAC `00:90:4c:1a:09:00` (the same on every v0.3 Spot, not any
one device's own address), so two
Spots on one network get rejected by the access point (`ASSOC-REJECT status_code=30`). Our build (upstream
HEAD, 2026-12-12) reads each Spot's real MAC from idme at boot (`amazon_init`), adds upstream camera / wake
on touch / brightness fixes, fixes a Wi-Fi HAL crash that made Android turn Wi-Fi off, and ships the mute
key layout. It is signed with **our own keys** (release-keys) [rom-rook-build.md, release notes].

### 8A. (History) Maintainer build v0.3, as done on 2026-11-29
1. Check the zip: `Get-FileHash .\lineage-18.1-20251108-UNOFFICIAL-rook.zip -Algorithm SHA256` must be
   `2755428c124df88ffd3bc6a9c36db16bbe3b7e639883fd1092dc839ac5ae9d13`.
2. In TWRP: **Wipe > Advanced Wipe**, tick **Data, System and Cache only**, swipe [ECHO-SETTINGS.md].
3. **Advanced > ADB Sideload** > swipe. On the PC: `adb sideload .\lineage-18.1-20251108-UNOFFICIAL-rook.zip`
   (the setup script `.\2-Install-LineageOS.ps1 -Model rook` installed v0.3 at the time; it now installs our build, 8B).
4. When TWRP says the script succeeded: **Reboot > System**; choose **Do Not Install** for the TWRP app.

Known v0.3 issues: SELinux permissive, flaky Bluetooth, no camera, mute acts as power, shared Wi-Fi MAC,
AOSP keyboard trouble with numbers, occasional flicker after power cycle [research/echo-spot-rook.md].

### 8B. Our build, first install (clean install: wipe Data)

Download `lineage-18.1-20261214-SKYPANE-rook-signed.zip` from the
[`echo-spot-rook-20261214` release](https://github.com/almulder/Skypane_Project/releases/tag/echo-spot-rook-20261214).
The setup kit's script `.\2-Install-LineageOS.ps1 -Model rook` (setup kit **not published yet**; use the manual steps below) downloads this release, checks its sha256 and
sideloads it; it asks you to confirm the wipe first.

Our zip is signed with different keys from the maintainer's, so the **first** install on a Spot that has
v0.3 (or anything else) must be a **clean install**: Data wiped. Installed over v0.3 without the wipe, Android
rejects the changed keys, so it is not expected to start (unconfirmed: we always wiped). Everything on the Spot is
erased [rom-rook-install.md].
The setup kit's way is **Wipe > Advanced Wipe** with **Data, System and Cache** ticked (nothing else), which keeps
the kit's general Echo rule ("never use Format Data"). That is how our second Spot went from v0.3 to this
build on 2026-12-19 [rom-rook-install.md]. Our first Spot used **Format Data** on 2026-12-14 (step 4
below) without problems; it also works, but is not needed.

1. Check the zip on the PC:
   ```powershell
   Get-FileHash .\lineage-18.1-20261214-SKYPANE-rook-signed.zip -Algorithm SHA256
   ```
   Must be `e01e8efb52c69faaa06af08e2cb6d41ad671784c5884769d906681ed9cabb72e`.
2. Spot on USB **and** barrel power. Do section 7 first (idme save; TWRP backup pulled to the PC if the Spot
   has data you want).
3. Get into TWRP: `adb reboot recovery` from Android. **Skip this if already in TWRP** (for example straight
   after the unlock).
4. TWRP: **Wipe > Advanced Wipe** > tick **Data**, **System** and **Cache** only > swipe. (What the first
   Spot did instead: **Wipe > Format Data** > type `yes`, then Advanced Wipe of **System** and **Cache**.)
5. Nothing else to wipe. Never tick anything else in Advanced Wipe.
6. TWRP: **Advanced > ADB Sideload** > swipe (or from the PC: `adb shell twrp sideload`). Then:
   ```powershell
   adb wait-for-sideload
   adb sideload .\lineage-18.1-20261214-SKYPANE-rook-signed.zip
   ```
   The PC may stop at "47%" or show "Total xfer: 1.00x": both normal. TWRP must end with no red errors
   (`script succeeded`).
7. **Reboot > System**. First boot takes a few minutes.

We did this on 2026-12-14 with the first build (20261212, Format Data), then 8C with the 20261214 build;
the second Spot went straight to 20261214 with the Advanced Wipe on 2026-12-19.

### 8C. Our build, updating over the top (keeps data)

Any later build signed with **the same keys** installs without a wipe [rom-rook-install.md "Second build"]:

```powershell
adb reboot recovery
adb wait-for-recovery
adb shell twrp sideload
adb wait-for-sideload
adb sideload .\lineage-18.1-20261214-SKYPANE-rook-signed.zip
adb wait-for-recovery
adb shell "grep -E 'script succeeded|Updater process ended with RC=0' /tmp/recovery.log"
adb reboot
```

Data, Satellite and its MuteKeyService setting are kept. After an update, check the no-bars overlay is still
there (section 10.3): the update replaces `/system` (rook's vendor lives inside system), so files pushed by
hand into `/vendor` may be gone. On this build `adb remount` may put pushed files in an overlayfs kept under
`/data` (the 2026-12-14 check mentions "no remount overlay left"), which Format Data also erases. So the
no-bars overlay was most likely lost at the 2026-12-14 clean install (unconfirmed; check 10.3). The mute key
file is now part of the ROM, so it survives.

### Our signing keys
Our build only updates over the top while we sign with the same keys. The keys are kept offline and are never
in git or a release [rom-rook-build.md]. **Losing them would mean a clean install (Data wiped) on every Spot for the next build.**
The build scripts (`sync.sh`, `build.sh`, `sign.sh`, `make-keys.sh`) and the pinned source manifest
`rook-pinned-20261212.xml` are public in
[`Speakers/echo-spot-gen1-rook/build/`](../../Speakers/echo-spot-gen1-rook/README.md); a build of your own would be
signed with your own keys, so it needs a clean install (Data wiped) the first time too.

---

## 9. First boot settings

1. Setup wizard: language, **Wi-Fi** (join your network), skip everything else. **Do not add any account**
   (Google or other): the panel app cannot become device owner with an account present [ECHO-SETTINGS.md].
2. Settings > About tablet > tap **Build number** 7 times.
3. Settings > System > Advanced > **Developer options**: turn on **USB debugging** and **Rooted debugging**.
   For Voice's Wi-Fi setup also use **Wireless debugging** (section 11).
4. With USB connected, accept **Allow USB debugging?** with **Always allow from this computer**.
5. Give the Spot a fixed IP in the router (DHCP reservation). Note: with our build the Spot has its real MAC,
   so it gets a **new** DHCP lease compared to v0.3 (ours did) [rom-rook-install.md].
6. Check: `adb shell getprop ro.product.device` = `rook`; `adb shell getprop ro.build.tags` = `release-keys`.

---

## 10. Spot-specific tweaks

Order: do 10.1 and 10.3 now. 10.2 needs Satellite installed (section 11); Skypane Voice 1.0 or newer does it for you
when it installs Satellite, so 10.2 is only a fallback.

### 10.1 Mute key layout
The mute button reports `KEY_POWER` (scancode 116). Our key layout maps it to **F12**, which Skypane
Satellite's MuteKeyService listens for [mtk-kpd.kl]:

```
key 114   VOLUME_DOWN
key 116   F12
key 138   HELP
```

(The `138 HELP` line comes with the file; no source says which button, if any, sends 138.)

- Our 20261214 build ships it as `/vendor/usr/keylayout/mtk-kpd.kl`; nothing to do [rom-rook-build.md].
- On v0.3 it had to be pushed by hand or with setup script `4-Setup-MuteButton.ps1` (adb root, remount,
  push to `/vendor/usr/keylayout/mtk-kpd.kl`, chmod 644, label `vendor_keylayout_file`, reboot).
- Check: `adb shell "dumpsys input | grep -A12 ': mtk-kpd' | grep -m1 KeyLayoutFile"` shows
  `/vendor/usr/keylayout/mtk-kpd.kl`.
- After this the mute button **no longer turns the screen off / acts as Power**. Without Satellite's
  MuteKeyService on, it does nothing.

### 10.2 MuteKeyService accessibility command (after section 11)
The ROM cannot turn this on (it lives in data). After a clean install and after Satellite is installed
[rom-rook-install.md]:

```powershell
adb shell settings put secure enabled_accessibility_services com.skypane.satellite/com.example.ava.accessibility.MuteKeyService
adb shell settings put secure accessibility_enabled 1
```

(If other accessibility services are already listed, append ours with `:` instead of replacing; script 4
does that.) Then wait a few seconds, `adb shell sync`, and only then reboot: an immediate reboot once lost
the setting. Force-stopping Satellite also clears it, and Android can drop it when Satellite is updated
[ECHO-SETTINGS.md, echoshow.py]. Check:
`adb shell "dumpsys accessibility | grep -m1 'Bound services'"` should mention the mute service.
Test with a **real** button press: `input keyevent F12` does not reach the service.

**Skypane Voice 1.0 or newer does this for you** on a Spot: when it adds the Spot, and on every Update or
Reinstall in the Spot's settings (Firmware), it runs a **Mute button** step. It only turns on MuteKeyService
(keeping any other accessibility services), then checks that Android bound it. No Rooted debugging and no
restart are needed, because our 20261214 ROM already has the key layout (10.1) [echoshow.py]. If that step
says it was skipped (for example "Android didn't turn the mute button's service on"), open the Spot's
settings in Voice > Firmware > **Reinstall**, or run the command above yourself. Older Voice versions did
not run this step on a Spot.

### 10.3 No-bars overlay (status and navigation bars removed)
The round screen cuts off Android's bars, and FreeKiosk's immersive mode left them stuck. Our static overlay
`SkypaneNoBarsRook.apk` (package `com.skypane.overlay.nobars.rook`, target `android`, static, priority 99)
sets `config_showNavigationBar=false` and every bar height to 0px [no-bars-overlay source].

The overlay APK is in the Skypane USB setup kit, which is **not published yet**, so you can't do this
step from this guide alone.

Install (setup script 4 does the same):
```powershell
adb root
adb remount
adb push SkypaneNoBarsRook.apk /vendor/overlay/SkypaneNoBarsRook.apk
adb shell "chmod 644 /vendor/overlay/SkypaneNoBarsRook.apk; chcon u:object_r:vendor_overlay_file:s0 /vendor/overlay/SkypaneNoBarsRook.apk"
adb reboot
```
If `adb remount` asks for a reboot to disable verity: `adb reboot`, then `adb root` and `adb remount`
again, then continue with the push. Undo: `adb root`, `adb remount`,
`adb shell rm /vendor/overlay/SkypaneNoBarsRook.apk`, reboot; from TWRP if SystemUI breaks.
Check: `adb shell ls -l /vendor/overlay/` and `adb shell cmd overlay list android | grep nobars`.

Not in our ROM yet (unconfirmed whether a future build adds it). After a ROM update, re-check and re-push.

---

## 11. Skypane Satellite and the panel

Two ways. Our Spot was first set up by USB with the setup kit (2026-11-29), later managed by Voice.

### 11A. From Skypane Voice over Wi-Fi (current way)
1. On the Spot: Developer options > **Wireless debugging** on > **Pair device with pairing code**.
2. In Skypane Voice: Speakers > Add a speaker > **Echo Show or Echo Spot (LineageOS)**. Type the pairing
   code (6 digits) and IP:port shown on the Spot. Voice pairs, reads the model (`rook` = Echo Spot), and
   installs Skypane Satellite (bundled 0.7.1 as of Voice 1.0), grants the mic, overlay, settings and
   no-battery-saving, turns the lock screen off, turns on the mute button (the **Mute button** step, see
   10.2), and optionally sets up the panel (Satellite's built-in Skypane panel, the default since 0.6.0, or
   FreeKiosk) with your PIN, page, panel id and MQTT [echoshow.py, project notes].
   **New IP address:** our ROM gives the Spot its own MAC address, so your router gives it a new IP address
   (Voice reminds you of this under the pairing fields). Find the new IP (Wireless debugging shows it, or
   look in your router) and type that before you pair.
3. Leave "Turn Wireless debugging off when done" ticked unless you'll do more adb work.
4. Then, over USB or `adb connect <SPOT_IP>:<port>`: push the no-bars overlay (10.3, needs the unpublished
   setup kit) if you have not already. Voice does not do that on a Spot. With Voice 1.0 or newer you don't
   need the MuteKeyService command (10.2) unless the **Mute button** step was skipped.

**Updating Satellite later:** when Voice brings a newer Satellite than the Spot runs, the Spot's row on the
Speakers page shows **Update**. Turn on **Wireless debugging** on the Spot first, then open its settings in
Voice > Firmware > **Update** (the button says **Reinstall** when it already has the version that came with
Voice). A Spot on Satellite 0.7.0 that dropped off and reconnected about every minute is fixed by Voice 1.0
by itself; Update to 0.7.1 as well [echoshow.py].

### 11B. By USB with the setup kit (as on 2026-11-29)
The setup kit is **not published yet**, so use 11A. This is how our Spot was first set up.

In the setup kit's `setup` folder (PowerShell: `Set-ExecutionPolicy -Scope Process Bypass`,
`Get-ChildItem *.ps1, *.psm1 | Unblock-File`):
1. `.\1-Check-Device.ps1` (changes nothing; must show codename `rook`).
2. `.\3-Install-Satellite.ps1`: installs the Skypane Satellite that comes with Skypane Voice (0.7.1 with Voice 1.0;
   it refuses anything older than 0.7.0, which had no encryption), `pm grant RECORD_AUDIO`, `appops SYSTEM_ALERT_WINDOW allow`,
   `appops WRITE_SETTINGS allow`, `dumpsys deviceidle whitelist +com.skypane.satellite`,
   `locksettings set-disabled true`, starts it, waits for port **6056**.
3. `.\4-Setup-MuteButton.ps1`: key layout + no-bars overlay + MuteKeyService + one reboot.
4. `.\5-Setup-FreeKiosk.ps1` (only if using FreeKiosk, the alternative panel app): uses the FreeKiosk 2.1.0 that
   comes with Skypane Voice, asks for the 4-digit PIN (type it yourself), page, MQTT and FreeKiosk device name =
   your SkyPane panel id, makes FreeKiosk device owner. Choose one panel: while FreeKiosk is device owner,
   Satellite can't be, so its updates are no longer silent and the panel settings in Skypane Manager don't apply.
   The script stops, changing nothing, if Satellite's built-in panel is already device owner.
5. In Voice: Speakers > **Find new speakers** > **Add** next to the Spot. Voice gives it its own encryption key.
   Check the name and room and press **Yes, add it**. Not listed? Type `<SPOT_IP>:6056` as the **Speaker's
   address**, name + room > **Add speaker**. Already added with a Satellite older than 0.7.0? Don't add it again:
   its Speakers row shows **Use encryption** after step 2; press it.

Satellite notes for the Spot: Mute Ring Intensity (0-100) in Voice sets the on-screen red ring; Satellite's
own round Spot settings screen (pull down from the top edge) is planned/partly built in 0.7.x (unconfirmed
on device) [plans/0.7.0-spot-settings.md]. Use either the panel's/SkyPane's brightness or Satellite's
Screen Brightness, not both [ECHO-SETTINGS.md].

---

## 12. Verification checklist

Run over USB (`adb root` first where needed):

1. `adb shell getprop ro.build.version.incremental` / `ro.lineage.version` shows the 20261214 SKYPANE build;
   `ro.build.tags` = `release-keys`.
2. Platform key: pull `/system/framework/framework-res.apk` and `apksigner verify --print-certs` shows
   SHA-256 `32624e52590330bd4fd93f202d7c4fd37d31729e8a3962bcf7884bde17bc1661` [rom-rook-install.md].
3. Wi-Fi MAC: `cat /sys/module/amzn_bcmdhd/parameters/iface_wlan0_mac`, `ip link show wlan0` and
   `cat /proc/idme/mac_addr` all equal `<SPOT_WIFI_MAC>` and **not** the shared v0.3 placeholder `00:90:4c:1a:09:00`;
   `logcat -d | grep amazon_init`.
4. Bluetooth MAC (`<SPOT_BT_MAC>`) = `/proc/idme/bt_mac_addr`.
5. Camera present: `dumpsys media.camera` lists one front camera.
6. Wi-Fi stays up after a reboot (no new tombstones in `/data/tombstones` for `android.hardware.wifi@1.0-service-lazy`).
7. Satellite listening: `adb shell "cat /proc/net/tcp /proc/net/tcp6 | grep -i ':17A8 '"` (port 6056) and
   Voice shows the speaker online.
8. Mute: press the real button; red ring appears and Voice shows muted; press again to unmute.
9. Say the wake word + a question; purple ripples while listening, gold wave while answering.
10. Pull the power for a few seconds, wait 2 minutes, say the wake word without touching it (autostart).
11. If two Spots exist: both online at the same time (the reason for our build; still open on 2026-12-14
    [rom-rook-install.md]).

---

## 13. Troubleshooting and recovery

| Problem | Fix |
|---|---|
| fastboot / fastbrick never sees the Spot, Device Manager error code 28 | Install Google's driver as **Android Bootloader Interface** (section 6 step 5). Check the cable is a data cable; `adb kill-server`. |
| "Device mismatch" | Wrong payload or model. Stop. Get the newest amonet for rook from the thread. |
| "eMMC is in permanent read-only mode" | Hardware wear; cannot be unlocked. The Spot was not modified. |
| "Your bootloader is already unlocked!" | Skip the exploit; go to TWRP (end of section 6). |
| TWRP doesn't start, but the unlock's fastboot does (Volume Down while plugging in power) | On the PC, in the kit's `amonet` folder: `bin\fastboot.exe flash recovery bin\twrp.img`, then `bin\fastboot.exe reboot recovery`. Flash only `recovery`; never `lk`, `tee1`, `preloader` or `boot0`. (From the kit's `fastboot-step.sh`; not tried by us.) |
| `adb` "unauthorized" | Tap **Allow** on the Spot (tick Always allow). |
| `adb root` refused | Turn on **Rooted debugging**. |
| `adb shell twrp sideload` says "no devices/emulators found" or "error: closed" | TWRP's adb was not up yet. Run `adb wait-for-recovery` first, then `adb wait-for-sideload` before `adb sideload`. |
| Stuck on LineageOS logo | Wait 10 minutes. Then TWRP: Advanced Wipe Data/System/Cache, sideload again. Installing our build over v0.3 without wiping Data can cause this. |
| Bootloop / boots into TWRP after our build | In TWRP **Restore** the backup from section 7 (push it back first: `adb push <BACKUP_DIR>\rook-<SPOT_SERIAL>\twrp /data/media/0/TWRP`), or wipe Data/System/Cache + sideload v0.3, or sideload our zip again [rom-rook-install.md]. |
| Wi-Fi turns itself off a minute after connecting | That was the HAL crash in the 20261212 build; use 20261214 or later. |
| Second Spot cannot join Wi-Fi (`ASSOC-REJECT status_code=30`) | It is on v0.3 (shared MAC). Move it to our build. Temporary: as root `echo -n <SPOT_WIFI_MAC> > /sys/module/amzn_bcmdhd/parameters/iface_wlan0_mac`, toggle Wi-Fi (lost on reboot). |
| Mute button does nothing | MuteKeyService off: in Voice, the Spot's settings > Firmware > **Reinstall** (Wireless debugging on first), or run 10.2; check the key layout (10.1). |
| Status/nav bars back after an update | Re-push the overlay (10.3). |
| FreeKiosk device owner fails | Remove all accounts in Settings > Accounts. Reset FreeKiosk: `adb root`, delete `/data/data/com.freekiosk/{shared_prefs,databases,files}/*`, reboot (`pm clear` is refused for a device owner). |
| Screen stays on all night after switching panels | Device owner set `stay_on_while_plugged_in=7`; undo with `adb shell settings put global stay_on_while_plugged_in 0` [project notes]. |

**TWRP always survives:** neither LineageOS zip writes recovery, LK, preloader, TZ or TEE, so TWRP still
works whatever the system does [rom-rook-install.md]. (The amonet package does write them; see section 2.)

**Hard brick (no fastboot, no TWRP):** this may be permanent. The unlock kit's repair script, `bootrom-step.sh`, has
two ways in:

- **Preloader repair mode.** A Spot that was already unlocked with amonet 2.x may still answer in this mode. It doesn't
  need the chip's USB download mode. Which buttons start it on a Spot is **(unconfirmed)**, so ask in the unlock
  thread.
- **Test point.** This needs the chip's USB download mode, and the firebreak project reports that most Spots have that
  mode switched off. You can only check this while the unlock's fastboot still starts:
  `fastboot getvar brom-cmd-dis`. `1` means it is off, which rules out the test point only; `0` means it may work.

The repair works from **Linux** only and is not tested by us [research/echo-spot-rook.md, amonet folder]:

- It needs `python3`, `python3-serial`, `adb`, `fastboot` and `dos2unix`. Stop ModemManager first:
  `sudo systemctl stop ModemManager`.
- Only for the test point: the case must be opened. The test point is **TM18, near TP30**, and it is
  shorted to ground (GND). We could not confirm when to hold and when to release the short on a Spot, so read that in
  the unlock thread first.
- `sudo ./bootrom-step.sh` in the kit's `amonet` folder waits for the Spot, writes the unlock's bootloader files
  again and restarts the Spot in fastboot. Don't unplug anything while it writes.
- Then run `./fastboot-step.sh` and press Enter. It writes TWRP and starts it.

**Back to stock Amazon** (we have not tried this): the open-source tool
[firebreak](https://github.com/bboe/firebreak) puts Amazon's software back on a Spot. Its author restored all
11 Fire OS builds for the Spot on a real one. It erases everything on the Spot and removes the unlock.

1. Set up firebreak on the PC as its README says for your system (adb, fastboot, `uv`, and on Windows its USB
   drivers).
2. Start TWRP on the Spot (`adb reboot recovery`, or hold Volume Up while plugging in the power). Keep the barrel
   power and the USB cable connected.
3. Linux or macOS: `uvx firebreak@latest stock`. Windows, in an administrator PowerShell:
   `uvx --managed-python firebreak@latest stock`. It downloads Fire OS 5.5.6.9
   (`update-kindle-rook-304.6.9.0_user_690918120.bin`, 838,422,955 bytes, sha256
   `616db16df6b1b8a94fa756e8aa970dd4f062c61d1d0d816c34807417f85cb5aa`) and checks it first.
4. **Don't unplug or restart anything** until it says it is done (2 to 3 minutes after the download). It writes the
   bootloader last, and a stop at that point can brick the Spot for good.
5. The Spot ends in fastboot. Unplug the power and plug it back in to start Fire OS.

The older way in the unlock thread (stock `.bin` plus `dm-verity-disabler.zip`, and `return-to-stock.sh`) needs
files that are not in the v2.0.0 kit.

---

## 14. What we tested

| Item | Version |
|---|---|
| Unlock | amonet-rook v2.0.0 (fastbrick), 2026-11-29 |
| Recovery | TWRP 3.7.0 from amonet-rook v2.0.0 |
| ROM history | rook v0.3 (20251108 UNOFFICIAL) -> SKYPANE 20261212 (clean, Format Data) -> SKYPANE 20261214 (over the top), 2026-12-14 |
| ROM now | `lineage-18.1-20261214-SKYPANE-rook-signed.zip`, Android 11, userdebug, release-keys, SELinux permissive, sha256 `e01e8efb...b72e` |
| Mute key layout | in the ROM (`/vendor/usr/keylayout/mtk-kpd.kl`) |
| MuteKeyService | on (set by adb) |
| No-bars overlay | `/vendor/overlay/SkypaneNoBarsRook.apk` (unconfirmed still present after the 2026-12-14 clean install) |
| Skypane Satellite | 0.6.x or 0.7.0 (unconfirmed; Voice bundled 0.7.0 from 2026-12-17, and Voice 1.0 bundles 0.7.1) |
| Panel | Satellite's built-in panel or FreeKiosk 2.1.0-beta.4 (unconfirmed which) |

A Spot still on v0.3 has the shared MAC; move it to our build (8B).

---

## 15. Sources

- Skypane project docs (internal, not published): research notes on the Echo Spot (research/echo-spot-rook.md), the ROM build and install
  plans (rom-rook-build.md, rom-rook-install.md), ECHO-SETTINGS.md, plans/0.7.0-spot-settings.md, the Skypane
  setup kit (guide, scripts 1-5, `SkypaneSetup.psm1`), Skypane Voice's
  `echoshow.py`, and the ROM release notes.
- amonet-rook-v2.0.0 as downloaded from the unlock thread (`amonet\fastbrick.ps1`, `profile.ps1`,
  `META-INF\com\google\android\update-binary`).
- Upstream: unlock thread https://xdaforums.com/t/unlock-root-twrp-unbrick-amazon-echo-spot-2017-rook.4754878/ ,
  ROM thread https://xdaforums.com/t/rom-unofficial-11-rook-lineageos-18-1-for-the-amazon-echo-spot-2017.4762459/ ,
  amonet source https://github.com/R0rt1z2/amonet/tree/mt8163-rook , ROM v0.3 release
  https://github.com/amazon-oss/releases/releases/tag/lineage-18.1-rook-v0.3 , TWRP tree
  https://github.com/R0rt1z2/twrp_device_amazon_rook , device tree https://github.com/amazon-oss/android_device_amazon_rook ,
  the unlock's bootloader source https://github.com/R0rt1z2/kaeru/blob/main/board/amazon/board-rook.c
- firebreak v1.14.1 (zip checksum, USB download mode, back to stock): https://github.com/bboe/firebreak

Not made or supported by Amazon, LineageOS or the rook maintainer. Echo and Echo Spot are Amazon's trademarks.
