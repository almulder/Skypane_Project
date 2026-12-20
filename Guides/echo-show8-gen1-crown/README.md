# Echo Show 8 (1st gen, 2019, "crown"): from stock to Skypane Voice

This guide turns an Amazon Echo Show 8 (1st generation, 2019, codename `crown`) into a Skypane Voice speaker and wall panel. You unlock the bootloader with the community amonet tool, install the community LineageOS 18.1 build, add the Show to Skypane Voice (which installs Skypane Satellite and the panel), and set up the mute button, red light and mic fix. It is written from our project notes, setup kit and TWRP logs for one test Show 8; nothing was re-tested while writing it. Anything the sources did not confirm is marked **(unconfirmed)**.

[Back to the Guides index](../README.md)

Other Echo Show guides: [Echo Show 5 (1st gen, checkers)](../echo-show5-gen1-checkers/README.md), [Echo Show 5 (2nd gen, cronos)](../echo-show5-gen2-cronos/README.md).

> **Warning.** This wipes the Echo, replaces Amazon's software and can brick it. Alexa no longer works afterwards. If the XDA threads linked below disagree with this guide, the threads win.

Placeholders: `<SHOW8_IP>` = the Show's Wi-Fi address, `<SKYPANE_PAGE>` = your Skypane panel page URL. No passwords, PINs or keys are in this guide.

---

## 0. What this device is

| Item | Value |
|---|---|
| Name | Amazon Echo Show 8, **1st generation (2019)** |
| Codename | `crown` (`getprop ro.product.device` prints `crown`) |
| How to recognize it | 8" screen, 3 buttons on top (Volume Up, Volume Down, Mute) plus a camera shutter slider. The 2nd gen (2021) and 3rd gen (2023) are different devices and are **not** covered. The model number printed on the base: **(unconfirmed)** which code; compare with the XDA unlock thread's first post before starting. |
| SoC / RAM | MediaTek MT8163, 2 GB (about 1.9 GB usable under amonet 2.x; about 1 GB under amonet 1.x) |
| Mics | 4 mics through two TI TLV320AIC3101 ADCs and an FPGA; LineageOS's HAL uses Amazon's `libasp.so` processing |
| Mute button | Kernel input device `gating`, sends KEY_POWER (scancode 116). Hardware mute with a red light (`/sys/devices/platform/amazon-gating`) |
| Power | No battery. The wall adapter must stay plugged in during every flash step. |
| Stock base | Fire OS (blobs from `crown:6.0/NS6571`) |

Community projects used:
- **amonet** (bootloader unlock + TWRP), by R0rt1z2 and k4y0z. XDA thread
  "[UNLOCK][ROOT][TWRP][UNBRICK] Amazon Echo Show 8 1st Gen (2019) (crown)":
  https://xdaforums.com/t/unlock-root-twrp-unbrick-amazon-echo-show-8-1st-gen-2019-crown.4766687/
- **LineageOS 18.1 (Android 11) for crown**, by amazon-oss (bengris32, R0rt1z2). XDA thread:
  https://xdaforums.com/t/rom-unofficial-11-crown-lineageos-18-1-for-the-amazon-echo-show-8-2019.4766709/
  Releases: https://github.com/amazon-oss/releases/releases?q=crown

---

## 1. What our test Show 8 runs

| Part | Value | Since |
|---|---|---|
| Bootloader exploit | amonet-crown **v2.0.2** (upgraded from an amonet 1.x install) | 2026-11-28 |
| Recovery | **TWRP 3.7.0_9-0** (`omni_crown-eng ... eng.r0rt1z.20260812`) | 2026-11-28 |
| ROM | **LineageOS 18.1 v0.7**, `lineage-18.1-20261101-UNOFFICIAL-crown.zip`, Android 11, userdebug, test-keys, SELinux permissive, 32-bit userspace (armeabi-v7a) | 2026-11-28 |
| Previous ROM | LineageOS 18.1 v0.2 (`lineage-18.1-20251108-UNOFFICIAL-crown.zip`) under TWRP 3.2.3-0 (amonet 1.x) | before 2026-11-28; first install date **(unconfirmed)** |
| Root | `adb root` (Rooted debugging) + **Magisk v31.1** + **Skypane Echo Magisk module 1.2** | 2026-11-28/29 |
| Mute key | `gating.kl` (key 116 -> F12) from the Magisk module; Satellite's MuteKeyService on | 2026-11-29 |
| Red light / mic fix | Magisk module 1.2's watcher; Skypane Voice can also add the `/vendor` startup service | 2026-11-29 |
| Voice app | **Skypane Satellite** (`com.skypane.satellite`), port 6056. Exact version now: between 0.6.0 and 0.6.10 **(unconfirmed)**, which has no encryption; Satellite 0.7.0 and newer get their own key from Voice. Skypane Voice 1.0 bundles **0.7.1** | 0.6.0 panel switch on 2026-12-09 |
| Panel | Satellite's **built-in Skypane panel** is device owner (replaced FreeKiosk 2.1.0-beta.4) | 2026-12-09 |
| Voice settings | Mic processing **Off**, whisper mode 40 dB, sensitivity High | 2026-11-29 |
| Address | `<SHOW8_IP>` (fixed in the router); adb over Wi-Fi was also used on port 5555 | |

How the history was reconstructed: the TWRP backup made before the v0.7 update was taken in TWRP **3.2.3-0** (an amonet 1.x TWRP built 2025-11-04), and the backup made before Magisk, about 75 minutes later, in TWRP **3.7.0_9-0** (amonet 2.x). So amonet was upgraded to 2.0.2 that evening. Whether v0.7 was flashed before or after the amonet upgrade is **(unconfirmed)**. The boot images back this up: the pre-v0.7 `boot.emmc.win` contains the amonet 1.x `microloader`, and the pre-Magisk `boot.emmc.win` is a plain Android boot image (`ANDROID!` header, no microloader). The amonet zip used was `amonet-crown-v2.0.2.zip` (about 42 MB).

Lessons from those backups (keep your own backups private; they contain personal data):
- A boot + system + data backup made under **amonet 1.x / TWRP 3.2.3** on LineageOS v0.2: **do not restore its boot image onto a device that now runs amonet 2.x; it will not boot.**
- A boot-only backup made under amonet 2.0.2 / TWRP 3.7.0 on LineageOS v0.7 (before Magisk) is the safe boot image to restore if Magisk breaks booting.

---

## 2. What you need

### Hardware
1. The Echo Show 8 1st gen and **its own power adapter**.
2. A **micro-USB data cable** (some only charge). The Show 8 has a micro-USB port on the back (exact place **(unconfirmed)**: follow the unlock thread's photos).
3. A Windows 10/11 PC where you are an administrator, with PowerShell.
4. Opening the case: our setup kit guide says there is no need to open the Echo for the Show 5 and Show 8, but it was only tested end to end on the Show 5 (checkers 2.0.2 needed no opening). For crown, check the unlock thread's first post for whether a short or test point is needed **(unconfirmed)**.

### PC software
| Tool | How to get it |
|---|---|
| adb + fastboot (Google platform-tools) | `winget install Google.PlatformTools`, then open a new PowerShell window (or https://developer.android.com/tools/releases/platform-tools) |
| Google USB driver r13 | https://developer.android.com/studio/run/win-usb (keep the whole unzipped `usb_driver` folder) |
| An XDA account (free) | to download amonet from the unlock thread |

### Files
We do not host the unlock tool, the ROM or Magisk. Download them from their original pages and check the sha256.

| File | Version | sha256 | Where |
|---|---|---|---|
| `amonet-crown-v2.0.2.zip` (contains `fastbrick.bat`, TWRP 3.7.0_9-0) | 2.0.2 (or newer) | not recorded | XDA unlock thread, first post (XDA login) |
| `lineage-18.1-20261101-UNOFFICIAL-crown.zip` (569,980,271 bytes) | LineageOS 18.1 crown **v0.7** | `0b8a8071235023ff446b2e93dead15cc33a7db4e263ac9ed467128e6e9ca2934` (matches the GitHub release) | https://github.com/amazon-oss/releases/releases/tag/lineage-18.1-crown-v0.7 |
| `Magisk-v31.1.apk` (only for the Magisk way, 10B) | 31.1 | `89cefac0a318afa39fb3880c45c87b036c05bc1ebf02a7a715b7f8d7c26ac6e7` | https://github.com/topjohnwu/Magisk/releases/tag/v31.1 |
| `skypane-echo-module-1.2.zip` (only for the Magisk way, 10B) | 1.2 | `95c63a973af95f4f6d16bceddd7db9cddc67e41b49ef7064b3400e919fabb43f` | Skypane's own Magisk module (**not published yet**; use 9B plus Voice's red light step, see section 10) |
| Skypane USB setup kit: `1-Check-Device.ps1` .. `5-Setup-FreeKiosk.ps1`, `SkypaneSetup.psm1`, `files\gating.kl`, `files\skypane-echo.rc`, `files\skypane-echo.sh` | 2026-12 | | Skypane setup kit (only for the USB path; **not published yet**, use the Voice Wi-Fi path, 9B) |
| Skypane Satellite APK (`SkypaneSatellite-0.7.1.apk`, 40,911,871 bytes) | 0.7.1 (bundled in Skypane Voice 1.0; the USB setup kit installs the same copy) | 0.7.1: `be433748c8910966655e175c2e6032a5e395c462f1c345bd65e2bd2ad42ee067` | Bundled in Skypane Voice; Voice installs it (9B) |
| `freekiosk-v2.1.0.apk` (FreeKiosk instead of the built-in panel, installed by Voice's Add Echo Show) | 2.1.0 | `fd576edb1a19f87e8b5378e8452669cc3312aa07ec8cb0996cd8b9623ad83112` | https://github.com/RushB-fr/freekiosk/releases |
| `freekiosk-v2.1.0-beta.4.apk` (what `5-Setup-FreeKiosk.ps1` used to download; the kit now uses the 2.1.0 above) | 2.1.0-beta.4 | `5bf429d1d6bc1fad49393b7cf3e2bdad18518b6ef7889073108b3a44d0e7f99e` | https://github.com/RushB-fr/freekiosk/releases |

Optional for rollback only: `lineage-18.1-20251108-UNOFFICIAL-crown.zip` (v0.2), https://github.com/amazon-oss/releases/releases/tag/lineage-18.1-crown-v0.2. Only usable with a matching amonet layout (see section 1 and 13).

Check any download on the PC before use:
```powershell
certutil -hashfile lineage-18.1-20261101-UNOFFICIAL-crown.zip SHA256
```

After downloading `amonet-crown-v2.0.2.zip` from XDA, record what you got so a later download can be checked:
```powershell
certutil -hashfile amonet-crown-v2.0.2.zip SHA256
(Get-Item amonet-crown-v2.0.2.zip).Length
```

---

## 3. Before you start (read all of this)

1. **This wipes the Echo** and replaces Amazon's software. Alexa no longer works afterwards.
2. **Keep the Show off Wi-Fi while it is on Fire OS.** Amazon patched the exploit; the fastbrick-mac README says Fire OS 6575.1 around 2026-11-02. In amonet-checkers 2.0.2 (Show 5), `fastbrick.ps1` reads the **LK build date** (`fastboot getvar lk_build_desc`, not the Fire OS version in Settings) and stops with "The exploit has been patched on this firmware version" if the LK was built in 2026 or later, without changing anything. Whether amonet-crown does the same is **(unconfirmed)**. Check the Fire OS version (Settings > Device Options, menu name **(unconfirmed)**) against the XDA thread before going on.
3. **Never** flash anything to LK, Preloader or TZ/TEE yourself. That bricks the Echo for good.
4. **Never unplug** power or USB while `fastbrick` runs: it can brick permanently.
5. **Never use TWRP's Format Data**, and in Advanced Wipe tick only Data, System and Cache.
6. Do not add a Google or any other account to LineageOS: device owner (panel/kiosk) is refused when an account exists.

---

## 4. Backups

### 4a. On a stock Show
Nothing on stock Fire OS can be backed up from Windows without the unlock. Skip to section 5.

### 4b. On an already-unlocked Show (before any update)
1. Boot TWRP: `adb reboot recovery`, or unplug power, hold **Volume Up** and plug power back in.
2. **Backup**: tick Boot, System and Data, name it (for example `pre-update-2026-12-18`), swipe.
3. Copy it to the PC (TWRP has no Wi-Fi; use USB):
   ```powershell
   adb pull /sdcard/TWRP .\twrp-backup-2026-12-18
   ```
   (Use today's date in the folder name. Do not type `<` or `>` in PowerShell.)
4. Also note the current state:
   ```powershell
   adb shell getprop ro.build.tags          # should be test-keys
   adb shell getprop ro.lineage.version
   adb shell settings get global adb_root
   adb shell "cat /proc/meminfo | head -1"  # ~1.9 GB = amonet 2.x, ~1 GB = amonet 1.x
   ```
5. Check which amonet the Show has (read-only):
   ```powershell
   adb root
   adb shell "dd if=/dev/block/by-name/recovery bs=512 count=2 2>/dev/null" | Select-String -SimpleMatch microloader
   ```
   A match means amonet 1.x; no match means amonet 2.x. Our test device is 2.x now.
6. Keep backups made under amonet 1.x apart from 2.x ones and label them. Never restore a 1.x boot image on 2.x.
7. Keep TWRP backups private (never in a public repo); they contain personal data.

---

## 5. Prepare the PC

1. Install adb: `winget install Google.PlatformTools`. Close and reopen PowerShell. (If winget says Access is denied, run `adb kill-server` first.)
2. Unzip the Google USB driver (r13) somewhere you can find, for example `Downloads\usb_driver_r13-windows\usb_driver\`.
3. Only for the USB setup kit: open PowerShell in the kit's setup folder and allow the scripts for this window:
   ```powershell
   Set-ExecutionPolicy -Scope Process Bypass
   Get-ChildItem *.ps1, *.psm1 | Unblock-File
   ```
4. Unzip `amonet-crown-v2.0.2.zip` (or newer from the thread) into a **new, empty folder**, not the setup folder. Use only the **crown** file, never another model's.

---

## 6. Unlock with amonet (fastboot + bootrom exploit, over USB)

Our setup kit's guide tested this end to end on the Show 5; for the Show 8 the crown thread is the authority on the script name, the buttons and whether any short or test point is needed. amonet-crown 2.x works the same way as amonet-checkers 2.0.2: a fastboot step, then a bootrom ("brom") payload, ending in TWRP (**(unconfirmed)** for crown in detail).

1. Unplug the Show's power. Plug the micro-USB cable into the Show and the PC.
2. Open **PowerShell as administrator** in the amonet folder and start the tool:
   ```powershell
   .\fastbrick.bat
   ```
   It waits for the Echo.
3. Put the Show in **fastboot**: hold **Volume Up + Volume Down + Mute** together and plug the power back in. Keep holding until the screen shows `=> FASTBOOT mode...` (this is the combo on the Show 5 and Echo Spot and the amonet script's own hint; for crown, check the thread **(unconfirmed)**).
4. **First time only, the driver.** Device Manager shows **Android** with a yellow mark (on the Echo Spot it showed as USB `0BB4:0C01`). Google's driver does not list the Echo's ID, so:
   1. Right-click Android > Update driver > Browse my computer for drivers > Let me pick from a list...
   2. If a list of device types appears: Show All Devices > Next.
   3. Have Disk... > Browse... > `usb_driver\android_winusb.inf` > OK.
   4. Pick **Android Bootloader Interface**, Next, answer Yes to the warning. (Untick "Show compatible hardware" if the entry is missing.)
5. The tool detects the device and LK build. If it says **"Your bootloader is already unlocked"**, stop: nothing to do. If it says the exploit is **patched** or the **eMMC is read-only**, stop: the device was not changed.
6. When asked, type **YES**. Then touch nothing. On the Show 5 it took up to 5 minutes, retried a few times ("Sending payload, this might take a few attempts..."), and ended by starting TWRP.
7. TWRP's first screen: **Swipe to Allow Modifications**.
8. If Windows does not see the Echo: check Device Manager while the Show shows FASTBOOT; close other adb programs (`adb kill-server`); try again. In TWRP and LineageOS, Windows may ask for the same driver again as **Android ADB Interface**.

Later:
- **TWRP:** hold **Volume Up** while plugging in power.
- **Fastboot:** hold **Volume Down** while plugging in power (Show 5 wording; **(unconfirmed)** for crown).

### Upgrading an amonet 1.x Show to 2.x (what our test device went through)
Running the 2.x `fastbrick` on a 1.x device rewrites preloader, LK and TEE; it is a separate, riskier job. Read the crown unlock thread first, keep power connected, and never combine it with a ROM update. amonet 2.0.0 had a TWRP update bug when upgrading from 1.x; use 2.0.1 or newer (our test device uses 2.0.2). Exact commands used for the upgrade: **(unconfirmed)**, not recorded.

---

## 7. Install LineageOS 18.1 v0.7

### 7a. Clean install (from stock after unlock)
1. In TWRP: **Wipe > Advanced Wipe**, tick **Data, System and Cache only**, swipe. Never Format Data, never tick anything else.
2. TWRP main menu: **Advanced > ADB Sideload**, swipe to start.
3. With the USB setup kit, in PowerShell in the setup folder:
   ```powershell
   .\2-Install-LineageOS.ps1 -Model crown
   ```
   It downloads `lineage-18.1-20261101-UNOFFICIAL-crown.zip` from the amazon-oss GitHub release tag `lineage-18.1-crown-v0.7` into `setup\downloads`, checks sha256 `0b8a8071...2934`, finds the Show in sideload mode, asks `y`, and sideloads it.
   (To use a copy you already downloaded, put it in `setup\downloads\` first; the script reuses a file whose hash matches.)
4. Manual alternative: `adb sideload lineage-18.1-20261101-UNOFFICIAL-crown.zip`. If sideload sticks at 0% with `adb: failed to read command: Success` (older TWRP), use `adb push <zip> /sdcard/` and TWRP **Install** instead.
5. When TWRP shows **ADB Sideload Complete** and **Script succeeded**, tap **Reboot System**. If TWRP offers its app: **Do Not Install**. `adb sideload` may print a non-zero exit even when it worked; trust TWRP's log.
6. First boot takes 3 to 5 minutes; wait up to 10 before calling it a bootloop.

### 7b. Update in place (how v0.2 -> v0.7 was planned)
1. Back up (section 4b). Read the ROM thread's first post and last pages.
2. In TWRP: **do not** wipe Data. Sideload or push+Install the new zip.
3. Optional, and only **before** Magisk: wipe Cache and Dalvik only. If Magisk is (or will be) installed, it is simpler to skip this.
4. If Magisk was installed: flash the Magisk zip again now (the ROM replaces boot.img). With Magisk installed, do not wipe Cache or metadata after flashing Magisk. Reboot. Data, Developer options, adb keys and permissions survive **(unconfirmed on this device)**.
5. Afterwards re-run `.\4-Setup-MuteButton.ps1` (or Voice Firmware > Reinstall), because an update replaces `/vendor`.

What v0.7 changed for us: mic processing modes via `amazon_mic_processing` (`default` / `far_field` / `off`), plain MIC captures go through Amazon's pipeline (since v0.6), network adb on by default (since v0.4), camera works (since v0.5), EchoParts settings app.

---

## 8. First boot settings on the Show

1. Welcome screens: language and **Wi-Fi**; skip everything else; **add no account**.
2. Settings > About tablet > tap **Build number** 7 times.
3. Settings > System > Advanced > **Developer options**:
   - **USB debugging** on;
   - **Rooted debugging** on (needed for `adb root`, key layouts and `/vendor` files);
   - **Wireless debugging** on, only when adding the Show from Voice over Wi-Fi (section 9B). Voice turns it off again at the end if "Turn Wireless debugging off when done" is ticked.
4. With USB plugged in, accept **Allow USB debugging?** with **Always allow from this computer**.
5. Give the Show a fixed address in the router and note `<SHOW8_IP>`.
6. Optional check with the USB setup kit (changes nothing):
   ```powershell
   .\1-Check-Device.ps1
   ```
   Expect: Model `Echo Show 8 (1st gen, 2019) (codename 'crown')`, Android 11, LineageOS `18.1-20261101-UNOFFICIAL-crown`, build type `userdebug`, "Hardware mute switch: yes (red light)".

---

## 9. Install Skypane Satellite and add the Show to Voice

Pick **A** (USB scripts, how our Show 8 was first done) or **B** (Voice over Wi-Fi, the current way).

### 9A. USB, setup kit
1. ```powershell
   .\3-Install-Satellite.ps1
   ```
   It stops and disables the old Ava app (`com.example.ava`, same port 6056), installs Satellite, grants RECORD_AUDIO, `SYSTEM_ALERT_WINDOW`, `WRITE_SETTINGS`, battery-saving exemption, turns the lock screen off (`locksettings set-disabled true`, takes effect after a restart), starts the app and waits for port 6056. It installs the Skypane Satellite that comes with Skypane Voice (0.7.1 with Voice 1.0) and refuses anything older than 0.7.0, which had no encryption.
2. If the app shows **Start**, tap it.
3. In Skypane Voice: **Speakers > Find new speakers**, then **Add** next to the Show. Voice gives it its own encryption key. Check the name and room and press **Yes, add it**. Not listed? Type `<SHOW8_IP>:6056` as the **Speaker's address**, name, room, **Add speaker**.
4. **Already added with a Satellite older than 0.7.0** (no encryption)? Don't add it again. Update it in Voice (section 9B step 6): Voice gives the Show its own key as part of the update. Or run the script above; its Speakers row then shows **Use encryption**: press it.
5. The USB path sets up the voice only. For the built-in panel, pair the Show in Voice afterwards (the speaker's **Firmware** settings > **Pair**, then **Update**), or use FreeKiosk (section 11).

### 9B. Wi-Fi, from Skypane Voice ("Echo Show or Echo Spot (LineageOS)")
Skypane Voice 1.0 or newer (the Voice image carries adb and the APKs, including Skypane Satellite 0.7.1).
1. On the Show: Settings > System > Advanced > Developer options > turn on **Wireless debugging** > tap the words Wireless debugging > **Pair device with pairing code**. Keep that screen open. Also turn on **Rooted debugging** (same screen): Voice uses it once to set up the red mute light.
2. In Voice: **Speakers > Add a speaker**, group **Converted Echos**, tile **Echo Show or Echo Spot (LineageOS)**. Type the **IP address & Port** and the **Wi-Fi pairing code** from the Show's pairing screen. **Connect address** (the IP address & Port at the top of the Wireless debugging screen) is optional: Voice can find it. Press **Pair**. Voice pairs, connects and checks the model (`crown` = "Echo Show 8").
3. Give it a **Name** and **Room**, leave **Turn Wireless debugging off when done** ticked, and choose **Panel app on this Show**: **Skypane panel, built into Skypane Satellite** (new default), **FreeKiosk**, or **None**. For FreeKiosk Voice asks for the kiosk PIN (twice), the Skypane page and the panel id, and optionally MQTT (**Connect FreeKiosk to MQTT**), and keeps them encrypted.
4. Press **Install Skypane Satellite**. It runs: turn off the old Ava app, install Skypane Satellite (0.7.1 bundled), grants, start the app, add it to your speakers, panel setup (device owner), **Red mute light** (needs Rooted debugging, verity already off, SELinux permissive), then Wireless debugging off. If Voice sets up the red light, the Show restarts once at the end. On crown Voice does **not** do the mute key; that comes from section 10.
5. When it is done: say "Hey Skypane" to try it. **Open its settings** or **Add another**.
6. Later updates: the Show's speaker **Settings > Firmware**, row **Skypane Satellite**. Turn on Wireless debugging on the Show first (no code needed, it is already paired; also Rooted debugging for the red light), then press **Update** (shown when the Show runs an older Satellite) or **Reinstall** (already current). Wireless debugging turns itself off when the Show changes Wi-Fi; if the Show is not paired, the row asks you to pair once with **Pair...**.

Satellite 0.7.0 dropped and reconnected about every 65 seconds. Skypane Voice 1.0 fixes that for every Show with no action from you; updating the Show to 0.7.1 (step 6) is still worth doing. If a speaker drops more than 3 times in 10 minutes, Voice's log says "dropped N times in 10 minutes; check its Wi-Fi".

---

## 10. Mute button, red light and mic fix

Without this the mute button acts as a **power** button. Three parts: key layout (button -> F12), Satellite's **MuteKeyService** accessibility service, and the startup service that opens the mute circuit and turns the mics back on after a short-press unmute (the kernel only re-enables mic pin 46 / EINT14 after a press held >= 0.5 s).

> **Note:** the USB setup kit (10A) and the Skypane Magisk module (10B) are **not published yet**. Until they are, add the Show with 9B, where Voice sets up the red mute light. The mute key itself (button -> F12) is not done by Voice on crown, so without the kit or the module the button stays a power button.

### 10A. No-Magisk way (setup kit part 4), recommended for a new device
```powershell
.\4-Setup-MuteButton.ps1
```
Needs Rooted debugging. Installs `/vendor/usr/keylayout/gating.kl`, `/vendor/etc/init/skypane-echo.rc`, `/vendor/bin/skypane-echo.sh` (with `adb root`, `adb remount`, chmod/chcon), enables MuteKeyService keeping other services, restarts once and checks each part. Green **Done** only if all checks pass.

### 10B. Magisk way (what our test device has)
1. TWRP backup of **Boot** first (section 4b).
2. Copy `Magisk-v31.1.apk` to `Magisk-v31.1.zip` (keep a copy as `uninstall.zip` for rescue).
3. In TWRP: `adb push Magisk-v31.1.zip /sdcard/`, **Install**, select, swipe. Reboot System. Install the apk normally if the app is missing (`adb install Magisk-v31.1.apk`). Magisk card: Installed 31.1, Ramdisk Yes. Do not use "Direct install" from the app on this MTK device.
4. Magisk **Superuser** tab: switch on `com.skypane.satellite` (v31 has no pop-up prompt).
5. Magisk **Modules > Install from storage** > `skypane-echo-module-1.2.zip` > Reboot. (The installer aborts unless the device is crown, checkers or rook.)
6. Turn on the service by hand:
   ```powershell
   adb shell settings put secure enabled_accessibility_services com.skypane.satellite/com.example.ava.accessibility.MuteKeyService
   adb shell settings put secure accessibility_enabled 1
   ```
   (This replaces the whole list; read it first with `settings get secure enabled_accessibility_services` if others are on.)

Both 10A and 10B can be installed: part 4's watcher steps aside while the module is enabled and Magisk runs.

### Checks
- `adb shell dumpsys input | findstr /C:"gating"`, then look for `KeyLayoutFile: /vendor/usr/keylayout/gating.kl`.
- `adb shell dumpsys accessibility` lists MuteKeyService under Bound services.
- `adb shell ls -l /sys/devices/platform/amazon-gating/enable` shows `-rw-rw-rw-`.
- Logs: `/data/local/tmp/skypane_echo_vendor.log` (10A) or `/data/local/tmp/skypane_echo.log` (module).
- Test with a **real press**: `input keyevent KEYCODE_F12` does not reach the service.

---

## 11. Panel (built-in) or FreeKiosk, and other settings

- **Current: built-in panel** in Satellite 0.6.0+ as device owner (`com.skypane.satellite/com.skypane.kiosk.KioskAdminReceiver`). To switch from FreeKiosk: FreeKiosk > Advanced > **Remove Device Owner** (needs the kiosk PIN), remove every account in Settings > Accounts, then Voice's Update with **Switch the panel to Skypane Satellite** ticked.
- Satellite 0.6.3+ sets `stay_on_while_plugged_in=7` as device owner (undo: `adb shell settings put global stay_on_while_plugged_in 0`).
- **FreeKiosk alternative** (`.\5-Setup-FreeKiosk.ps1`): choose one panel, because while FreeKiosk is device owner Satellite can't be (its updates are no longer silent and the panel settings in Skypane Manager don't apply). The script uses the FreeKiosk **2.1.0** that comes with Skypane Voice (or downloads the same version) and checks its sha256 (`fd576edb...`), the same version Voice's Add Echo Show installs. It stops, changing nothing, if Satellite's built-in panel is already device owner. The script asks for a 4-digit PIN (twice), `<SKYPANE_PAGE>`, optional MQTT broker/user/password and device name = the panel id in Skypane Manager, grants WRITE_SETTINGS, and makes FreeKiosk device owner after a confirm. Undo only from FreeKiosk > Advanced > Remove Device Owner, or a wipe.
- Room-light dimming is Skypane Manager's job (Panels > the panel > Night and room light). Don't also use Satellite's brightness controls.
- **Android buttons:** Voice has an "Android buttons Hidden/Shown" row in the Show's Firmware group (gesture navigation overlays). Whether it was applied on our Show 8: **(unconfirmed)**.
- **Mic processing** (Voice speaker setting, Echo Show only, needs v0.7): our test device uses **Off** for whisper mode.

---

## 12. Verification

1. `.\1-Check-Device.ps1` (USB kit): crown, LineageOS 18.1-20261101, Satellite installed, mute service on. It also prints which app is device owner: **"Device owner: Skypane Satellite (the built-in Skypane panel)"** with the built-in panel, and it warns about a Satellite older than 0.7.0. Without the kit: `adb shell dumpsys device_policy | findstr KioskAdminReceiver` (a line means the built-in panel is owner).
2. Voice > Speakers: the Show is **online**.
3. Say the wake word and a question in one breath: purple ripples while listening, gold wave while answering.
4. Press mute: red light on, Voice shows it muted, the wake word is ignored. Press again: unmuted, and the next request is heard (mic fix works).
5. Unplug power for a few seconds (the mute button no longer powers off), wait 2 minutes, say the wake word without touching it.
6. `adb shell getprop ro.build.date` shows the 2026-11-01 build; `adb root` then `adb shell id` prints `uid=0`.

---

## 13. Troubleshooting and recovery

| Problem | Fix |
|---|---|
| `no devices` / `unauthorized` | Data cable, USB debugging on, tap Allow on the Show; `adb kill-server` and retry |
| `adb root` refused | Turn on Rooted debugging, or `adb shell settings put global adb_root 1` and reboot |
| Device owner fails | Remove every account in Settings > Accounts, try again |
| Speaker offline after an app update | Satellite 0.5.5+ restarts itself; older needs a reboot |
| Speaker drops and reconnects about every minute | Satellite 0.7.0; Skypane Voice 1.0 keeps the link up. Update the Show to 0.7.1 (section 9B step 6) |
| "different speaker" on the Speakers row after reinstalling Satellite | A reinstalled Satellite answers with a key of its own. Voice shows no **Set up again** button for a Show: remove this speaker, then add the Show again with the **Echo Show or Echo Spot (LineageOS)** tile (section 9B) |
| Mics silent after unmute | Startup service/module missing; re-run part 4. Restarting audioserver does not help |
| Mute button turns the screen off again after a LineageOS update | `/vendor` was replaced; re-run part 4 / Voice Reinstall; re-flash Magisk |
| Stuck at the LineageOS logo | Wait 10 minutes. Then TWRP (Volume Up at power-on), wipe Data/System/Cache, reinstall (section 7a) |
| Bootloop after Magisk | TWRP > flash `uninstall.zip`, or **Restore** your pre-Magisk boot backup (made on amonet 2.x). Restore that backup only if the ROM is still `lineage-18.1-20261101`; otherwise flash `uninstall.zip` or the `boot.img` from the installed zip. |
| Bootloop after a module | TWRP file manager / `adb shell`: delete `/data/adb/modules/skypane_echo` (or create `.../disable`), reboot |
| Hang at the vendor (Amazon) logo | Usually a boot image for the wrong amonet layout. Flash the plain `boot.img` from the installed ROM zip (v0.7): (1) on the PC, open the zip and extract `boot.img`; (2) boot TWRP and run `adb push boot.img /sdcard/`; (3) TWRP **Install > Install Image**, pick `boot.img`, choose the **Boot** partition only (never LK, Preloader or TEE), swipe, reboot. |
| Soft brick, data intact | TWRP > Restore a backup made under the **same** amonet generation |
| Hard brick (no TWRP) | The MT8163 bootrom exploit is in mask ROM, so amonet can rewrite partitions over USB; follow the crown unlock thread's UNBRICK section |
| Kiosk PIN forgotten (FreeKiosk) | Reset over adb as root: delete `/data/data/com.freekiosk/{shared_prefs,databases,files}/*`, reboot (`pm clear` is refused for a device owner) |

Never re-flash Fire OS and never let Fire OS update: the exploit is patched in newer builds.
Do not report ROM bugs to the XDA thread while Magisk is installed.

---

## 14. Sources
- XDA unlock thread (R0rt1z2, k4y0z): https://xdaforums.com/t/unlock-root-twrp-unbrick-amazon-echo-show-8-1st-gen-2019-crown.4766687/
- XDA ROM thread (amazon-oss): https://xdaforums.com/t/rom-unofficial-11-crown-lineageos-18-1-for-the-amazon-echo-show-8-2019.4766709/
- ROM releases: https://github.com/amazon-oss/releases/releases?q=crown (v0.7: https://github.com/amazon-oss/releases/releases/tag/lineage-18.1-crown-v0.7)
- Magisk: https://github.com/topjohnwu/Magisk/releases/tag/v31.1
- Google USB driver: https://developer.android.com/studio/run/win-usb
- FreeKiosk: https://github.com/RushB-fr/freekiosk/releases

[Back to the Guides index](../README.md)
