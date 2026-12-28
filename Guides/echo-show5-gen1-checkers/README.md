# Echo Show 5 (1st gen, 2019, "checkers"): from stock to Skypane Voice

This guide turns an Amazon Echo Show 5 (1st generation, 2019, codename `checkers`) into a Skypane Voice speaker and wall panel. You unlock the bootloader with the community amonet tool (no case opening), install the community LineageOS 18.1 build, then add the Show to Skypane Voice, which installs Skypane Satellite and sets up the mute button, red light and panel. We did this on two Show 5 (1st gen) units. Anything we could not confirm is marked **(unconfirmed)**.

[Back to the Guides index](../README.md)

Other Echo Show guides: [Echo Show 5 (2nd gen, cronos)](../echo-show5-gen2-cronos/README.md), [Echo Show 8 (1st gen, crown)](../echo-show8-gen1-crown/README.md).

> **Warning.** This wipes the Echo, voids the warranty and can brick it. Alexa no longer works afterwards. If the XDA threads linked below disagree with this guide, follow the threads.

Placeholders used below: `<SHOW5_IP>` (the Show's Wi-Fi address), `<SHOW5_SERIAL>` (its adb serial, as shown by `adb devices`), `<SKYPANE_PAGE>` (your Skypane panel address, like `http://<SKYPANE_IP>/`), `<DOWNLOADS>` (your Downloads folder), `<BACKUP_FOLDER>` (a folder on your PC for device backups). Keep passwords, PINs and MQTT logins in your password manager, never in notes or scripts.

---

## 0. What this device is

| | |
|---|---|
| Name | Amazon Echo Show 5, **1st generation**, released 2019 |
| Model number | **H23K37** |
| Codename | **checkers** (Amazon device type id `A4ZP7ZC4PI6TO`) |
| SoC | MediaTek **MT8163** |
| RAM | 512 MB (half of the Show 8) |
| Screen | 5.5", 960x480, density 195 |
| Mics | 2 (one TLV320ADC3101 codec) |
| Buttons | 3 on top: Volume Up, Volume Down, Mute (plus a sliding camera shutter, which is not a button) |
| Port | micro-USB on the back, plus the power input (round barrel **(unconfirmed)**) |

**How to tell it apart from the 2nd gen (2021, "cronos"):** the model number on the bottom label says H23K37 for the 1st gen. If you can already reach fastboot, `fastboot getvar product` says `CHECKERS` (cronos says `CRONOS`). Once on LineageOS, `adb shell getprop ro.product.device` says `checkers`. Never use cronos or crown (Show 8) files on a checkers: same file names and sizes, different contents, and the wrong one boot-loops or bricks.

---

## 1. What you need

### Hardware
1. The Echo Show 5 (1st gen) and **its own power adapter**.
2. A **micro-USB data cable** (some only charge). Both the USB cable and the power stay plugged in during the unlock.
3. A Windows 10 or 11 PC where you are an administrator.
4. No case opening and no test points for a normal unlock. A teardown is only for a hard unbrick (section 12).

### PC software
| What | Version we used | Where it comes from |
|---|---|---|
| Google platform-tools (adb, fastboot) | fastboot 37.0.1 | `winget install Google.PlatformTools`, or https://developer.android.com/tools/releases/platform-tools |
| Google USB driver | r13 (`usb_driver_r13-windows`) | https://developer.android.com/studio/run/win-usb. Keep the **whole** unzipped `usb_driver` folder (`android_winusb.inf`, both `.cat` files, `source.properties`, `amd64\` and `i386\`): the INF needs the co-installer DLLs in those two subfolders, so the INF alone fails at *Have Disk...* |
| Amazon Kindle Fire USB driver (optional) | `kindle_fire_usb_driver.zip` | https://amzndevresources.com/firetablets/kindle_fire_usb_driver.zip (linked from Amazon's page https://developer.amazon.com/docs/fire-tablets/connecting-adb-to-device.html). Unzip it into a new folder, double-click the *Fire_Devices ABD drivers* file and go through the installer. It was downloaded during the second unit's unlock, but whether it was actually needed is **(unconfirmed)**. One Windows 11 user reported needing the Fire driver, and that its installer may "fail" but work after a reboot. Try the Google driver first. |
| An XDA forum account (free) | | Needed to download the amonet attachment |

### Files
We do not host the unlock tool or the ROM. Download them from their original pages and check the sha256.

| File | Version | Bytes | sha256 | Official source |
|---|---|---|---|---|
| `amonet-checkers-v2.0.2.zip` | 2.0.2 | 63,615,934 | `4d047f4045fb6c9954076a3721a7a48e9a37a7d679bac97e326d7bf987bf0cc9` | First post of the XDA thread "[UNLOCK][ROOT][TWRP][UNBRICK] Amazon Echo Show 5 1st Gen - 2019 (checkers)": https://xdaforums.com/t/unlock-root-twrp-unbrick-amazon-echo-show-5-1st-gen-2019-checkers.4762900/ (the thread's current release on 2026-12-11) |
| `lineage-18.1-20261101-UNOFFICIAL-checkers.zip` | LineageOS 18.1 (Android 11), Build 9, tag `lineage-18.1-checkers-v0.9`, built 2026-11-01 by r0rt1z | 482,315,042 | `7ec3016e2c848cade7fc62a998e0bc89f4b2f49733ce892c8c0087ddcd5c88cd` | https://github.com/amazon-oss/releases/releases/tag/lineage-18.1-checkers-v0.9 (matches the published hash, checked 2026-12-11) |
| TWRP | bundled in the amonet zip as `bin\twrp.img`, built from R0rt1z2's `twrp_device_amazon_checkers` (branch `twrp-5.1`, landscape). Exact TWRP version string **(unconfirmed)** | inside the amonet zip | | |
| Skypane Satellite APK | **0.7.1** is what Skypane Voice 1.0 installs (the USB setup kit installs the same copy, the one that comes with Skypane Voice) | 0.7.1: 40,911,871 | 0.7.1: `be433748c8910966655e175c2e6032a5e395c462f1c345bd65e2bd2ad42ee067` | Bundled in Skypane Voice; Voice installs it for you (section 8B) |
| FreeKiosk APK (only if you use FreeKiosk instead of Satellite's built-in panel) | 2.1.0 (Voice, and USB setup script 5) | 31,109,562 | `fd576edb1a19f87e8b5378e8452669cc3312aa07ec8cb0996cd8b9623ad83112` | https://github.com/RushB-fr/freekiosk/releases |
| Skypane USB setup kit (optional, older path) | scripts `1-Check-Device.ps1` .. `5-Setup-FreeKiosk.ps1`, `SkypaneSetup.psm1`, `files\` | | | **Not published yet**; use the Wi-Fi path (8B) and the manual commands. Only needed for the USB path (8A, section 9). The Wi-Fi path (8B) needs no kit. |

**Firmware note:** fastbrick refuses any device whose bootloader build (`lk_build_desc`) is from 2026 or later ("exploit patched, device not modified"). The XDA thread itself says the exploit is **patched in Fire OS 6575.1 (NS65751/8848)**. Our first test Show was on **Fire OS 6.5.7.5** and unlocked fine with v2.0.2; v2.0.1 said **"Device mismatch detected"** on its 2024-07-09 bootloader. amonet 2.0.2 has a special payload for bootloader build `44072a3-20240709_170103` (`bin\fastbrick-20240709.img`) and a default one for everything else (`bin\fastbrick.img`). The script picks it for you.

---

## 2. Before you start (do not skip)

1. **Keep the Echo off Wi-Fi** while it still runs Amazon's software. A Fire OS update can patch the exploit. If it is already on Wi-Fi, forget the network in its settings or turn off the router's 2.4/5 GHz for it.
2. **Patched firmware:** the XDA thread's first post says the exploit was **patched in Fire OS 6575.1 (6.5.7.5.1, NS65751/8848)**: do not update the device if you plan to unlock it, and **boot directly into fastboot mode**. So don't start Fire OS to look around. Go straight to fastboot with the 3-button hold (section 5 step 5). fastbrick's own `lk_build_desc` check is the safe test: on a patched (2026 or later) bootloader it stops and leaves the Echo untouched. Reading the version in Fire OS (Settings > Device options > About, exact menu may differ) is optional, and only with Wi-Fi already off.
3. Know the risks: this wipes the Echo, voids the warranty, and can brick it. The Echo can't use Alexa afterwards. Going back to stock needs a stock image or your own TWRP backup from step 5.11 (section 12.5).
4. **Never flash LK, Preloader, TZ or TEE** (bootloader partitions) by hand, not even in USBDL mode. That bricks the Echo for good. Only two things may write them: the amonet kit's own tools (section 5 and section 12.4), and Amazon's own update file if you go back to stock (section 12.5; read the warning there first). The files `bin\preloader.img`, `bin\lk.bin`, `bin\tz.img` and `bin\tee-payload.bin` in the amonet folder are exactly these: **never** `fastboot flash` or `dd` them by hand. And `amonet-checkers-v2.0.2.zip` is itself a TWRP-installable zip that rewrites preloader, lk, tz, the payload, TWRP and misc: only install it in TWRP to install or upgrade amonet as the XDA thread says, never "just to try something".
5. Never use TWRP's **Format Data**. In Advanced Wipe tick **Data, System and Cache** (Dalvik/ART Cache is optional and harmless), **nothing else**. Wiping more can brick it.

---

## 3. Backup steps

We took no TWRP backup and no identity dump on either of our checkers units. We recommend both for the next one (procedure adapted from our Echo Spot install; checkers paths **(unconfirmed)**). The backups happen at two different points in the install, **not now**:

1. **Stock TWRP backup: section 5, step 11**, right after the unlock and **before** the wipe in section 6. Without a stock Fire OS image, this backup is the only way back to stock. Don't skip it.
2. **Factory identity (serial, MAC addresses): section 7, step 7**, once LineageOS runs with Rooted debugging on:
   ```
   adb root
   adb shell 'mkdir -p /sdcard/idme-save; for f in /proc/idme/*; do cat $f > /sdcard/idme-save/$(basename $f).txt; done'
   adb pull /sdcard/idme-save <BACKUP_FOLDER>\checkers-<SHOW5_SERIAL>\idme-save
   adb unroot
   ```
3. Keep these backups **private** (never in a public repo or share). They hold personal data (serials, MACs, Wi-Fi settings).
4. Keep your copies of the amonet zip and the LineageOS zip. They are your recovery kit.

---

## 4. Get the PC ready

1. Open PowerShell and install adb and fastboot:
   ```
   winget install Google.PlatformTools
   ```
   Close PowerShell and open a new window so it finds `adb`. If winget says *Access is denied* while updating, adb is running in the background: `adb kill-server` and try again, or carry on with the adb you have.
2. Download Google's USB driver (https://developer.android.com/studio/run/win-usb) and unzip it, for example to `<DOWNLOADS>\usb_driver_r13-windows`. You install it in step 5.6.
3. Only for the USB setup kit: open PowerShell in the kit's setup folder (File Explorer > setup folder > type `powershell` in the address bar > Enter), then allow the scripts for this window only:
   ```
   Set-ExecutionPolicy -Scope Process Bypass
   Get-ChildItem *.ps1, *.psm1 | Unblock-File
   ```

---

## 5. Unlock with amonet (fastbrick) and get TWRP

This is how it was done on both of our Shows. No case opening.

1. Sign in to XDA, open the checkers unlock thread (link in section 1) and download **`amonet-checkers-v2.0.2.zip`** (or newer) from the first post. Check the sha256:
   ```
   Get-FileHash .\amonet-checkers-v2.0.2.zip -Algorithm SHA256
   ```
   It must be `4D047F40...BF0CC9` (full value in section 1).
2. Unzip it into a **new, empty folder** (not the setup folder). You get `amonet\` with `fastbrick.bat`, `fastbrick.ps1`, `bin\` and so on.
3. Unplug the Echo's power. Plug the micro-USB cable into the Echo's back and into the PC.
4. Open **PowerShell as administrator** in the `amonet` folder and start the tool. It waits for the Echo:
   ```
   .\fastbrick.bat
   ```
5. On the Echo, **hold all three top buttons (Volume Up, Volume Down, Mute)** and plug the power back in. Keep holding until the screen says `=> FASTBOOT mode...`.
6. **First time only, the driver.** Open Device Manager. The Echo shows as **Android** with a yellow mark (USB `VID_0BB4&PID_0C01`; Windows error "code 28", no driver). Google's driver doesn't list the Echo's id, so point at it by hand:
   1. Right-click **Android** > **Update driver** > **Browse my computer for drivers** > **Let me pick from a list of available drivers on my computer**.
   2. If it shows device types, pick **Show All Devices** > **Next**.
   3. **Have Disk...** > **Browse...** > open `usb_driver\android_winusb.inf` from the unzipped driver > **OK**. The INF must sit in the complete `usb_driver` folder (with `amd64\` and `i386\` next to it).
   4. Pick **Android Bootloader Interface** > **Next** > **Yes** to the warning. If the entry is missing, untick *Show compatible hardware*.

   Device Manager now shows **Android Bootloader Interface** without a yellow mark. (On our second unit the driver was fixed by hand and the Kindle Fire driver was downloaded at the same time; which one was used there is **(unconfirmed)**.)
7. What fastbrick does before it writes anything:
   - it **shows** the detected product (`Detected: CHECKERS - Echo Show 5 1st Generation - 2019`). It does **not** stop on a wrong product (it even carries on with "Unknown device"), so **check yourself that it says `CHECKERS`** before you type YES. The payload itself refuses a wrong device with **"Device mismatch detected!"**;
   - it stops if the bootloader is already unlocked;
   - it reads `lk_build_desc`: a 2026 or newer build means patched, it stops and the Echo is untouched;
   - it picks the matching payload image.
8. When it asks, **type `YES`**. Then don't touch anything and don't unplug anything. It flashes the payload (`fastboot flash brick <image>`), may retry a few times, and can take **up to 5 minutes**. The PowerShell window then says **"Exploit most likely successful!"**, **"Please wait until the process finishes and DO NOT INTERRUPT IT"** and **"Press any key to exit"**. Closing that window is fine, but **leave the Echo plugged in** (USB and power) and wait for **TWRP** to appear on its screen. If TWRP hasn't appeared after about 5 minutes, hold **Volume Up** and replug the power **(unconfirmed on checkers for this moment)**. How our second unit reached TWRP is not recorded.
9. TWRP's first screen: **Swipe to Allow Modifications**.
10. Check from the PC (TWRP enumerates as Google ADB, `VID_18D1&PID_4EE2`; Windows may want the same driver again as **Android ADB Interface**):
    ```
    adb devices
    ```
    Expect `<SHOW5_SERIAL>  recovery`.
11. **Back up the stock system now, before section 6 wipes it.** Without a stock Fire OS image this is your only way back to stock (recommended; we did not do it on either unit):
    1. TWRP > **Backup** > tick **Boot**, **System** and **Data** > swipe. Wait for *Backup Completed*.
    2. Copy it off the Echo, because the wipe in section 6 erases it:
       ```
       adb pull /data/media/0/TWRP <BACKUP_FOLDER>\checkers-<SHOW5_SERIAL>\twrp-stock
       ```
    3. Check the folder on the PC isn't empty before you go on. The TWRP backup path on checkers is **(unconfirmed)**; if `adb pull` finds nothing, `adb shell ls /data/media/0/TWRP /sdcard/TWRP` shows where it went.

**Button combos after the unlock:**
- TWRP: hold **Volume Up** while plugging in power.
- Fastboot (unlocked): hold **Volume Down** while plugging in power (a third-party guide says Mute; the XDA thread says Volume Down, trust the thread).
- Preloader USBDL (amonet 2.x, for unbricking): hold **Mute + Volume Down** while plugging in power, USB connected.

Windows doesn't see the Echo? Check Device Manager while the Echo shows FASTBOOT; a yellow mark means the driver isn't on yet. Another adb window or app can also grab it: `adb kill-server` and try again.

---

## 6. Install LineageOS 18.1 (Build 9)

Official steps from the amazon-oss ROM thread (by bengris32 and R0rt1z2): reboot to TWRP, wipe Data, System and Cache, flash the ROM, reboot. No GApps, no separate boot image. ROM thread: https://xdaforums.com/t/rom-unofficial-11-checkers-lineageos-18-1-for-the-amazon-echo-show-5-2019.4763475/

0. Done section 5 step 11 (stock backup copied to the PC)? This step erases it from the Echo.
1. In TWRP: **Wipe > Advanced Wipe**, tick **Data, System and Cache** (Dalvik/ART Cache optional, it is harmless; **nothing else**), swipe. **Never Format Data**.
2. Back to the main menu: **Advanced > ADB Sideload**, swipe to start. `adb devices` now says `sideload`.
3. On the PC, either:
   - with the USB setup kit's script (downloads the zip if needed and checks its sha256 first):
     ```
     .\2-Install-LineageOS.ps1 -Model checkers
     ```
     Type `y` when it asks.
   - or by hand (what we did on 2026-12-11/12):
     ```
     adb sideload <DOWNLOADS>\lineage-18.1-20261101-UNOFFICIAL-checkers.zip
     ```
   The zip's installer refuses any device that isn't `checkers`, and TWRP checks its OTA signature, so a wrong or damaged zip fails instead of flashing. adb may stop around 47% with `adb: failed to read command: Success`, or print `Total xfer: 1.00x`; both are normal.
4. TWRP shows **ADB Sideload Complete** and the log ends with **script succeeded** (about 5 minutes). If it offers to install the TWRP app, choose **Do Not Install**.
5. Tap **Reboot > System**. The first start takes **3 to 5 minutes** (wait up to 10). Don't pull the power.

Updates later: flash a newer checkers zip over the top in TWRP without wiping. The in-ROM updater finds nothing for checkers; there is no OTA stream.

**If the first boot loops:** follow section 12.2 (wipe Data, System and Cache again, sideload again). Still looping: ask in the ROM thread. Do **not** use Format Data on your own (see 12.2).

---

## 7. First boot settings on the Echo

1. Go through LineageOS's welcome screens: language and **Wi-Fi**; skip everything else. **Don't add any account** (a Google account stops the panel app or FreeKiosk from becoming device owner).
2. Give the Echo a fixed address (DHCP reservation) in your router. Write down `<SHOW5_IP>`.
3. **Settings > About tablet**, tap **Build number** 7 times.
4. **Settings > System > Advanced > Developer options**:
   - **USB debugging**: on.
   - **Rooted debugging**: on (needed for the mute button and red light; the ROM is `userdebug`, so `adb root` works).
   - **Wireless debugging**: on, only if you add the Show in Voice over Wi-Fi (section 8B). Voice turns it off again at the end if you leave that tick on.
   - Network adb on port 5555 is also on by default since Build 5; our second unit answers on `<SHOW5_IP>:5555`.
5. With USB plugged in, the Echo asks **Allow USB debugging?**: tick **Always allow from this computer**, tap **Allow**.
6. Optional check with the USB setup kit (changes nothing):
   ```
   .\1-Check-Device.ps1
   ```
   Expect: Model `Echo Show 5 (1st gen, 2019) (codename 'checkers')`, Android 11, LineageOS `18.1-20261101-UNOFFICIAL-checkers`, Build type `userdebug`, Hardware mute switch: yes (red light), adb root should work.
7. **Save the factory identity** (identity dump, section 3 item 2) now that LineageOS runs with Rooted debugging on.

Things that are normal on this ROM: the **Mute button acts as the Power button** until section 9; battery always shows 100%; deep sleep disabled; SELinux **Permissive** (don't keep sensitive data on it); sound mostly from the bottom speaker; mics are quiet-ish; 32-bit ROM.

---

## 8. Install Skypane Satellite and add it to Skypane Voice

Two ways. The current path is **8B** (Voice does everything over Wi-Fi). The older USB path **8A** is what our first test unit used.

### 8A. USB, setup scripts (2026-11-29 test run)
1. ```
   .\3-Install-Satellite.ps1
   ```
   It disables the old Ava app if present, installs the Skypane Satellite that comes with Skypane Voice (0.7.1 with Voice 1.0; it refuses anything older than 0.7.0, which had no encryption), and sets:
   - `pm grant com.skypane.satellite android.permission.RECORD_AUDIO`
   - `appops set com.skypane.satellite SYSTEM_ALERT_WINDOW allow` (the Echo greys out that switch)
   - `appops set com.skypane.satellite WRITE_SETTINGS allow`
   - `dumpsys deviceidle whitelist +com.skypane.satellite`
   - `locksettings set-disabled true` (the voice overlay can't draw over a lock screen)
   - then waits until it listens on port **6056**.

   If the app shows a **Start** button on the Echo, tap it.
2. In Skypane Voice: **Speakers > Find new speakers > Add** next to the Echo. Voice gives it its own encryption key. Check the name and room and press **Yes, add it**. Not listed: type `<SHOW5_IP>:6056` as the **Speaker's address**, name, room, **Add speaker**.
3. The USB path sets up the voice only. For the built-in panel, pair the Show in Voice afterwards (the speaker's **Firmware** settings > **Pair**, then **Update**), or use FreeKiosk (section 10, step 4).
4. **Added earlier with a Satellite older than 0.7.0** (no encryption)? Press **Update** in the speaker's **Firmware** settings. If it has no Update button: run the script above instead (don't add the Show again); its row on Voice's **Speakers** page then shows **Use encryption**. Press it to give the Show its key.

### 8B. Wi-Fi, from Skypane Voice ("Echo Show or Echo Spot (LineageOS)")
Use Skypane Voice 1.0 or newer. It sets up the checkers mute button and red light, and installs Skypane Satellite 0.7.1.
1. On the Echo: Developer options > **Wireless debugging** on, plus **Rooted debugging** on. Open **Pair device with pairing code**.
2. In Voice: **Speakers > Add a speaker**, group **Converted Echos**, tile **Echo Show or Echo Spot (LineageOS)**. In **IP address & Port** type the pairing address (`<SHOW5_IP>:<pair port>`) and in **Wi-Fi pairing code** the 6-digit code from the Echo's screen, then press **Pair**. **Connect address** is optional (Voice can find it), or type the IP address and port shown on the Wireless debugging screen.
3. Voice pairs, checks the model (`checkers` = "Echo Show 5"), then installs: disables Ava, installs Satellite, grants permissions, starts it, adds the speaker (Satellite 0.7.0 and newer get their own encryption key), sets up the panel, then:
   - **mutekey**: key file `/data/system/devices/keylayout/gating.kl` with `key 116 F12` (no remount, survives LineageOS updates) and turns on Satellite's MuteKeyService;
   - **redlight**: the `/vendor` startup service (`skypane-echo.rc` + `skypane-echo.sh`, sha256 checked), only when verity is off and SELinux is Permissive;
   - turns Wireless debugging off (last step) and restarts the Show once.
4. **Panel app on this Show**: the default is Satellite's **built-in Skypane panel** (0.6.0+, replaces FreeKiosk). FreeKiosk is still a choice.
5. Later updates: Voice > Speakers > the Show > **Settings > Firmware**. The **Skypane Satellite** row shows **Update** when the Show runs an older version than the one that came with Voice (the Show's row on Speakers then has an **Update** pill), and **Reinstall** when it is already up to date. Turn **Wireless debugging** on again on the Show first (no code needed: the Show is already paired), plus **Rooted debugging** for the mute button and red light.

**Show on Satellite 0.7.0?** Press **Update** to get 0.7.1. With Satellite 0.7.0 the Show dropped off and reconnected about every 65 seconds; Voice 1.0 fixes that by itself, and 0.7.1 handles a quiet link better too. If Voice's log says *"dropped N times in 10 minutes; check its Wi-Fi"*, look at the Show's Wi-Fi signal.

If Voice says Rooted debugging is off: turn it on, then the Show's settings in Voice > Firmware > **Reinstall**.

**Red light left as is?** Voice only writes the red light files when `ro.boot.veritymode` is `disabled` (it never lets `adb remount` turn verity off by itself). Its messages and what to do:
- *"This Show's system can't be changed without turning verity off, so the red light was left as is. Run setup part 4 (4-Setup-MuteButton.ps1) from a PC once."*: plug the Show into a PC by USB, run `.\4-Setup-MuteButton.ps1` once (section 9; it remounts `/vendor` itself), then Voice > the Show > Firmware > **Reinstall**. The kit is not published yet. Without it: `adb root`, then `adb remount` (it turns verity off and asks for a reboot), `adb reboot`, then Voice > the Show > Firmware > **Reinstall**, so Voice sees verity off and writes the red light files itself **(unconfirmed)**.
  If you have the setup kit's two files, you can also put them on by hand, over USB or port 5555, with Rooted
  debugging on. The files are `skypane-echo.sh` (3,873 bytes, sha256
  `cd163009e77c5162b6fd246a26339c7393df22bacdd06db1fc462ff35b74e43d`) and `skypane-echo.rc` (754 bytes, sha256
  `f3cf20b92def377919774878d4d665cb13ab5455e75bb7241f7e9c54af8aa964`). These are the setup script's own
  commands **(typed by hand: unconfirmed)**. Check both sha256 values first. If one is different, the file's line
  endings were probably changed; get a clean copy.
  1. Make the system writable:
     ```
     adb root
     adb remount
     ```
     If it asks for a restart, run `adb reboot`, wait for Android to start, then run `adb root` and `adb remount`
     again. Don't go on until it says *remount succeeded*.
  2. Copy the files and restart:
     ```
     adb push skypane-echo.sh /vendor/bin/skypane-echo.sh
     adb push skypane-echo.rc /vendor/etc/init/skypane-echo.rc
     adb shell "chmod 755 /vendor/bin/skypane-echo.sh && chcon u:object_r:vendor_file:s0 /vendor/bin/skypane-echo.sh"
     adb shell "chmod 644 /vendor/etc/init/skypane-echo.rc && chcon u:object_r:vendor_configs_file:s0 /vendor/etc/init/skypane-echo.rc"
     adb unroot
     adb reboot
     ```
  3. Check section 11, steps 4 and 5.
- *"Android couldn't make this Show's system writable without a restart ... Restart the Show, then open its settings, Firmware, Reinstall."*: unplug the Show for a moment, then press **Reinstall** in Voice.

---

## 9. Mute button and red light

Without this the Mute button is a Power button. On checkers the button is the kernel input device **`gating`** sending `KEY_POWER` (scancode 116); the driver is `/sys/devices/platform/amazon-gating` (`state`, `enable`).

USB path (8A, needs the USB setup kit, which is not published yet):
```
.\4-Setup-MuteButton.ps1
```
It needs Rooted debugging, then:
1. pushes `files\gating.kl` (`key 116 F12`) to `/vendor/usr/keylayout/gating.kl`;
2. pushes `files\skypane-echo.sh` to `/vendor/bin/` and `files\skypane-echo.rc` to `/vendor/etc/init/`. At boot the `.rc` does `chmod 0666 .../amazon-gating/enable` so Satellite can switch the red light, and starts the `.sh` watcher, which turns the mic power pin **46** (EINT14) back on after a short-press unmute (kernel bug: only presses of 0.5 s or longer re-enable the mics). Log: `/data/local/tmp/skypane_echo_vendor.log`;
3. enables `com.skypane.satellite/com.example.ava.accessibility.MuteKeyService` (keeping other accessibility services), syncs, reboots, and re-checks it.

The Wi-Fi path (8B) does the same, but puts the key file in `/data/system/devices/keylayout/gating.kl` instead. Voice also accepts an existing `/vendor/usr/keylayout/gating.kl` (from the USB path).

Test with a **real press** (an injected `input keyevent F12` doesn't reach the service): Satellite mutes, Voice shows it muted, the red light comes on. Press again to unmute.

**After any LineageOS update**, run `4-Setup-MuteButton.ps1` again (or Voice > Reinstall): the update replaces `/vendor`.

Undo: `adb root`, `adb remount`, delete `/vendor/etc/init/skypane-echo.rc` and `/vendor/bin/skypane-echo.sh` (and `gating.kl` to make it a power button again), reboot.

---

## 10. Screen: panel, Android buttons, kiosk

1. **Built-in panel (current)**: Satellite 0.6.0+ shows the Skypane page and becomes device owner (chosen in Voice's Add/Update). Link the panel in Skypane Manager > Panels.
2. **Android buttons hidden** (no back button on edge swipe). Voice's Firmware group has an **Android buttons: Hidden/Shown** row (dev.66+). By hand:
   ```
   adb shell cmd overlay enable-exclusive --category com.android.internal.systemui.navbar.gestural
   ```
   The gestural overlay alone hides the buttons. A second command is **optional**, and LineageOS may switch it back off to match its own Navigation hint setting:
   ```
   adb shell cmd overlay enable --user 0 org.lineageos.overlay.customization.navbar.nohint
   ```
   Undo: `adb shell cmd overlay enable-exclusive --category com.android.internal.systemui.navbar.threebutton`. (The Echo Spot's `SkypaneNoBarsRook.apk` overlay is **not** used on the Show 5.)
3. **Screen stays on**: as device owner, Satellite 0.6.3+ sets `stay_on_while_plugged_in=7`. Undo: `adb shell settings put global stay_on_while_plugged_in 0`.
4. **FreeKiosk, the alternative panel app (used on our first unit on 2026-11-29)**. Choose one panel: while FreeKiosk is device owner, Satellite can't be, so its updates are no longer silent and the panel settings in Skypane Manager don't apply. Voice's Wi-Fi setup (8B) can install FreeKiosk for you; for the USB path:
   ```
   .\5-Setup-FreeKiosk.ps1
   ```
   It uses the FreeKiosk 2.1.0 that comes with Skypane Voice (or downloads the same version from GitHub) and checks its sha256. It stops, changing nothing, if Satellite's built-in panel is already device owner. Then it asks for: a 4-digit kiosk PIN (twice, hidden; keep it in your password manager), your Skypane page `<SKYPANE_PAGE>`, optional MQTT broker/user/password (hidden), and FreeKiosk's device name = the panel id in Skypane Manager (for example `show-5`). Then it asks again before making FreeKiosk device owner (undo only in FreeKiosk > Advanced > Remove Device Owner, or a wipe). To switch to the built-in panel later: FreeKiosk > Advanced > Remove Device Owner, then Voice > Update with **Switch the panel to Skypane Satellite** ticked.
5. **Room-light dimming** is Skypane Manager's job (Panels > the panel > Night and room light). The Show 5's light sensor reads very low (dark 1-5 lux, office light about 35-42); `darkLux` about 2 and `brightLux` about 45 are a good start.

---

## 11. Verification checklist

1. `.\1-Check-Device.ps1` (USB kit) shows checkers, LineageOS 18.1-20261101, userdebug, Satellite installed (0.7.0 or newer; it warns about an older one), mute button service on, and which app is device owner (**Skypane Satellite** with the built-in panel).
2. Satellite listens on 6056:
   ```
   adb shell "cat /proc/net/tcp /proc/net/tcp6 | grep -i ':17A8 ' | grep -c ' 0A '"
   ```
   (1 or more).
3. Mute layout is loaded: `adb shell "dumpsys input | grep -A12 ': gating' | grep KeyLayoutFile"` names `gating.kl`.
4. Red light open to Satellite: `adb shell ls -l /sys/devices/platform/amazon-gating/enable` shows `-rw-rw-rw-`.
5. Mic watcher: `adb shell cat /data/local/tmp/skypane_echo_vendor.log` contains `mic watcher: started for pin 46`.
6. Voice > Speakers shows the Show online.
7. Say the wake word and a question in one breath ("Okay Nabu, what time is it?"): purple ripples while listening, gold wave while answering.
8. Mute: Voice shows muted, wake word ignored, red light on. Unmute with a **short** press and check it still hears you.
9. Unplug the power for a few seconds (the mute button no longer powers off), wait 2 minutes, say the wake word without touching it: everything starts by itself.

---

## 12. Troubleshooting and recovery

### 12.1 Everyday problems
- **No device found**: data cable? USB debugging on? Tapped Allow? `adb kill-server`, try again.
- **unauthorized**: tap Allow on the Echo.
- **adb root not allowed**: turn on Rooted debugging.
- **Device owner fails**: remove every account in Settings > Accounts, try again.
- **Forgot the kiosk PIN**: it can be reset over adb as root (delete `/data/data/com.freekiosk/{shared_prefs,databases,files}/*`, reboot); `pm clear` is refused for a device owner.
- **Mics silent after a short unmute**: the watcher isn't running (check its log); a reboot always brings them back. Restarting audioserver does not.
- **Voice lost the pairing / Wireless debugging port changed**: Voice > the Show > Forget pairing, pair again with a new code; or use `adb connect <SHOW5_IP>:5555`. `adb root` over Wireless debugging moves adbd to a new port, so use USB or port 5555 for root work.

### 12.2 Stuck at the LineageOS logo
Wait 10 minutes on the first start. Still stuck: TWRP (Volume Up + power), wipe Data, System and Cache again, sideload again (section 6). Still looping after that: ask in the ROM thread (section 13). **Format Data** was once considered as a fallback for left-over Fire OS encryption, but it was never needed or tested on checkers, and this guide says never to use it. Use it **only if the ROM thread tells you to**.

### 12.3 TWRP missing but fastboot works
Hold **Volume Down** while plugging in power (unlocked fastboot). Then, from the amonet folder:
1. **First try the RAM-only boot** (writes nothing to the Echo) **(unconfirmed on checkers)**:
   ```
   bin\fastboot.exe boot bin\twrp.img
   ```
2. If TWRP comes up, restore TWRP the proper way: install `amonet-checkers-v2.0.2.zip` in TWRP (Install > the zip). amonet's own updater writes TWRP to `recovery` and to `swdl_real` (falling back to `swdl`). This also rewrites the bootloader chain, so only do it as the XDA thread describes (see section 2 item 4).
3. Last resort, **only on advice from the XDA thread**: amonet's post-exploit script flashes TWRP like this:
   ```
   bin\fastboot.exe flash recovery bin\twrp.img
   bin\fastboot.exe flash swdl bin\twrp.img
   bin\fastboot.exe reboot recovery
   ```
   **(unconfirmed)** by hand on an already-unlocked checkers. The repair in 12.4 runs the same commands in its step 7. Warning: amonet's updater targets `swdl_real` where it exists, which suggests the partitions are renamed after the unlock, so plain `swdl` may not be the partition this script expects.

### 12.4 Hard brick (no fastboot, no TWRP)
Follow the **UNBRICK** section of the XDA checkers thread:
- **amonet 2.x repair mode (Linux only)** **(steps read from the kit's own scripts; we have not run them)**:
  1. On the Linux PC, install Python 3, pyserial and fastboot. On Ubuntu or Debian:
     `sudo apt install python3 python3-serial fastboot`. The script refuses to run while ModemManager is running:
     `sudo systemctl stop ModemManager`.
  2. Unzip `amonet-checkers-v2.0.2.zip` and open a terminal in its `amonet` folder. Leave the Echo unplugged for now.
  3. Start the script first: `sudo ./bootrom-step.sh`. It says *Waiting for device*.
  4. Connect the USB cable, then hold **Mute + Volume Down** while you plug in the power. The PC sees
     `MT65xx Preloader`, USB `0E8D:2000`.
  5. Read what it detects. It must say `checkers`; it stops by itself if the Echo is another known model. If the model
     is right, it goes on and writes without asking. If it says the device is unknown or has no `device_type_id`, stop
     with Ctrl+C. If it says *rpmb looks broken*, press Enter only if you are repeating an earlier try; otherwise stop
     with Ctrl+C.
  6. Don't unplug anything while it writes. It ends with *Reboot to unlocked fastboot* and the Echo restarts into
     fastboot.
  7. Put TWRP back: `sudo ./fastboot-step.sh`. It writes TWRP to `recovery` and `swdl`, with the same commands as
     12.3 item 3. Read the `swdl` warning there first, and ask in the XDA thread if you are not sure. The Echo
     restarts into TWRP. Then do section 6 again.

  If it says *Not in hacked USBDL mode*, the Echo started its normal preloader: unplug it, start the script again and
  try the buttons again.
- If even that fails: teardown and short test point **TP30 to GND**, with the power and USB flex still connected, Linux only.
- Never flash LK, Preloader, TZ or TEE by hand in this mode, and never write amonet's `bin\preloader.img`, `lk.bin`, `tz.img` or `tee-payload.bin` by hand. `bootrom-step.sh` writes LK and TEE itself (and the preloader in the test point route); that is the only exception in this mode.

A Linux live USB (for example made with Ventoy) is the reliable host for these steps.

### 12.5 Back to stock Fire OS
> **WARNING, permanent brick.** Amazon's update file also writes the bootloader: it writes the preloader and tries to
> write LK, TEE and the partition table. A failed or interrupted install can brick the Echo for good. Keep the power
> and USB connected and touch nothing until TWRP says it is done.

Before you start, read what the checkers unlock thread (section 13) says about going back to stock. If it differs from the steps here, follow the thread.

If you made the stock TWRP backup (section 5 step 11), use that first: push it back to `/data/media/0/TWRP` and use TWRP > **Restore** **(unconfirmed on checkers)**. Otherwise install Amazon's own update file for `checkers` **(we have not done this on a checkers; the TWRP steps are the ones the 2nd gen thread gives)**:

1. Download this file from Amazon's server (address and md5 from the FTVDB list,
   https://ftvdb.com/echo/firmware/com.amazon.checkers.android.os/):
   - Fire OS **6.5.7.0** (NS6570/6086), 1,373,368,598 bytes, md5 `eb56aa8a37a8ec68cae6eda7f471c786`:
     https://d1s31zyz7dcc2d.cloudfront.net/2025/9/23/b8ce9e35-7207-4ba6-9e79-56ff8a2ec50d/update-kindle-checkers-NS6570_user_6086_0012383143556.bin

   Never use build **8848** (Fire OS 6575.1): its bootloader is from 2026 and blocks the unlock. The file name must say
   `checkers`.
2. Check it: `Get-FileHash .\<file>.bin -Algorithm MD5` must show the md5 above. Then rename it from `.bin` to `.zip`.
3. Open TWRP and copy it to the Echo: `adb push <file>.zip /sdcard/`
4. In TWRP: **Wipe**, swipe to **Factory Reset**, then **Install**, pick the file, swipe. Leave the power and USB
   connected and touch nothing until TWRP says it is done.
5. **Reboot > System**. The first start takes a while.

The Echo must stay off Wi-Fi afterwards, or Fire OS may update and lock it again **(unconfirmed)**.

---

## 13. Sources
- XDA unlock thread (R0rt1z2): https://xdaforums.com/t/unlock-root-twrp-unbrick-amazon-echo-show-5-1st-gen-2019-checkers.4762900/
- XDA ROM thread (bengris32 / R0rt1z2): https://xdaforums.com/t/rom-unofficial-11-checkers-lineageos-18-1-for-the-amazon-echo-show-5-2019.4763475/
- ROM release: https://github.com/amazon-oss/releases/releases/tag/lineage-18.1-checkers-v0.9
- Exploit source: https://github.com/R0rt1z2/amonet/tree/mt8163-checkers
- TWRP tree: https://github.com/R0rt1z2/twrp_device_amazon_checkers (branch `twrp-5.1`)
- Device tree: https://github.com/amazon-oss/android_device_amazon_checkers (branch `lineage-18.1`)
- Kernel: https://github.com/amazon-oss/android_kernel_amazon_mt8163
- Google USB driver: https://developer.android.com/studio/run/win-usb
- FreeKiosk: https://github.com/RushB-fr/freekiosk/releases

[Back to the Guides index](../README.md)
