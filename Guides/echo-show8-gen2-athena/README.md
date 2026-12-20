# Echo Show 8 (2nd gen, 2021, "athena"): from stock to Skypane Voice

This guide turns an Amazon Echo Show 8 (2nd generation, 2021, codename `athena`) into a Skypane Voice speaker and wall panel. You unlock the bootloader with the community unlock tool for athena (saiyaku), install the community LineageOS 18.1 build for athena, and add the Show to Skypane Voice, which installs Skypane Satellite and the panel. The unlock and ROM threads on XDA are the authority for the unlock and install steps; this guide points you to them and then shows the Skypane part.

> **Untested by us.** Nobody on the Skypane project has converted an athena yet. This guide is put together from the ROM's release page, the unlock tool's download and what Skypane Voice's code does with a model it does not know. It follows the steps that worked on our [Echo Show 8 (1st gen, crown)](../echo-show8-gen1-crown/README.md) and [Echo Show 5 (2nd gen, cronos)](../echo-show5-gen2-cronos/README.md), but none of it was tried on an athena. Anything our notes or a primary source did not confirm is marked **(unconfirmed)**. If you convert one, tell us what worked.

[Back to the Guides index](../README.md)

Other Echo Show guides: [Echo Show 5 (1st gen, checkers)](../echo-show5-gen1-checkers/README.md), [Echo Show 5 (2nd gen, cronos)](../echo-show5-gen2-cronos/README.md), [Echo Show 8 (1st gen, crown)](../echo-show8-gen1-crown/README.md).

> **Warning.** This wipes the Echo, replaces Amazon's software and can brick it. Alexa no longer works afterward. The athena ROM is a first release, so expect bugs. If the XDA threads disagree with this guide, the threads win.

Placeholders: `<SHOW8G2_IP>` = the Show's Wi-Fi address, `<VOICE_URL>` = your Skypane Voice address, `<BACKUP_FOLDER>` = a folder on your PC for device backups. No passwords, PINs or keys are in this guide. Keep those in your password manager.

---

## 0. What this device is

| Item | Value |
|---|---|
| Name | Amazon Echo Show 8, **2nd generation (2021)** (release title: "LineageOS 18.1 for the Amazon Echo Show 8 (2021) (athena)") |
| Codename | `athena` (`getprop ro.product.device` should print `athena`) |
| How to recognize it | 8" screen. The 1st gen (2019, `crown`) and 3rd gen (2023) are different devices and are **not** covered here; never use their files on an athena. How to tell the 1st and 2nd gen apart from the outside (model number on the base, buttons, camera) is **(unconfirmed)**: compare with the unlock thread's first post before starting. |
| SoC / RAM / screen resolution | **(unconfirmed)**: the release page gives no hardware details |
| Mics | Number of mics and how LineageOS uses them: **(unconfirmed)** |
| Mute button | What the mute button does under LineageOS (power key, red light, hardware mute) is **(unconfirmed)**. Skypane Voice does not set it up on athena (section 10) |
| Power | Assumed to have no battery, like the other Echo Shows **(unconfirmed)**: keep the wall adapter plugged in during every flash step |

Community projects used:
- **saiyaku for athena** (bootloader unlock + TWRP). Published in the athena unlock thread on XDA. Author **(unconfirmed)**.
- **LineageOS 18.1 (Android 11) for athena**, by amazon-oss (release by R0rt1z2). XDA thread:
  https://xdaforums.com/t/rom-unofficial-11-athena-lineageos-18-1-for-the-amazon-echo-show-8-2021.4805400/
  Release: https://github.com/amazon-oss/releases/releases/tag/lineage-18.1-athena-v0.1

**Other way to use an athena:** the echo-dot-assist (hassmic) project lists the Echo Show 8 2nd gen as working with its own firmware (`hassmic.echo-show-8-2nd-gen`). See [Converted Amazon Echo (echo-dot-assist / hassmic)](../echo-dot-assist/README.md). A Show runs either hassmic or LineageOS with Skypane Satellite, not both. We have not tested hassmic on an athena either.

---

## 1. What we have tested on an athena

Nothing yet. What is known:

| Part | Value | Confirmed by |
|---|---|---|
| Unlock tool | `saiyaku-athena-v1.1.2.zip` (see section 2) | The file itself (name, size, sha256) |
| Recovery | TWRP, which comes with the unlock (the ROM release says unlock 1.1.0 brings the TWRP it needs). Version **(unconfirmed)** | The unlock thread and the GitHub release page |
| ROM | **LineageOS 18.1 v0.1**, `lineage-18.1-20261017-UNOFFICIAL-athena.zip`, Android 11, published 2026-10-17. The first and only athena release so far | The GitHub release page |
| Unlock version the ROM needs | The release says you must update to bootloader unlock **1.1.0**, which brings a new TWRP needed to flash LineageOS. v1.1.2 is newer | The GitHub release page |
| Skypane Voice 1.0 | Installs on athena only after **Install anyway** (section 9). No mute button, red light or mic setup | Voice's code |
| Skypane Satellite | Tested only on the Show 5, Show 8 (1st gen) and Echo Spot. Whether it hears well and fits the athena screen is **(unconfirmed)** | Voice's own warning text, and our notes |

---

## 2. What you need

### Hardware
1. The Echo Show 8 2nd gen and **its own power adapter**.
2. A **USB data cable** that fits the Show's port (some cables only charge). Port type and where it is: **(unconfirmed)**, follow the unlock thread's photos.
3. A **serial (UART) adapter** and whatever the unlock thread says is needed to reach the board **(unconfirmed)**. The unlock is said to use a serial (UART) connection, but our own notes do not confirm it, and they say nothing about the adapter type, its voltage or whether the case must be opened. The unlock thread is the authority. Do not guess an adapter or voltage: a wrong one can damage the board.
4. A Windows 10/11 PC where you are an administrator, with PowerShell. Which systems the unlock thread supports is **(unconfirmed)**.

### PC software
| Tool | How to get it |
|---|---|
| adb + fastboot (Google platform-tools) | `winget install Google.PlatformTools`, then open a new PowerShell window (or https://developer.android.com/tools/releases/platform-tools) |
| USB drivers | Install the drivers and anything else the unlock thread lists **(unconfirmed)**. Google's USB driver r13 (https://developer.android.com/studio/run/win-usb) worked for the other Echos |
| Other tools | See the unlock thread |
| An XDA account (free) | to download from the XDA threads |

### Files
We do not host the unlock tool or the ROM. Download them from their original pages and check the sha256.

| File | Version | Bytes | sha256 | Where |
|---|---|---|---|---|
| `saiyaku-athena-v1.1.2.zip` (unlock tool, with TWRP) | 1.1.2 (1.1.0 or newer is needed for the ROM) | 69,921,548 | `3d10b07ece666db7352efe44ebdca8b2a50a25298846d215a405608d799e33ac` (from our own download on 2026-12-18) | The athena unlock thread on XDA |
| `lineage-18.1-20261017-UNOFFICIAL-athena.zip` | LineageOS 18.1 athena **v0.1**, tag `lineage-18.1-athena-v0.1`, 2026-10-17 | 766,991,848 | `58177f69afffce3a9b5a331a01261a40b144b254f76a98993ba6448cb7a7866e` (from the release page; we did not download it) | https://github.com/amazon-oss/releases/releases/tag/lineage-18.1-athena-v0.1 |
| Skypane Satellite APK (`SkypaneSatellite-0.7.1.apk`) | 0.7.1, bundled in Skypane Voice 1.0 | 40,911,871 | `be433748c8910966655e175c2e6032a5e395c462f1c345bd65e2bd2ad42ee067` | Bundled in Skypane Voice; Voice installs it (section 9) |
| `freekiosk-v2.1.0.apk` (only if you choose FreeKiosk over the built-in panel) | 2.1.0 | 31,109,562 | `fd576edb1a19f87e8b5378e8452669cc3312aa07ec8cb0996cd8b9623ad83112` | https://github.com/RushB-fr/freekiosk/releases (Voice installs its bundled copy) |

Check any download on the PC before use:
```powershell
certutil -hashfile saiyaku-athena-v1.1.2.zip SHA256
certutil -hashfile lineage-18.1-20261017-UNOFFICIAL-athena.zip SHA256
```
If a newer unlock version is in the thread, use that one and write down its sha256 and size the same way.

---

## 3. Before you start (read all of this)

1. **This wipes the Echo** and replaces Amazon's software. Alexa no longer works afterward.
2. **Untested by us** (see the top). Read the unlock thread and the ROM thread completely, including the last pages, before you touch the Show.
3. **Keep the Show off Wi-Fi while it is on Fire OS**, so a Fire OS update can't block the unlock. Which Fire OS versions can be unlocked is **(unconfirmed)**: check the unlock thread first.
4. **Never** flash anything to LK, Preloader or TZ/TEE yourself. On the other MediaTek Echos that bricks the device for good, and we assume the same for athena.
5. **Never unplug** power, USB or the serial adapter while the unlock tool runs.
6. **Never use TWRP's Format Data**, and in Advanced Wipe tick only Data, System and Cache (the rule on the other Echos; for athena **(unconfirmed)**, the ROM thread wins).
7. Use only **athena** files. Never use crown, checkers, cronos or rook files on this Show: wrong files can boot-loop or brick it.
8. Do not add a Google or any other account to LineageOS: device owner (panel/kiosk) is refused when an account exists.
9. The ROM is a **first release**: the maintainers say to expect bugs and that not all features are well tested.

---

## 4. Backups

### 4a. On a stock Show
Nothing on stock Fire OS can be backed up from Windows without the unlock. Whether the unlock thread offers a backup step before it changes anything is **(unconfirmed)**: if it does, take it. Then go to section 5.

### 4b. After the unlock (before LineageOS, and before any later update)
Adapted from our Show 8 (1st gen) procedure; athena details are **(unconfirmed)**.
1. Boot TWRP (how: see section 6 and the unlock thread).
2. **Backup**: tick Boot, System and Data, name it (for example `pre-lineage-2026-12-18`), swipe.
3. Copy it to the PC over USB:
   ```powershell
   adb pull /sdcard/TWRP <BACKUP_FOLDER>\athena-twrp-2026-12-18
   ```
   (Use today's date. Replace `<BACKUP_FOLDER>` with a real folder; do not type `<` or `>` in PowerShell.)
4. Keep TWRP backups private (never in a public repo); they contain personal data, serial numbers and MAC addresses.
5. Keep your own copies of the unlock zip and the ROM zip. They are your recovery kit.

---

## 5. Prepare the PC

1. Install adb: `winget install Google.PlatformTools`. Close and reopen PowerShell. (If winget says Access is denied, run `adb kill-server` first.)
2. Unzip `saiyaku-athena-v1.1.2.zip` (or newer from the thread) into a **new, empty folder**. Use only the **athena** file.
3. Install the drivers and anything else the unlock thread lists, the way it says.

---

## 6. Unlock with saiyaku (follow the athena unlock thread)

The unlock is done with the community tool for athena, **saiyaku**, over a serial (UART) connection **(unconfirmed, see section 2)**, following the tool's own instructions in the athena unlock thread on XDA. That thread is the authority. No step list is given here on purpose: we have not done it, and a wrong step can brick the Show.

Follow the athena unlock thread on XDA for the steps, how the Show is connected, any button combinations and the driver setup **(unconfirmed what the thread covers)**.

The ROM release page says the ROM needs unlock **1.1.0 or newer** for its new TWRP. If your Show was unlocked with an older version, update the unlock first, the way the thread says.

When the thread's steps are done you should be in TWRP. If TWRP asks, **Swipe to Allow Modifications** (as on the other Echos; **(unconfirmed)** on athena). Write down the TWRP version on its main screen.

How to get into TWRP and fastboot later (button combinations, scripts): **(unconfirmed)**, see the unlock thread.

---

## 7. Install LineageOS 18.1 v0.1

The amazon-oss install on the other Echos is: boot TWRP, make sure TWRP is current, **wipe Data, System and Cache**, flash the ROM zip, reboot. For athena this is **(unconfirmed)**: follow the athena ROM thread's first post where it differs.

1. Check the zip on the PC:
   ```powershell
   certutil -hashfile lineage-18.1-20261017-UNOFFICIAL-athena.zip SHA256
   ```
   It must be `58177f69afffce3a9b5a331a01261a40b144b254f76a98993ba6448cb7a7866e`.
2. **TWRP current?** The release says the TWRP from unlock 1.1.0 or newer is needed. If you unlocked with 1.1.2 you should have it **(unconfirmed)**.
3. Back up first (section 4b).
4. In TWRP: **Wipe > Advanced Wipe**, tick **Data, System and Cache** only (plus Dalvik/ART Cache if listed), swipe. Never Format Data.
5. TWRP main menu: **Advanced > ADB Sideload**, swipe to start. On the PC:
   ```powershell
   adb sideload lineage-18.1-20261017-UNOFFICIAL-athena.zip
   ```
   If sideload does not work, `adb push lineage-18.1-20261017-UNOFFICIAL-athena.zip /sdcard/` and use TWRP **Install** instead. `adb sideload` may stop at about 47% with `adb: failed to read command: Success`, or print a non-zero exit, even when it worked (seen on the other Echos); trust TWRP's log.
6. When TWRP shows **Script succeeded**, tap **Reboot System**. If TWRP offers its app: **Do Not Install**.
7. First boot takes a few minutes (3 to 5 on the other Echos); wait up to 10 before calling it a bootloop.

The Skypane USB setup kit (**not published yet**) and its `2-Install-LineageOS.ps1` do not know athena (it only has checkers, crown and rook), so do this by hand.

---

## 8. First boot settings on the Show

1. Welcome screens: language and **Wi-Fi**; skip everything else; **add no account**.
2. Settings > About tablet > tap **Build number** 7 times.
3. Settings > System > Advanced > **Developer options**:
   - **Wireless debugging** on (this is how Voice reaches the Show, section 9);
   - **USB debugging** on if you also use a cable.
   - **Rooted debugging** is not needed by Voice on athena, because Voice skips the mute and red-light steps there. Turn it on only if you need `adb root` yourself.
4. Give the Show a fixed address in the router and note `<SHOW8G2_IP>`.
5. Check it over adb:
   ```powershell
   adb shell getprop ro.product.device    # athena
   adb shell getprop ro.product.model     # the name Voice will show (value (unconfirmed))
   adb shell getprop ro.lineage.version
   ```
6. Expect the mute button to behave oddly until you know what it does: on the other Echo Shows it acts as a **power** button under LineageOS. On athena **(unconfirmed)**.

---

## 9. Add the Show to Skypane Voice

Skypane Voice 1.0 or newer, using the Wi-Fi setup. (The USB setup kit, which is **not published yet**, only allows crown, checkers and rook, so it refuses an athena.)

1. On the Show: Settings > System > Advanced > Developer options > **Wireless debugging** > tap the words Wireless debugging > **Pair device with pairing code**. Keep that screen open.
2. In Voice `<VOICE_URL>`: **Speakers > Add a speaker**, group **Converted Echos**, tile **Echo Show or Echo Spot (LineageOS)**. Type the **IP address & Port** and the **Wi-Fi pairing code** from the Show's pairing screen. **Connect address** (the IP address & Port at the top of the Wireless debugging screen) is optional: Voice can find it. Press **Pair**.
3. Voice pairs, connects and checks the model. It reads `athena`, which Voice 1.0 does not know, so it shows:
   > This isn't an Echo model Voice knows (it says "athena"). Skypane Satellite was only tested on the Show 5, Show 8 and Spot. It may not hear well or fit the screen. Nothing was changed yet.

   with **Install anyway** and **Cancel**. Nothing is installed until you press **Install anyway**.
4. Give it a **Name** and **Room**, leave **Turn Wireless debugging off when done** ticked, and choose **Panel app on this Show**: **Skypane panel, built into Skypane Satellite** (default), **FreeKiosk**, or **None**. For FreeKiosk Voice asks for the kiosk PIN (twice), the Skypane page and the panel id, and optionally MQTT, and keeps them encrypted.
5. Press **Install Skypane Satellite**. The steps are the same as for the other Shows, minus the Echo-specific ones: turn off the old Ava app if present, install Skypane Satellite (0.7.1 bundled), grants, start the app and wait for port 6056, add it to your speakers (Voice gives it its own encryption key), panel setup (device owner), then Wireless debugging off. On athena Voice does **not** set up the mute button, the red light or a mic fix.
6. When it is done: say "Hey Skypane" to try it.
7. Later updates: the Show's speaker **Settings > Firmware**, row **Skypane Satellite**. Turn on Wireless debugging on the Show first (no new code needed, it is already paired), then press **Update** (older Satellite on the Show) or **Reinstall** (already current). Wireless debugging turns itself off after a restart or Wi-Fi change.

If a speaker drops more than 3 times in 10 minutes, Voice's log says "dropped N times in 10 minutes; check its Wi-Fi".

---

## 10. Mute button, red light and mics

Not set up by Skypane Voice on athena, and not known:
- Whether the mute button cuts the mics in hardware, lights a red light, or acts as a power button under LineageOS: **(unconfirmed)**.
- Which kernel input device the button is, and whether a key layout file can turn it into a mute key for Satellite: **(unconfirmed)**.
- How many mics LineageOS exposes and whether they keep working after a short-press unmute: **(unconfirmed)**.

**Do not install the crown or cronos mute files on an athena.** The crown fix (the `gating` key layout, its startup service and the Skypane Magisk module) and the cronos fix (`gpio-privacy-button.kl`) are written for those devices' drivers; the Magisk module's installer refuses other devices anyway.

To find out what your Show has (read-only):
```powershell
adb shell getevent -lp
```
Look for an input device that reports `KEY_POWER` besides the real power key, and check whether pressing mute turns the screen off. If you work it out, tell us, so a later Voice can support it.

---

## 11. Panel (built-in) or FreeKiosk, and other settings

- **Built-in panel (recommended)**: Satellite 0.6.0+ shows the Skypane page and is device owner. Link it in Skypane Manager > Panels. Whether the panel fits the athena screen is **(unconfirmed)**. FreeKiosk is the alternative panel app; choose one: while FreeKiosk is device owner, Satellite can't be, so its updates are no longer silent and the panel settings in Skypane Manager don't apply.
- To switch from FreeKiosk: FreeKiosk > Advanced > **Remove Device Owner** (needs the kiosk PIN), remove every account in Settings > Accounts, then Voice's Update with **Switch the panel to Skypane Satellite** ticked.
- Satellite 0.6.3+ sets `stay_on_while_plugged_in=7` as device owner; the screen "off" is a soft off that a touch wakes (undo: `adb shell settings put global stay_on_while_plugged_in 0`).
- **Android buttons:** Voice has an **Android buttons: Hidden/Shown** row in the Show's Firmware group (gesture navigation overlays). Whether the athena ROM has the same overlays is **(unconfirmed)**.
- Room-light dimming is Skypane Manager's job (Panels > the panel > Night and room light). Don't also use Satellite's brightness controls.
- **Mic processing** (Voice speaker setting) uses a setting from the crown ROM (v0.7). Whether the athena ROM has it is **(unconfirmed)**.

---

## 12. Verification

1. Voice > Speakers: the Show is **online**.
2. Over adb:
   ```powershell
   adb shell getprop ro.product.device        # athena
   adb shell getprop ro.lineage.version       # 18.1-20261017-UNOFFICIAL-athena (exact text (unconfirmed))
   adb shell getprop ro.build.type
   adb shell "cat /proc/net/tcp /proc/net/tcp6 | grep -i ':17A8 ' | grep -c ' 0A '"   # 1 or more (Satellite on 6056)
   adb shell dumpsys device_policy | findstr KioskAdminReceiver                          # a line = built-in panel is owner
   ```
3. Say the wake word and a question in one breath ("what time is it?"): it answers. Try it from across the room too, because mic quality on athena is not known.
4. Unplug power for a few seconds, plug it in, wait 2 minutes: Satellite and the panel start by themselves.

---

## 13. Troubleshooting and recovery

| Problem | Fix |
|---|---|
| Voice says "This isn't an Echo model Voice knows" | Expected on athena with Voice 1.0. Press **Install anyway** (section 9) |
| `no devices` / `unauthorized` | Data cable, USB debugging on, tap Allow on the Show; `adb kill-server` and retry |
| Voice lost the pairing / can't find the port | Voice > the Show > **Forget pairing**, pair again with a new code, then Update |
| Wireless debugging is off | It turns off after a restart or Wi-Fi change; turn it on again on the Show |
| Device owner fails | Remove every account in Settings > Accounts, try again |
| Screen lock | Voice can't disable a PIN or pattern lock; set Screen lock to None |
| "different speaker" on the Speakers row after reinstalling Satellite | A reinstalled Satellite answers with a key of its own. Remove this speaker, then add the Show again with the **Echo Show or Echo Spot (LineageOS)** tile (section 9) |
| Mute button turns the screen off | Not handled by Voice on athena (section 10) |
| Stuck at the LineageOS logo | Wait 10 minutes. Then TWRP, wipe Data/System/Cache, reinstall (section 7) |
| TWRP refuses the ROM zip | Your TWRP is probably older than the one in unlock 1.1.0; update the unlock the way the thread says **(unconfirmed)** |
| Soft brick, data intact | TWRP > Restore your own backup (section 4b) |
| Hard brick (no TWRP) | Follow only the unbrick part of the athena unlock thread **(unconfirmed)**. Never use another model's files |
| Kiosk PIN forgotten (FreeKiosk) | Turn on Rooted debugging in Developer options first (whether the athena ROM allows `adb root` is **(unconfirmed)**). Then reset over adb as root: delete `/data/data/com.freekiosk/{shared_prefs,databases,files}/*`, reboot (`pm clear` is refused for a device owner) |

Never re-flash Fire OS and never let Fire OS update: newer builds may block the unlock **(unconfirmed for athena)**. Report ROM bugs to the ROM thread, not to Skypane.

---

## 14. Sources
- The athena unlock thread on XDA (saiyaku). Search XDA for the codename "athena".
- XDA ROM thread: https://xdaforums.com/t/rom-unofficial-11-athena-lineageos-18-1-for-the-amazon-echo-show-8-2021.4805400/
- ROM release: https://github.com/amazon-oss/releases/releases/tag/lineage-18.1-athena-v0.1
- Google USB driver: https://developer.android.com/studio/run/win-usb
- FreeKiosk: https://github.com/RushB-fr/freekiosk/releases
- echo-dot-assist (hassmic) alternative: [Converted Amazon Echo guide](../echo-dot-assist/README.md)

[Back to the Guides index](../README.md)
