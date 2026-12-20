# Echo Show 5 (2nd gen, 2021, "cronos"): from stock to Skypane Voice

This guide turns an Amazon Echo Show 5 (2nd generation, 2021, codename `cronos`) into a Skypane Voice speaker and wall panel. The unlock and LineageOS install follow the community XDA threads, which are the authority for those steps; this guide then shows how Skypane Voice adds the Show over Wi-Fi, installs Skypane Satellite and fixes the mute button so it no longer turns the screen off. We tested this on one cronos. Its unlock was done by following the XDA guide, and the exact steps of that run were not recorded, so every unlock detail we could not confirm is marked **(unconfirmed)**. Everything from section 7 on was done and recorded.

[Back to the Guides index](../README.md)

Other Echo Show guides: [Echo Show 5 (1st gen, checkers)](../echo-show5-gen1-checkers/README.md), [Echo Show 8 (1st gen, crown)](../echo-show8-gen1-crown/README.md).

> **Warning.** This wipes the Show, replaces Amazon's software and can brick it. Alexa no longer works afterwards. If the XDA threads disagree with this guide, follow the threads.

Placeholders used below: `<SHOW5G2_IP>` (the Show's Wi-Fi address), `<SHOW5G2_SERIAL>` (its adb serial, as shown by `adb devices`), `<VOICE_URL>` (your Skypane Voice address), `<BACKUP_FOLDER>` (a folder on your PC for device backups). Keep passwords, PINs, Wi-Fi and MQTT logins in your password manager.

---

## 0. What this device is

| | |
|---|---|
| Name | Amazon Echo Show 5, **2nd generation**, released 2021 (release title: "Amazon Echo Show 5 (2021) (cronos)") |
| Codename | **cronos** (`ro.product.device`) |
| Amazon id | device type `A1XWJRHALS1REP` ("Amazon Echo Show 5 (2021 / 2nd Gen)"); the cronos exploit README also says "AEOCN" (meaning **(unconfirmed)**) |
| SoC | MediaTek MT8163 family: it is built from the same `amazon_mt8163.xml` manifest as the Echo Spot, Show 5 1st gen and Show 8. The exploit branch is called `mt8163-cronos` |
| Screen | 5.5" (same size class as the 1st gen); resolution **(unconfirmed)** |
| Buttons | Volume Up, Volume Down and the **mic mute (privacy) button** on top, plus a camera shutter slider. **There is no power button**: the mute button is the only key that sends Power |
| Mute hardware | Its own kernel driver **`gpio-privacy`** (`/sys/devices/platform/gpio-privacy`), not `amazon-gating` like the 1st gen and Show 8. The button is the input device **`gpio-privacy-button`** sending **KEY_POWER (116)**; a second device `gpio-privacy-state` reports `SW_MUTE_DEVICE`. The driver toggles the mute and the red light by itself on every press, short or long |
| USB | Needed for the unlock; where the port is (exposed or under a cover) is **(unconfirmed)** |

**How to tell it apart from the 1st gen (2019, "checkers"):** the 1st gen's label says model **H23K37**; anything else that says Echo Show 5 and was bought 2021 or later is probably a 2nd gen (or the 3rd gen, 2023, which has no LineageOS port we know of) **(unconfirmed)**. In fastboot, `fastboot getvar product` says `CRONOS` ("Echo Show 5 2nd Generation - 2021"; the 1st gen says `CHECKERS`), according to the checkers unlock kit's `fastbrick.ps1`. The checkers kit only names it (its payload rejects a wrong device with "Device mismatch"); never run it on this Show. On LineageOS, `adb shell getprop ro.product.device` says `cronos`, and `adb shell getevent -lp | grep gpio-privacy` finds the button. **Never use checkers, crown or rook files on a cronos**: wrong files boot-loop or brick.

---

## 1. What you need

### Hardware
1. The Echo Show 5 (2nd gen) and its own power adapter.
2. A USB data cable that fits the Show's USB port **(unconfirmed which type)**.
3. A PC. Which scripts the cronos kit contains is **inferred from the source branch's `makedist.sh` only** (`bootrom-step.sh`, `fastboot-step.sh`, `boot-fastboot.sh`, `boot-recovery.sh`, and `fastbrick.*` only "if present"); only `boot-fastboot.sh` and `boot-recovery.sh` are in the public branch. Whether the unlock on our unit used Windows or Linux is **(unconfirmed)**. A Linux live USB (for example made with Ventoy) is the safe choice for any bootrom or unbrick work.
4. Opening the case / test points: not known to be needed for the normal unlock **(unconfirmed)**.

### PC software
| What | Version | Where |
|---|---|---|
| Google platform-tools (adb, fastboot) | whatever winget installs (we used adb 1.0.41) | `winget install Google.PlatformTools`, or https://developer.android.com/tools/releases/platform-tools |
| Google USB driver | r13 | https://developer.android.com/studio/run/win-usb (keep the whole unzipped `usb_driver` folder) |
| Amazon Kindle Fire USB driver (optional) | `kindle_fire_usb_driver.zip` | Amazon's developer site. Used for the checkers unlock; whether the cronos needs it is **(unconfirmed)** |
| Python 3 + pyserial (Linux) | | Needed by amonet's `modules\*.py` (handshake/bootrom scripts) **(unconfirmed for the path used on our unit)** |
| XDA account (free) | | To download the unlock kit attachment |

### Files
We do not host the unlock kit or the ROM. Download them from their original pages.

| File | Version | Bytes | sha256 | Source |
|---|---|---|---|---|
| `lineage-18.1-20261101-UNOFFICIAL-cronos.zip` | LineageOS 18.1 (Android 11), tag **`lineage-18.1-cronos-v0.6`**, published 2026-11-01 | 485,219,984 | `45f5464ca6ec8b518a66d916de87d8865b73f03c77a487d21155cadcdfe9fa22` | https://github.com/amazon-oss/releases/releases/tag/lineage-18.1-cronos-v0.6 (size and hash from the release page) |
| cronos unlock kit (amonet for cronos, includes TWRP) | exact file name and version **(unconfirmed)** | | | First post of the XDA cronos unlock thread **4772596** (XDA login needed), see section 13 |
| `gpio-privacy-button.kl` | `key 116 F12` | 600 | `729d4c12b9b3ce7a57c245c0279a73a825fbf3eac736dbbb06ffb118c5f35bca` | Skypane USB setup kit `files\` (kit not published yet). Not needed for the Wi-Fi path: Voice writes the same line itself. The key mapping it holds is the single line `key 116 F12`, so you can create the file by hand if you need to |
| Skypane Satellite APK (`SkypaneSatellite-0.7.1.apk`) | 0.7.1 is what Skypane Voice 1.0 installs; 0.5.6, 0.6.0 and 0.7.0 were the versions installed on our Show earlier | 0.7.1: 40,911,871 | 0.7.1: `be433748c8910966655e175c2e6032a5e395c462f1c345bd65e2bd2ad42ee067` | Bundled in Skypane Voice; Voice installs it for you (section 8) |
| FreeKiosk APK (only if you choose FreeKiosk over the built-in panel) | 2.1.0 (Voice) | 31,109,562 | `fd576edb1a19f87e8b5378e8452669cc3312aa07ec8cb0996cd8b9623ad83112` | https://github.com/RushB-fr/freekiosk/releases |

**Which ROM build we tested:** our Show reported LineageOS `18.1-20261101-UNOFFICIAL-cronos`, build type `userdebug`. The only amazon-oss cronos release with that file name is **v0.6** (2026-11-01; v0.5 was 2026-10-14), so it runs **v0.6**. The sha256 above is the published one, not one taken from our own download.

The ROM's XDA thread: https://xdaforums.com/t/rom-unofficial-11-cronos-lineageos-18-1-for-the-amazon-echo-show-5-2021.4772598/ (linked from the release page; we could not read it directly, so its install notes are **(unconfirmed)** here).

---

## 2. Before you start (do not skip)

1. **Keep the Show off Wi-Fi** while it still runs Amazon's software, so a Fire OS update can't patch the exploit (same rule as the 1st gen; for the cronos it is **(unconfirmed)** which Fire OS versions are unlockable: check the XDA thread first).
2. This wipes the Show and replaces Amazon's software; Alexa won't work afterwards.
3. **Never flash LK, Preloader, TZ or TEE** (bootloader partitions) yourself. That bricks MediaTek Echos for good.
4. In TWRP never use **Format Data**; in Advanced Wipe tick only Data, System and Cache (plus Dalvik/ART cache). This is the rule for the 1st gen and Show 8; assumed the same on cronos **(unconfirmed)**.
5. Read the cronos unlock thread and ROM thread completely. **If they disagree with this guide, follow them.**

---

## 3. Backup steps

We have no backup of our cronos (no TWRP backup, no identity dump). We recommend both, while it runs LineageOS (adapted from our Echo Spot procedure; cronos paths **(unconfirmed)**):

1. **Factory identity (serial, MAC addresses)**, Rooted debugging on, over **USB** (not Wireless debugging: `adb root` moves its port). The `/proc/idme` path is taken from the Spot and is **(unconfirmed)** on cronos, so check it first; if `ls` shows nothing or an error, stop and do not guess another path:
   ```
   adb root
   adb shell ls /proc/idme
   adb shell "mkdir -p /sdcard/idme-save; for f in /proc/idme/*; do cat $f > /sdcard/idme-save/$(basename $f).txt; done"
   adb pull /sdcard/idme-save <BACKUP_FOLDER>\cronos-<SHOW5G2_SERIAL>\idme-save
   adb unroot
   ```
2. **TWRP backup** **(unconfirmed on cronos)**: first check which recovery you get. After LineageOS is installed, the recovery partition may hold **Lineage Recovery** instead of TWRP (the cronos device tree builds its own recovery image, `BOARD_RECOVERYIMAGE_PARTITION_SIZE` in `BoardConfig.mk`, and LineageOS replaces recovery when "Update recovery" is on). Run `adb reboot recovery` and look at the screen. If it is **TWRP**: Backup > tick Boot, System, Data > swipe, then copy it off the Show:
   ```
   adb pull /data/media/0/TWRP <BACKUP_FOLDER>\cronos-<SHOW5G2_SERIAL>\twrp
   ```
   If it is **Lineage Recovery**: it cannot make a backup. Get TWRP only the way the cronos unlock thread says (section 12.3), and **flash nothing** until TWRP is on screen. The Data partition of LineageOS 18.1 may be encrypted; TWRP may then fail to back up Data or save unreadable data, so the TWRP backup is not a full safety net.
3. Keep these backups (serials, MACs, Wi-Fi settings) **private or offline, never in a public repo**.
4. Keep your own copies of the ROM zip and the unlock kit. They are your recovery kit.

---

## 4. Get the PC ready

1. ```
   winget install Google.PlatformTools
   ```
   Open a new PowerShell window afterwards. If winget says *Access is denied*, adb is running: `adb kill-server`, try again.
2. Unzip Google's USB driver (for example to `Downloads\usb_driver_r13-windows`).
3. Only for the USB setup kit scripts: open PowerShell in the kit's setup folder, then
   ```
   Set-ExecutionPolicy -Scope Process Bypass
   Get-ChildItem *.ps1, *.psm1 | Unblock-File
   ```

---

## 5. Unlock and TWRP (as published; our exact run not recorded)

What the sources say:
- The unlock is R0rt1z2's **amonet** exploit chain for the cronos: its README describes it as an exploit chain for the Echo Show 5 (2021) that contains a LittleKernel bootloader exploit.
- What the release kit contains is **inferred from the branch's `makedist.sh`, not from a real cronos kit**. The public `mt8163-cronos` branch (checked 2026-12-18) has at its top only `boot-fastboot.sh`, `boot-recovery.sh`, `makedist.sh`, `modules`, `lk-payload`, `microloader` and `META-INF`; `bin\` is gitignored, and `bootrom-step.sh`, `fastboot-step.sh`, `gpt-fix.sh` and `fastbrick.*` are **not in the branch**. `makedist.sh` would package `bin\preloader.img, lk.bin, cronos-kaeru.bin, tz.img, twrp.img, microloader.bin`, a `brom-payload` and `lk-payload`, those scripts, a separate **gptfix** kit (`gpt-fix.sh` + `bin\gpt-cronos.bin`) and a flashable `META-INF` updater, and copies `fastbrick.*` only "if present" (`|| true`). So TWRP most likely comes inside the unlock kit, as on the 1st gen; the real kit's contents are **(unconfirmed)**.
- The kit is attached to the first post of XDA thread **4772596**. The 1st gen thread says that 2nd gen owners must follow that thread instead.

> **WARNING, brick risk. Do not run anything until you have the cronos kit from thread 4772596 and read its own README / first post. Never use the `amonet-checkers-v2.0.2` kit (or any checkers, crown or rook file) on this Show.** Running a wrong `fastbrick`, `bootrom-step.sh` or `gpt-fix.sh`, or flashing a partition table or LK chain meant for another device, is the classic hard brick.

No step list is given here on purpose: we have no record of the cronos procedure (Windows or Linux, button combinations, driver steps, prompts). Follow the thread's first post exactly. The one general rule from the other Echos that still applies: when TWRP first starts, swipe **Allow Modifications** **(unconfirmed on cronos)**.

The cronos button combinations (fastboot, recovery, bootrom/USBDL) are **unknown** to us: they are in the XDA thread. The amonet source has a "volume key fallback" (commit 2025-12-22).

---

## 6. Install LineageOS 18.1 (v0.6)

The amazon-oss install for all these Echos is: boot TWRP, make sure TWRP is current, **wipe Data, System and Cache**, flash the ROM zip, reboot (as the maintainers' ROM threads say). For cronos specifically **(unconfirmed, follow the cronos ROM thread)**:

1. Get `lineage-18.1-20261101-UNOFFICIAL-cronos.zip` and check it:
   ```
   Get-FileHash -Algorithm SHA256 .\lineage-18.1-20261101-UNOFFICIAL-cronos.zip
   ```
   Must be `45F5464CA6EC8B518A66D916DE87D8865B73F03C77A487D21155CADCDFE9FA22`.
2. **TWRP current?** **(unconfirmed)** Boot TWRP and read its version on the main screen (or Advanced > About... if your TWRP has it). Compare it with the TWRP version the cronos ROM thread asks for. If yours is older, or you cannot tell, update it first from the newest cronos unlock kit (`bin\twrp.img`) or the way the thread says. We have no source for the required version, so do not go on with an old TWRP from an old kit without checking the thread. Also make sure it is TWRP and not Lineage Recovery (section 3, step 2).
3. TWRP: **Wipe > Advanced Wipe**, tick Dalvik/ART Cache, Cache, System, Data, swipe. Never Format Data.
4. TWRP: **Advanced > ADB Sideload**, swipe.
5. PC:
   ```
   adb sideload lineage-18.1-20261101-UNOFFICIAL-cronos.zip
   ```
   Stopping at ~47% with `adb: failed to read command: Success` is a known cosmetic quirk (seen on the 1st gen).
6. If TWRP offers its app: **Do Not Install**. **Reboot > System**. First boot takes 3-5 minutes.

Note: `2-Install-LineageOS.ps1` in the USB setup kit does **not** know cronos (it only has checkers, crown, rook), so do this step by hand.

---

## 7. First boot settings on the Show

1. Welcome screens: language and **Wi-Fi**; skip the rest. **Add no account** (an account stops the panel app from becoming device owner; this happened to us on a Show 8).
2. Give the Show a fixed DHCP address in the router; write down `<SHOW5G2_IP>`.
3. **Settings > About tablet**, tap **Build number** 7 times.
4. **Settings > System > Advanced > Developer options**:
   - **Wireless debugging**: on (this is how Voice reaches the Show; every LineageOS 18.1 Echo uses pairing code + TLS + a changing port).
   - **Rooted debugging**: on. Voice needs it for the mute key (section 9). Only the system can flip this switch; neither Voice nor adb can.
   - **USB debugging**: on if you also use a cable.
5. Things normal on this ROM: the **mute button acts as Power** (screen goes off) until section 9; SELinux is **Permissive** (don't keep sensitive data on it).
6. Optional check with the USB setup kit (works over USB or after `adb connect`; changes nothing):
   ```
   .\1-Check-Device.ps1
   ```
   Expect `Model: Echo Show 5 (2nd gen) (codename 'cronos')`, Android 11, LineageOS `18.1-20261101-UNOFFICIAL-cronos`, Build type `userdebug`. It will say "Hardware mute switch: no", because it only looks for `amazon-gating`, not `gpio-privacy`. That is expected. It also prints which app is device owner (**none** before section 8; **Skypane Satellite** once the built-in panel is set up) and warns about a Skypane Satellite older than 0.7.0, which had no encryption.

---

## 8. Add it in Skypane Voice

The USB setup scripts 3 and 5 refuse a cronos (`Assert-SupportedEcho` allows only crown, checkers, rook). The cronos path is **Voice's "Echo Show or Echo Spot (LineageOS)"** Wi-Fi setup (Voice dev.59+, cronos tested in dev.61/62; use **Skypane Voice 1.0 or newer**, which installs Satellite 0.7.1). This is how our Show was added on 2026-12-08.

1. On the Show: Developer options > **Wireless debugging** on and **Rooted debugging** on. Open **Pair device with pairing code**; leave that screen open.
2. In Voice `<VOICE_URL>`: **Speakers > Add a speaker**, group **Converted Echos**, tile **Echo Show or Echo Spot (LineageOS)** (a **Show 5 (2nd gen) guide ↗** link to this page sits beside it). Type the pairing address from the pairing screen (`<SHOW5G2_IP>:<pair port>`) in **IP address & Port** and the 6-digit code in **Wi-Fi pairing code**, then press **Pair**. **Connect address** is optional: Voice finds the connect port by scanning the Show's IP (ports 32768-60999); if it can't, type the IP address & Port from the top of the Wireless debugging screen there.
3. Voice checks the model: `cronos` shows as **"Echo Show 5 (2nd gen)"**.
4. Pick the **Panel app on this Show**: built-in Skypane panel (Satellite 0.6.0+, the default), FreeKiosk, or none. For FreeKiosk, Voice asks for the kiosk PIN, Skypane page, panel id and MQTT login (kept encrypted in Voice).
5. Leave **Turn Wireless debugging off when done** ticked (default).
6. Press **Install Skypane Satellite**. Voice runs these steps in order:
   1. `ava`: disables the old `com.example.ava` app if present.
   2. `install`: `adb install -r` Skypane Satellite (Voice 1.0 bundles 0.7.1).
   3. `grants`: `pm grant com.skypane.satellite android.permission.RECORD_AUDIO`, `appops set ... SYSTEM_ALERT_WINDOW allow`, `appops set ... WRITE_SETTINGS allow`, `dumpsys deviceidle whitelist +com.skypane.satellite`, `locksettings set-disabled true`.
   4. `start`: starts Satellite, waits until it listens on **6056** (`:17A8` in `/proc/net/tcp`).
   5. `speaker`: adds it to your speakers. Satellite 0.7.0 and newer get their own encryption key here.
   6. `freekiosk` / `panel`: the chosen panel app, device owner.
   7. **`mutekey`** (cronos and checkers only, last; section 9).
   8. `off`: Wireless debugging off (`adb_wifi_enabled 0`), or "The restart turns it off" when `mutekey` restarts the Show.
7. If Voice says **Rooted debugging** is off: turn it on, then Voice > the Show > **Firmware > Reinstall**.
8. Later updates: Voice > Speakers > the Show > **Settings > Firmware**, row **Skypane Satellite**. The button says **Update** when the Show runs an older Satellite than the one that came with Voice (the Speakers row then also shows an **Update** pill), and **Reinstall** when it is already current. Wireless debugging is off after the restart, so turn it on again on the Show first (no new code needed: the Show is already paired), and also turn on Rooted debugging so the mute step can run again.
9. **Coming from Satellite 0.7.0:** with 0.7.0 every Show dropped and reconnected about once a minute. Voice 1.0 fixes that by itself, with nothing to do on the Show. Press **Update** anyway to get 0.7.1, which comes with Voice 1.0. If an older Satellite without encryption is updated to 0.7.x and Voice then shows a **Use encryption** button, press it to give the Show its key.

---

## 9. Mute button (gpio-privacy-button)

Without this the mute button turns the screen off (KEY_POWER). The mute itself (mics cut + red light) is pure hardware on the cronos and always works; the fix only stops the screen going off and lets Satellite see the press.

### 9A. Automatic (Voice dev.62+, recommended)
Needs **Rooted debugging** on. The `mutekey` step:
1. Already done? If `dumpsys input` shows `KeyLayoutFile: .../gpio-privacy-button.kl` with `key 116 F12`, it only makes sure the service is on.
2. Checks without root: exactly one `gpio-privacy-button` device, it is the only `KEY_POWER` source, `getenforce` = `Permissive`. Otherwise it skips with a reason (the Show still gets added).
3. `adb root` (adbd moves to a new Wireless debugging port; Voice rescans).
4. Skips if a system key file of that name exists in `/product`, `/system_ext`, `/odm`, `/vendor` or `/system` `usr/keylayout` (it would win over `/data`).
5. Writes `/data/system/devices/keylayout/gpio-privacy-button.kl` containing `key 116 F12`: folders `chown system:system`, `chmod 775`, file `chmod 644`, all `chcon u:object_r:system_data_file:s0`; reads it back. **No remount, nothing in /system or /vendor, survives LineageOS updates.**
6. `adb unroot`.
7. Enables Satellite's accessibility service `com.skypane.satellite/com.example.ava.accessibility.MuteKeyService` (keeps others), `accessibility_enabled 1`.
8. `adb reboot` as the very last adb call (key files are read at boot). After that you may turn Rooted debugging off again.

### 9B. By hand (USB setup kit; USB or `adb connect <SHOW5G2_IP>:5555`)
The USB setup kit is **not published yet**, so use 9A. If you need the key file without the kit, it is the single line `key 116 F12` written to the path and with the permissions shown in 9A step 5.

We ran this once on 2026-12-08, before Voice dev.62 existed:
```
.\4-Setup-MuteButton.ps1
```
It refuses Wireless debugging serials (root moves the port): use a USB cable or plain network adb on :5555. Whether the cronos answers on :5555 is **(unconfirmed)**. It needs Satellite installed first and Rooted debugging on, then does the same checks and the same key file as 9A (pushes `files\gpio-privacy-button.kl`), enables MuteKeyService, syncs, reboots, and checks `dumpsys input` shows the new KeyLayoutFile.

### 9C. What you should see
Press mute: **red light on, screen stays on**, wake word ignored; Voice shows a read-only **"Microphone: Muted (press the mute button to unmute)"** text (entity `microphone_muted`, key 38) instead of a "Mute Microphone" switch. Voice hides the switch on a 2nd gen on purpose, because it can see the hardware mute but not set it. Press again: unmuted. A short-press unmute keeps the mics working, so no pin watcher is needed (unlike the 1st gen and Show 8). No red ring on screen (that's for the Echo Spot). Test with a **real press**: an injected `input keyevent F12` doesn't reach the service.

### 9D. Undo
Over **USB**, or plain network adb (`adb connect <SHOW5G2_IP>:5555`), **not** a Wireless debugging serial: over Wireless debugging `adb root` moves adbd to a new port, and the `rm` and `reboot` would go to a dead serial (same as 9B and 12.1).

**To make the undo stick, turn Rooted debugging off** (Developer options) right after these commands (they need it on for `adb root`). While Rooted debugging stays on, the next Voice **Update / Reinstall** runs the `mutekey` step again and writes the file back.
```
adb root
adb shell rm /data/system/devices/keylayout/gpio-privacy-button.kl
adb unroot
adb reboot
```
MuteKeyService stays enabled after this (harmless without the key file). To remove it too, read the list, then write it back without the `com.skypane.satellite/com.example.ava.accessibility.MuteKeyService` entry (entries are separated by `:`; keep the others):
```
adb shell settings get secure enabled_accessibility_services
adb shell settings put secure enabled_accessibility_services "<the list without MuteKeyService>"
```
If MuteKeyService was the only entry, use `adb shell settings delete secure enabled_accessibility_services` instead.

A wrong key file can't boot-loop the Show; Android falls back to `Generic.kl`.

---

## 10. Screen: panel, Android buttons, brightness

1. **Built-in panel (recommended)**: Satellite 0.6.0+ shows the Skypane page and is device owner. Link it in Skypane Manager > Panels. FreeKiosk is the alternative panel app; choose one: while FreeKiosk is device owner, Satellite can't be, so its updates are no longer silent and the panel settings in Skypane Manager don't apply.
2. **Switching from FreeKiosk** (done on our Show 2026-12-09): on the Show, FreeKiosk > Advanced > **Remove Device Owner** (your FreeKiosk PIN), then Voice > the Show > Update with **Switch the panel to Skypane Satellite** ticked. Voice makes Satellite device owner, opens the panel and uninstalls FreeKiosk.
3. **Screen stays on**: as device owner, Satellite 0.6.3+ sets `stay_on_while_plugged_in=7`; the screen "off" is a soft off that a touch wakes. Undo: `adb shell settings put global stay_on_while_plugged_in 0`.
4. **Android buttons**: Voice dev.66+ has an **Android buttons: Hidden/Shown** row in the Show's Firmware group. By hand:
   ```
   adb shell cmd overlay enable-exclusive --category com.android.internal.systemui.navbar.gestural
   adb shell cmd overlay enable --user 0 org.lineageos.overlay.customization.navbar.nohint
   ```
   Undo: `adb shell cmd overlay enable-exclusive --category com.android.internal.systemui.navbar.threebutton`. Whether this was done on our cronos is **(unconfirmed)**. The Echo Spot's `SkypaneNoBarsRook.apk` is **not** for the Show.
5. **Room-light dimming** is Skypane Manager's job (Panels > the panel > Night and room light). Echo Show 5 light sensors read very low (dark 1-5 lux, room light about 35-42 on the 1st gen; about the same on the 2nd gen is **(unconfirmed)**).
6. **Echo timers on the panel**: with Voice dev.63 + Skypane 3.1.055, Echo timers show on the linked panel. The link is set in Skypane Manager only.

---

## 11. Verification checklist

1. Voice > Speakers: the Show is online, model "Echo Show 5 (2nd gen)".
2. Over adb (USB or Wireless debugging):
   ```
   adb shell getprop ro.product.device            # cronos
   adb shell getprop ro.lineage.display.version   # 18.1-20261101-UNOFFICIAL-cronos
   adb shell getprop ro.build.type                # userdebug
   adb shell getenforce                           # Permissive
   adb shell "cat /proc/net/tcp /proc/net/tcp6 | grep -i ':17A8 ' | grep -c ' 0A '"   # 1 or more (Satellite on 6056)
   adb shell "dumpsys input | grep -A12 ': gpio-privacy-button' | grep KeyLayoutFile"  # .../gpio-privacy-button.kl
   adb shell settings get secure enabled_accessibility_services   # contains ...MuteKeyService
   adb shell cat /sys/devices/platform/gpio-privacy/state         # 0 unmuted, 1 muted
   ```
3. Say the wake word and a question ("what time is it?"): it answers.
4. Mute: red light on, screen stays on, Voice shows Muted, wake word ignored. Unmute with a short press: it hears you again.
5. Unplug the power for a few seconds, plug it in, wait 2 minutes: Satellite and the panel start by themselves.

---

## 12. Troubleshooting and recovery

### 12.1 Everyday problems
- **Voice lost the pairing / can't find the port**: Voice > the Show > **Forget pairing**, pair again with a new code (untick "Wireless debugging off" while pairing), then Update with the connect address.
- **Wireless debugging is off**: it turns off by itself after a restart or Wi-Fi change; turn it on again on the Show.
- **"This Show has a different copy of Skypane Satellite"**: a copy signed with another key. Uninstall it on the Show (Settings > Apps), Try again.
- **Screen lock**: Voice can't disable a PIN/pattern lock; set Screen lock to None.
- **Device owner fails**: remove every account in Settings > Accounts.
- **`adb root` over Wireless debugging**: adbd jumps to a new port and the session is lost. Use USB, or let Voice do it (it rescans).
- **Screen turns off on mute again**: the key file is missing or a system one now wins. Run Voice > Reinstall with Rooted debugging on, or 9B.
- **Satellite update and mute service**: Android can drop the accessibility service when the app updates; Voice's Update puts it back.
- **The Show keeps dropping off and coming back**: on Satellite 0.7.0 with an older Voice this happened about once a minute; Voice 1.0 fixes it (section 8, step 9). Voice 1.0 also writes a line to its log, "dropped N times in 10 minutes; check its Wi-Fi", when a speaker's link drops more than 3 times in 10 minutes: then check the Show's Wi-Fi signal.
- **"different speaker" on the Show's row**: a reinstalled Satellite (or another device) answers at this address with a key of its own. Voice shows no **Set up again** button for a Show or Spot: remove this speaker, then add the Show again with the **Echo Show or Echo Spot (LineageOS)** tile (section 8).

### 12.2 Stuck at the LineageOS logo
Wait 10 minutes. Then TWRP, wipe Data, System and Cache again and sideload again (section 6).

### 12.3 Getting into TWRP or fastboot
- Button combinations for cronos: **(unconfirmed)**, see the XDA unlock thread.
- From a PC (Linux, Python 3), the amonet kit can force the boot mode over USB: `./boot-recovery.sh` (TWRP) or `./boot-fastboot.sh` (fastboot); they run `modules/handshake2.py FACTORYM` or `FACTFACT`. **Precondition:** this works only on a unit **already unlocked with the cronos kit** (the LK payload must be installed), and the script talks to the Show's preloader during its short handshake window at power-on: start the script with the Show **off and unplugged**, then plug it in while the script waits. Against a Show that is already booted, nothing happens. The exact sequence is in the XDA unlock thread **(unconfirmed)**. We have not used these scripts on our unit **(unconfirmed)**.
- From LineageOS: `adb reboot recovery`. **(unconfirmed)** which recovery this opens: after LineageOS is installed it may be **Lineage Recovery**, not TWRP (section 3, step 2). Look at the screen; if it is Lineage Recovery, get TWRP through the kit's `boot-recovery.sh` path above or the thread's method, and flash nothing until TWRP is confirmed. Lineage Recovery's own "Apply update > Apply from ADB" may also work for a sideload, but no source confirms it for cronos.

### 12.4 Hard brick
Follow **only** the **UNBRICK** part of the XDA cronos thread (4772596) and the README of the cronos kit you downloaded from it. No commands are given here on purpose. `makedist.sh` suggests the kit has a `bootrom-step.sh` (Linux, the Show seen as MediaTek preloader/BROM over USB) and a separate **gptfix** kit (`gpt-fix.sh` + `gpt-cronos.bin`) for a broken partition table, but **neither script is in the public branch**, so their use and order are **unknown**. Never run `gpt-fix.sh` (or anything that writes a partition table) on a guess, and never use the `amonet-checkers-v2.0.2` kit or any other device's files: a wrong partition table or LK chain is a permanent brick. Whether a teardown or test point is needed on cronos is **(unconfirmed)**. Never flash LK, Preloader, TZ or TEE yourself.

### 12.5 Back to stock Fire OS
Possible in principle by flashing an Amazon update file in TWRP (that is the 1st gen procedure); the cronos firmware file and steps are **(unconfirmed)**, see the XDA thread.

---

## 13. Sources
- XDA cronos unlock thread (R0rt1z2): https://xdaforums.com/t/unlock-root-twrp-unbrick-amazon-echo-show-5-2nd-gen-2021-cronos.4772596/ (the thread number **4772596** is the reliable part; the words before it in the link are **(unconfirmed)**. If the link does not open, search XDA for that thread number.)
- XDA cronos ROM thread: https://xdaforums.com/t/rom-unofficial-11-cronos-lineageos-18-1-for-the-amazon-echo-show-5-2021.4772598/
- ROM release: https://github.com/amazon-oss/releases/releases/tag/lineage-18.1-cronos-v0.6 (older: v0.1 2025-12-20 .. v0.5 2026-10-14)
- Exploit source: https://github.com/R0rt1z2/amonet/tree/mt8163-cronos
- Device tree: https://github.com/amazon-oss/android_device_amazon_cronos (branch `lineage-18.1`), vendor: https://github.com/amazon-oss/android_vendor_amazon_cronos
- Kernel: https://github.com/amazon-oss/android_kernel_amazon_mt8163; manifest: https://github.com/amazon-oss/local_manifests (`lineage-18.1`)
- Google USB driver: https://developer.android.com/studio/run/win-usb
- FreeKiosk: https://github.com/RushB-fr/freekiosk/releases

[Back to the Guides index](../README.md)
