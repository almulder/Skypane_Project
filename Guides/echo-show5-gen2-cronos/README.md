# Echo Show 5 (2nd gen, 2021, "cronos"): from stock to Skypane Voice

This guide turns an Amazon Echo Show 5 (2nd generation, 2021, codename `cronos`) into a Skypane Voice speaker and wall panel. The unlock and LineageOS install follow the community XDA threads, which are the authority for those steps; this guide has those steps in our own words, then shows how Skypane Voice adds the Show over Wi-Fi, installs Skypane Satellite and fixes the mute button so it no longer turns the screen off. We did this on two cronos Shows. The second one was done from start to finish on 2026-12-27 on Windows 11, and sections 5 to 8 were updated from that run. Steps marked **(from the thread)** come from the XDA threads and we did not need or try them ourselves. Anything we could not confirm is marked **(unconfirmed)**.

[Back to the Guides index](../README.md)

Other Echo Show guides: [Echo Show 5 (1st gen, checkers)](../echo-show5-gen1-checkers/README.md), [Echo Show 8 (1st gen, crown)](../echo-show8-gen1-crown/README.md).

> **Warning.** This wipes the Show, replaces Amazon's software and can brick it. Alexa no longer works afterwards. If the XDA threads disagree with this guide, follow the threads.

Placeholders used below: `<SHOW5G2_IP>` (the Show's Wi-Fi address), `<SHOW5G2_SERIAL>` (its adb serial, as shown by `adb devices`), `<VOICE_URL>` (your Skypane Voice address), `<BACKUP_FOLDER>` (a folder on your PC for device backups). Keep passwords, PINs, Wi-Fi and MQTT logins in your password manager.

---

## 0. What this device is

| | |
|---|---|
| Name | Amazon Echo Show 5, **2nd generation**, released 2021 (release title: "Amazon Echo Show 5 (2021) (cronos)") |
| Model number | **C76N8S** (on the bottom label) |
| Codename | **cronos** (`ro.product.device`) |
| Amazon id | device type `A1XWJRHALS1REP` ("Amazon Echo Show 5 (2021 / 2nd Gen)"); the cronos exploit README also says "AEOCN" (meaning **(unconfirmed)**) |
| SoC | MediaTek MT8163 family: it is built from the same `amazon_mt8163.xml` manifest as the Echo Spot, Show 5 1st gen and Show 8. The exploit source has a `mt8163-cronos` branch; the unlock thread now links to `mt8163-echo-show` |
| Screen | 5.5" (same size class as the 1st gen); resolution **(unconfirmed)** |
| Buttons | Volume Up, Volume Down and the **mic mute (privacy) button** on top, plus a camera shutter slider. **There is no power button**: the mute button is the only key that sends Power |
| Mute hardware | Its own kernel driver **`gpio-privacy`** (`/sys/devices/platform/gpio-privacy`), not `amazon-gating` like the 1st gen and Show 8. The button is the input device **`gpio-privacy-button`** sending **KEY_POWER (116)**; a second device `gpio-privacy-state` reports `SW_MUTE_DEVICE`. The driver toggles the mute and the red light by itself on every press, short or long |
| USB | **Micro-USB**, needed for the unlock |

**How to tell it apart from the 1st gen (2019, "checkers"):** the bottom label says **C76N8S** on the 2nd gen and **H23K37** on the 1st gen. The 3rd gen (2023) has no unlock or LineageOS port we know of. In fastboot, `fastboot getvar product` says `CRONOS` ("Echo Show 5 2nd Generation - 2021"; the 1st gen says `CHECKERS`), and the unlock tool shows the same name. The 1st gen has its own kit (`checkers`); never run it on this Show. On LineageOS, `adb shell getprop ro.product.device` says `cronos`, and `adb shell getevent -lp | grep gpio-privacy` finds the button. **Never use checkers, crown or rook files on a cronos**: wrong files boot-loop or brick.

---

## 1. What you need

### Hardware
1. The Echo Show 5 (2nd gen) and its own power adapter.
2. A **micro-USB data cable**. Many only charge; in the thread a bad cable is a common reason the PC never sees the Show.
3. A Windows or Linux PC. We used Windows 11. A virtual machine does not work **(from the thread)**.
4. No case opening. This model has **no test point rescue**, so a bad brick is permanent **(from the thread)**.

### PC software
| What | Version | Where |
|---|---|---|
| Google platform-tools (adb, fastboot) | whatever winget installs (we used adb 1.0.41) | `winget install Google.PlatformTools`, or https://developer.android.com/tools/releases/platform-tools |
| Google USB driver | r13 | https://developer.android.com/studio/run/win-usb (keep the whole unzipped `usb_driver` folder). Use it if the Kindle Fire driver doesn't work |
| Amazon Kindle Fire USB driver | `kindle_fire_usb_driver.zip` | https://amzndevresources.com/firetablets/kindle_fire_usb_driver.zip (linked from Amazon's page https://developer.amazon.com/docs/fire-tablets/connecting-adb-to-device.html). Unzip it into a new folder, double-click the *Fire_Devices ABD drivers* file and go through the installer. The thread says to try this one first. Our PC already had both from earlier Echos. Windows used **this one** for our second Show in fastboot, and Google's for `adb` in TWRP |
| Python 3 + pyserial (Linux) | | Only for the kit's `boot-recovery.sh` / `boot-fastboot.sh` and repair scripts. The Windows unlock does not need it |
| XDA account (free) | | To download the unlock kit attachment |

### Files
We do not host the unlock kit or the ROM. Download them from their original pages.

| File | Version | Bytes | sha256 | Source |
|---|---|---|---|---|
| `lineage-18.1-20261101-UNOFFICIAL-cronos.zip` | LineageOS 18.1 (Android 11), tag **`lineage-18.1-cronos-v0.6`**, published 2026-11-01 | 485,219,984 | `45f5464ca6ec8b518a66d916de87d8865b73f03c77a487d21155cadcdfe9fa22` | https://github.com/amazon-oss/releases/releases/tag/lineage-18.1-cronos-v0.6 (size and hash from the release page) |
| `amonet-cronos-v2.0.2.zip` (unlock kit, includes TWRP) | **2.0.2**, the thread's current release on 2026-12-27 | 44,226,582 | `7d0139c3122f926e4c9cee62013077570aa8d6e1bb00fbd93721810a1a72972d` (from our own copy) | First post of the XDA cronos unlock thread **4772596** (XDA login needed), see section 13. If the top of that post names a newer "CURRENT RELEASE", use that. The file name must say **cronos** |
| `gpio-privacy-button.kl` | `key 116 F12` | 600 | `729d4c12b9b3ce7a57c245c0279a73a825fbf3eac736dbbb06ffb118c5f35bca` | Skypane USB setup kit `files\` (kit not published yet). Not needed for the Wi-Fi path: Voice writes the same line itself. The key mapping it holds is the single line `key 116 F12`, so you can create the file by hand if you need to |
| Skypane Satellite APK (`SkypaneSatellite-0.7.1.apk`) | 0.7.1 is what Skypane Voice 1.0 installs; 0.5.6, 0.6.0 and 0.7.0 were the versions installed on our Show earlier | 0.7.1: 40,911,871 | 0.7.1: `be433748c8910966655e175c2e6032a5e395c462f1c345bd65e2bd2ad42ee067` | Bundled in Skypane Voice; Voice installs it for you (section 8) |
| FreeKiosk APK (only if you choose FreeKiosk over the built-in panel) | 2.1.0 (Voice) | 31,109,562 | `fd576edb1a19f87e8b5378e8452669cc3312aa07ec8cb0996cd8b9623ad83112` | https://github.com/RushB-fr/freekiosk/releases |

**Which ROM build we tested:** both our Shows run LineageOS `18.1-20261101-UNOFFICIAL-cronos` (**v0.6**, build type `userdebug`). On the second one we checked that the zip's sha256 matches the one above before installing it.

The ROM's XDA thread: https://xdaforums.com/t/rom-unofficial-11-cronos-lineageos-18-1-for-the-amazon-echo-show-5-2021.4772598/ (section 6 follows its first post, read on 2026-12-27).

---

## 2. Before you start (do not skip)

1. **Keep the Show off Wi-Fi** while it still runs Amazon's software. Amazon patched the unlock in **Fire OS 6575.1 (NS65751/8848)**, and the Show can update itself. Versions before that should work **(from the thread)**. The block is in build **8848** only: the later builds 8851, 8890 and 8892 went back to the older bootloader, and the firebreak project reports unlocking them with this same v2.0.2 kit (we have not tried those builds). A future update can close it again, so still keep the Show off Wi-Fi. With a new Show, don't set it up at all: go straight to fastboot (section 5). The unlock tool checks this by itself: on a bootloader from 2026 or later it stops and changes nothing.
2. This wipes the Show and replaces Amazon's software; Alexa won't work afterwards.
3. **Never flash LK, Preloader, TZ or TEE** (bootloader partitions) yourself. On this model that brick is permanent. There are only two exceptions: the unlock kit's own installer (section 5, last paragraph), and Amazon's own update file if you go back to stock (section 12.5; read the warning there first).
4. In TWRP's Advanced Wipe tick only **Data, System and Cache**. Someone in the thread wiped everything and got stuck at the Amazon logo. **Format Data is part of the install on this model** (section 6); an earlier version of this guide wrongly said never to use it.
5. Read the cronos unlock thread and ROM thread completely. **If they disagree with this guide, follow them.**

---

## 3. Backup steps

**Want to keep this Show's own Amazon software?** The only moment for that is after the unlock (section 5) and before the wipe (section 6): in TWRP, **Backup** > tick Boot, System and Data > swipe, then copy it off the Show with the `adb pull` command in step 2 below. We did not do this on either Show **(unconfirmed)**; one person in the thread did not have enough space on the Show for it. Without it, the way back is a stock update file (section 12.5).

We have no backup of either cronos (no TWRP backup, no identity dump). These two can be made while it runs LineageOS (adapted from our Echo Spot procedure; cronos paths **(unconfirmed)**):

1. **Factory identity (serial, MAC addresses)**, Rooted debugging on, over **USB** (not Wireless debugging: `adb root` moves its port). The `/proc/idme` path is taken from the Spot and is **(unconfirmed)** on cronos, so check it first; if `ls` shows nothing or an error, stop and do not guess another path:
   ```
   adb root
   adb shell ls /proc/idme
   adb shell 'mkdir -p /sdcard/idme-save; for f in /proc/idme/*; do cat $f > /sdcard/idme-save/$(basename $f).txt; done'
   adb pull /sdcard/idme-save <BACKUP_FOLDER>\cronos-<SHOW5G2_SERIAL>\idme-save
   adb unroot
   ```
   Check that the folder on the PC holds several files that aren't empty.
2. **TWRP backup** **(unconfirmed on cronos)**: first check which recovery you get. After LineageOS is installed, the recovery partition may hold **Lineage Recovery** instead of TWRP (the cronos device tree builds its own recovery image, `BOARD_RECOVERYIMAGE_PARTITION_SIZE` in `BoardConfig.mk`, and LineageOS replaces recovery when "Update recovery" is on). Open recovery (section 5, buttons after the unlock) and look at the screen. If it is **TWRP**: Backup > tick Boot, System, Data > swipe, then copy it off the Show:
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
2. Get both USB drivers from section 1. Run the installer in the Kindle Fire driver zip, and unzip Google's (for example to `Downloads\usb_driver_r13-windows`). Google's has no installer; if Windows needs it, point at it by hand (section 5, "The tool keeps waiting").
3. Only for the USB setup kit scripts (the kit is **not published yet**, so skip this step): open PowerShell in the kit's setup folder, then
   ```
   Set-ExecutionPolicy -Scope Process Bypass
   Get-ChildItem *.ps1, *.psm1 | Unblock-File
   ```

---

## 5. Unlock and TWRP

This is the first post of XDA thread **4772596** in our own words, as we did it on 2026-12-27 with kit v2.0.2.

> **WARNING, permanent brick.** After the Show's 10-second countdown, nothing may be interrupted: no unplugging, no buttons, no PC going to sleep. This model can't be rescued. Never use the `checkers`, `crown` or `rook` files on it.

1. Download `amonet-cronos-v2.0.2.zip` from the first post of the thread and check it (value in section 1):
   ```
   Get-FileHash .\amonet-cronos-v2.0.2.zip -Algorithm SHA256
   ```
   If it doesn't match, delete it and download it again; don't run it. That value is for v2.0.2 only, so a newer kit has a different one.
2. Install the Amazon Kindle Fire USB driver, or Google's USB driver if that one doesn't work.
3. Unzip the kit into a new, empty folder and open its `amonet` folder.
4. Double-click **`fastbrick.bat`** (Linux: `./fastbrick.sh` in a terminal). It says *Make sure device is in fastboot mode and connected!* and waits.
5. If the Show is on, unplug its power first. Hold **all three top buttons** (Volume Up, Volume Down, Mute), connect its own power adapter while you hold them, and keep holding until the screen says **`=> FASTBOOT mode...`**. If the Amazon logo comes up instead, unplug the power and try again.
6. Connect the micro-USB cable to the Show and the PC. The tool finds the Show by itself.
7. **Read what it says before you answer.** Ours said:
   ```
   Detected: CRONOS - Echo Show 5 2nd Generation - 2021
   LK build: 44072a3-20240709_162755
   Will use payload: fastbrick.img
   ```
   It must say **CRONOS**. The tool does not stop on a wrong name by itself. The date in the LK build must be before 2026.
8. Make sure both cables sit firmly and the PC won't go to sleep, then type **YES** and press Enter. (On Windows, lowercase `yes` starts it too.)
9. The Show counts down 10 seconds, then the unlock runs. The PC says *Exploit most likely successful!* That does **not** mean it is finished. Leave everything plugged in for up to five minutes. **No TWRP after that? Still don't unplug anything or press a button.** Note what the screen says and ask in the thread first.
10. The Show restarts into **TWRP** by itself. If it asks, swipe to **allow modifications** **(unconfirmed on cronos)**.
11. Optional check from the PC: `adb devices` shows `<SHOW5G2_SERIAL>  recovery`.

**Buttons after the unlock** **(from the thread)**. The unlock changes them; holding all three no longer opens fastboot:
- **TWRP:** plug in the power, then hold only **Volume Up**.
- **Hacked fastboot:** plug in the power, then hold only **Volume Down**.
- **USB repair mode:** hold only **Mute + Volume Down** while plugging in the power, with USB connected. The screen stays black. Never write TEE1, LK or Preloader there.

**If something goes wrong** (from the thread and the kit's own messages):
- **The tool keeps waiting:** try another micro-USB cable first (one person needed a fifth one), then the driver. In Device Manager, a Show without a driver is expected to appear as **Android** with a yellow mark. The steps below come from our 1st gen guide; the cronos has the same USB id there (`VID_0BB4&PID_0C01`), but we did not need them on it:
  1. Right-click **Android** > **Update driver** > **Browse my computer for drivers** > **Let me pick from a list of available drivers on my computer**.
  2. If it shows device types, pick **Show All Devices** > **Next**.
  3. **Have Disk...** > **Browse...** > open `android_winusb.inf` in the complete, unzipped `usb_driver` folder > **OK**.
  4. Pick **Android Bootloader Interface** > **Next** > **Yes** to the warning. If it is missing, untick *Show compatible hardware*.

  If the PC doesn't see the Show once TWRP is open, do the same again and pick **Android ADB Interface**.
- **"The exploit has been patched on this firmware version":** the Show has Amazon's fix (section 2, item 1). It can't be unlocked while it has that bootloader, and nothing was changed.
- **"Device mismatch detected!":** wrong kit. Check that yours says cronos.
- **It says CHECKERS on a C76N8S:** seen after an interrupted unlock or a failed update. Don't run the checkers kit; ask in the thread.
- **"eMMC is in permanent read-only mode!":** the Show's storage is worn out. It can't be unlocked.
- **Stuck at "USB Transferring":** don't unplug it on a guess; ask in the thread.
- **Hacked fastboot works but TWRP doesn't open:** see section 12.3.

Already unlocked with an older kit? Don't run the tool again. Install the newer cronos kit's zip in TWRP **(from the thread)**. That zip rewrites the bootloader, so use only the whole, unchanged zip, don't touch the power or USB until the Show restarts into TWRP by itself, and don't do it without a reason.

---

## 6. Install LineageOS 18.1 (v0.6)

These are the steps of the ROM thread's first post, in our own words. **This erases the Show, including Amazon's software** (section 3 if you want a copy first). Keep power and USB plugged in.

1. On the PC, check the zip:
   ```
   Get-FileHash -Algorithm SHA256 .\lineage-18.1-20261101-UNOFFICIAL-cronos.zip
   ```
   Must be `45F5464CA6EC8B518A66D916DE87D8865B73F03C77A487D21155CADCDFE9FA22`.
2. In TWRP: **Wipe > Format Data**, type `yes`, tap the **check mark** at the bottom right.
3. **Wipe > Advanced Wipe**, tick only **Data, System and Cache**, swipe. Don't reboot: the Show has no system now.
4. Leave TWRP open and copy the zip to the Show (about half a minute):
   ```
   adb push lineage-18.1-20261101-UNOFFICIAL-cronos.zip /sdcard/
   ```
   Optional: `adb shell sha256sum /sdcard/lineage-18.1-20261101-UNOFFICIAL-cronos.zip` must show the same value as step 1.
5. In TWRP: **Install**, pick the zip in `/sdcard`, swipe. Wait until it is finished. If TWRP offers its own app, choose **Do Not Install**.
6. **Before you reboot:** **Wipe > Format Data** once more, type `yes`, tap the check mark. Our second Show restarted before this step. LineageOS started fine without it, but it is one of the thread's steps. If yours restarts early too, go back and do it **before** section 7, because it erases your setup.
7. **Reboot > System**. The first start can take 3-5 minutes.

Note: `2-Install-LineageOS.ps1` in the USB setup kit does **not** know cronos (it only has checkers, crown, rook), so do this step by hand.

---

## 7. First boot settings on the Show

1. Welcome screens: language and **Wi-Fi**; skip the rest. **Add no account** (an account stops the panel app from becoming device owner; this happened to us on a Show 8).
2. Give the Show a fixed DHCP address in the router; write down `<SHOW5G2_IP>`.
3. **Settings > About tablet**, tap **Build number** 7 times.
4. **Settings > System > Advanced > Developer options**:
   - **Wireless debugging**: on (this is how Voice reaches the Show; every LineageOS 18.1 Echo uses pairing code + TLS + a changing port).
   - If it asks whether to allow Wireless debugging on this network, allow it.
   - **Rooted debugging**: on. Voice needs it for the mute key (section 9). Only the system can flip this switch; neither Voice nor adb can.
   - **USB debugging**: on if you also use a cable.
5. Things normal on this ROM: the **mute button acts as Power** (screen goes off) until section 9; SELinux is **Permissive** (don't keep sensitive data on it).
6. Optional check with the USB setup kit, which is **not published yet**, so skip this if you don't have it (works over USB or after `adb connect`; changes nothing):
   ```
   .\1-Check-Device.ps1
   ```
   Expect `Model: Echo Show 5 (2nd gen) (codename 'cronos')`, Android 11, LineageOS `18.1-20261101-UNOFFICIAL-cronos`, Build type `userdebug`. It will say "Hardware mute switch: no", because it only looks for `amazon-gating`, not `gpio-privacy`. That is expected. It also prints which app is device owner (**none** before section 8; **Skypane Satellite** once the built-in panel is set up) and warns about a Skypane Satellite older than 0.7.0, which had no encryption.

---

## 8. Add it in Skypane Voice

The USB setup scripts 3 and 5 refuse a cronos (`Assert-SupportedEcho` allows only crown, checkers, rook). The cronos path is **Voice's "Echo Show or Echo Spot (LineageOS)"** Wi-Fi setup (Voice dev.59+, cronos tested in dev.61/62; use **Skypane Voice 1.0 or newer**, which installs Satellite 0.7.1). This is how our Shows were added on 2026-12-08 and 2026-12-27.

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
The USB setup kit is **not published yet**, so use 9A. Without the kit, do it like this over USB, with Skypane Satellite installed and Rooted debugging on. It writes the same key file as 9A step 5, but skips the checks in 9A steps 2 and 4 **(typed by hand: unconfirmed)**:
```
adb root
adb shell "mkdir -p /data/system/devices/keylayout && chown system:system /data/system/devices /data/system/devices/keylayout && chmod 775 /data/system/devices /data/system/devices/keylayout && chcon u:object_r:system_data_file:s0 /data/system/devices /data/system/devices/keylayout"
adb shell "echo 'key 116 F12' > /data/system/devices/keylayout/gpio-privacy-button.kl"
adb shell "cd /data/system/devices/keylayout && chmod 644 gpio-privacy-button.kl && chown system:system gpio-privacy-button.kl && chcon u:object_r:system_data_file:s0 gpio-privacy-button.kl"
adb unroot
adb shell settings get secure enabled_accessibility_services
```
If the last command prints `null` or nothing, run the first line below as it is. If it prints other services, put them
in front, separated by `:`, so they stay on.
```
adb shell settings put secure enabled_accessibility_services com.skypane.satellite/com.example.ava.accessibility.MuteKeyService
adb shell settings put secure accessibility_enabled 1
adb shell sync
adb reboot
```
Then check it with section 11, step 2.

With the kit, it is one script. We ran it once on 2026-12-08, before Voice dev.62 existed:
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
Wait 10 minutes. Then open TWRP (Volume Up only, after plugging in the power) and do section 6 again from step 2.

### 12.3 Getting into TWRP or fastboot
- Use the buttons under "Buttons after the unlock" in section 5.
- **TWRP doesn't open, but hacked fastboot does** **(from the thread)**: connect USB, then from the kit's `amonet` folder:
  ```
  bin\fastboot.exe flash recovery bin\twrp.img
  bin\fastboot.exe reboot recovery
  ```
- **Buttons don't work?** The kit has two scripts that ask an already unlocked Show to open TWRP or fastboot (Linux;
  read from the scripts, we have not used them **(unconfirmed)**):
  1. Install Python 3 and pyserial. On Ubuntu or Debian: `sudo apt install python3 python3-serial`.
  2. Unplug the Show's power. Open a terminal in the kit's `amonet` folder and run `sudo ./boot-recovery.sh` for TWRP,
     or `sudo ./boot-fastboot.sh` for hacked fastboot. It says *Waiting for preloader*.
  3. Connect the USB cable, then plug in the power without holding any button. The script sends its request by itself
     when the Show starts.
- If recovery opens as **Lineage Recovery** instead of TWRP, flash nothing with it until you have TWRP back **(unconfirmed on cronos)**.

### 12.4 Hard brick
This model has no test point rescue, so some bricks are permanent. If the Show was unlocked with kit 2.0.0 or newer, the USB repair mode in section 5 may still answer. Get help in the unlock thread **(4772596)** before you write anything, never write TEE1, LK or Preloader, and never use another model's files **(from the thread)**.

### 12.5 Back to stock Fire OS
> **WARNING, permanent brick.** Amazon's update file also writes the bootloader. On this model a failed or interrupted
> write can brick the Show for good. Keep the power and USB connected and touch nothing until TWRP says it is done.

Before you start, read what the cronos unlock thread (section 13) says about going back to stock. If it differs from the steps here, follow the thread.

**(From the thread; we have not done this.)** If you made a TWRP backup of Amazon's software, restore it in TWRP. Otherwise:
1. Download Amazon's update for `cronos`. The newest on 2026-12-28 is Fire OS 6575.1 (NS65751/**8892**), 1,383,608,166 bytes:
   https://d1s31zyz7dcc2d.cloudfront.net/2026/12/7/5f31a6aa-3f46-4927-9859-92cdbe4675a2/update-kindle-cronos-NS65751_user_8892_0013759593604.bin
   (all builds: https://ftvdb.com/echo/firmware/com.amazon.cronos.android.os/). **Never use build 8848**: its bootloader
   is from 2026 and the Show could not be unlocked again. The file name must say `cronos`. Check it:
   ```
   Get-FileHash .\update-kindle-cronos-NS65751_user_8892_0013759593604.bin -Algorithm SHA256
   ```
   Must be `6319B535A11CBAB4D8D2A3331C894698F7DD80796FB5029547D9DCC70A621C03`. Then rename it from `.bin` to `.zip`.
2. Open TWRP and copy the file to the Show:
   `adb push update-kindle-cronos-NS65751_user_8892_0013759593604.zip /sdcard/`
3. **Wipe**, swipe to **Factory Reset**, then **Install** the file. Leave the power and USB connected and touch nothing
   until TWRP says it is done.
4. Reboot. The first start takes a while.

Keep the Show off Wi-Fi afterwards if you may want to unlock it again: it can update itself, and a future update can block the unlock (section 2, item 1).

One person who did this found the Show restarting into TWRP now and then.

---

## 13. Sources
- XDA cronos unlock thread (Rortiz2), read 2026-12-27: https://xdaforums.com/t/unlock-root-twrp-unbrick-amazon-echo-show-5-2nd-gen-2021-cronos.4772596/
- XDA cronos ROM thread, read 2026-12-27: https://xdaforums.com/t/rom-unofficial-11-cronos-lineageos-18-1-for-the-amazon-echo-show-5-2021.4772598/
- ROM release: https://github.com/amazon-oss/releases/releases/tag/lineage-18.1-cronos-v0.6 (older: v0.1 2025-12-20 .. v0.5 2026-10-14)
- Exploit source: https://github.com/R0rt1z2/amonet/tree/mt8163-echo-show
- Device tree: https://github.com/amazon-oss/android_device_amazon_cronos (branch `lineage-18.1`), vendor: https://github.com/amazon-oss/android_vendor_amazon_cronos
- Kernel: https://github.com/amazon-oss/android_kernel_amazon_mt8163; manifest: https://github.com/amazon-oss/local_manifests (`lineage-18.1`)
- Google USB driver: https://developer.android.com/studio/run/win-usb
- FreeKiosk: https://github.com/RushB-fr/freekiosk/releases

[Back to the Guides index](../README.md)
