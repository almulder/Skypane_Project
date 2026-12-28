# Echo Dot (2nd gen) on EchoMuse (emOS) with Skypane Voice

This guide takes a stock Amazon Echo Dot (2nd gen, codename biscuit) to a Dot that works as a Skypane Voice
speaker. The Dot is unlocked with bboe's firebreak tool (R0rt1z2's amonet exploit), gets EchoMuse's own system
(emOS) from EchoMuse's setup wizard, and is then controlled by the EchoMuse add-on built into Skypane Voice. It
also covers moving a Dot between controllers, checks, and recovery. It was written from the Skypane Voice source,
Skypane's Echo Dot setup sheet and EchoMuse's own docs. Facts the sources could not confirm are marked
**(unconfirmed)**. Sources are cited in short brackets, like [EchoMuse docs/rooting.md]. Bracketed sources named after Skypane files
(for example the Voice plans, notices and the Echo Dot setup sheet) are our internal notes, which are not published.
It was last checked against **Skypane Voice 1.1**: in December 2026 a used Dot was set up with it from start to
finish on a Windows 11 PC (marked **[tested]** below). In Voice, the **Echo Dot 2nd gen guide ↗** link next to
Speakers > **Add a speaker** > **Converted Echos** > **Echo Dot with EchoMuse** opens this page.

[Back to the Guides index](../README.md)

Placeholders used below:
- `<VOICE_SERVER_IP>`: the server (for example Unraid) that runs the Skypane Voice container.
- `<DOT_IP>`: the Dot's own address on Wi-Fi (you rarely need it).
- `<HA_IP>`: a Home Assistant machine (only for the separate Home Assistant controller setup).
- `<APPDATA>`: the host folder mapped to the Voice container's `/data`.
- `COMx`: the Dot's serial port on the PC.

> Unlike the Echo Show and Echo Spot (see the [Echo Spot guide](../echo-spot-gen1-rook/README.md)), the Dot does
> **not** run LineageOS. There is no LineageOS zip, no TWRP flashing by hand, no Skypane Satellite app, no
> FreeKiosk and no mute-key mapping for it. The Dot runs EchoMuse's own system (emOS), and the EchoMuse controller
> (inside Voice) does the rest.

---

## 1. What this device is

| | |
|---|---|
| Product | Amazon Echo Dot (2nd generation) |
| Year | 2016 |
| Model number | **RS03QR** [EchoMuse docs/rooting.md, Hardware] |
| Codename | **biscuit** (once set up, EchoMuse reports it as `Echo Dot Gen 2 (biscuit)`) |
| SoC / exploit family | MediaTek MT8163, unlocked with R0rt1z2's amonet exploit, run by bboe's **firebreak** tool [EchoMuse docs/rooting.md] |
| Stock OS | Fire OS 5 or Fire OS 6. In EchoMuse's guide (written for firebreak v1.5.0), the FireOS 5 target is 5.5.5.4, build `272.6.8.0_user_680767620`, and the FireOS 6 target is build 8349 [EchoMuse docs/rooting.md]. firebreak now installs the newer build **8888**, which works too [tested] |
| What it runs after this guide | EchoMuse **emOS**. emOS runs on both bases: FireOS 6 on amonet v2 (firebreak's default) or FireOS 5 on amonet v1.1.0 [EchoMuse docs/rooting.md] |
| Controlled by | EchoMuse controller **2.27.1**, run inside Skypane Voice as the **Echo Dot add-on** (Add-ons page > **Echo Dot support**; the **EchoMuse files** row shows the version) [Voice source] |

### How to tell it is a 2nd gen Dot (not 1st or 3rd gen)
1. Look at the top: the 2nd gen Dot is a short hockey-puck shape with **four buttons on top** (volume down,
   volume up, mic mute, action) and a light ring around the top edge. The 1st gen has a rotating volume ring
   instead of volume buttons; the 3rd gen is fabric-covered.
2. Turn it over: the bottom label shows the model number, **RS03QR** for the 2nd gen Dot.
3. The ports on the back: a **micro-USB** power port and a 3.5 mm audio-out jack.

The **Echo (2nd gen)** speaker, codename **radar**, is also supported by EchoMuse and by Voice's add-on, but has its
own XDA thread [Voice Add-ons page; EchoMuse docs/rooting.md]. This guide is for the Dot only.

---

## 2. What you need

### Hardware
- The Echo Dot (2nd gen) and its power adapter.
- A **micro-USB cable that carries data** (many charge-only cables don't). The Dot is unlocked, provisioned and
  repaired over this cable [Voice Add-ons page, repair step 1].
- A Windows PC (macOS and Linux also work for the unlock) [EchoMuse docs/rooting.md].

### PC software

| Tool | Version tested | Used for | Where it comes from |
|---|---|---|---|
| Google platform-tools (adb, fastboot) | adb 1.0.41 / 37.0.1-15733141 | unlock (firebreak calls them); `adb kill-server` before the wizard | `winget install Google.PlatformTools` or https://developer.android.com/tools/releases/platform-tools |
| uv / uvx | 0.14.0 | runs firebreak | `winget install astral-sh.uv` or https://docs.astral.sh/uv/ |
| firebreak | run as `uvx firebreak@latest`, fetched when you run it; EchoMuse's guide was written against v1.5.0 | the unlock | https://github.com/bboe/firebreak |
| PuTTY | 0.85 | the Dot's USB serial console (repair, moving controllers) | https://www.chiark.greenend.org.uk/~sgtatham/putty/ |
| Zadig | latest | only if Windows doesn't show the Dot as "Android ADB Interface" | https://zadig.akeo.ie/ |
| Google Chrome or Microsoft Edge | any current | EchoMuse's setup wizard uses **WebUSB** (Chromium-based browsers only) [EchoMuse docs/rooting.md] | already installed |

### Server side
- Skypane Voice container (for example on Unraid), with ports **8771** (the Dots' TLS link) and **8772**
  (EchoMuse's pages) added [Voice Unraid template; Skypane Echo Dot setup sheet].
- `SKYPANE_VOICE_URL` set to the server's **IPv4** address; the add-on refuses to start without it, because the
  Dots dial that address [Voice source].
- About **300 MB** of free memory while the add-on is on [Voice Add-ons page].
- The wizard's WebUSB adb library is bundled in Voice, so the wizard needs no esm.sh [Voice EchoMuse notice].
  EchoMuse's guide says "the wizard fetches the firmware itself" [EchoMuse docs/rooting.md]; whether that needs
  internet on the server, on the PC or both during provisioning is **(unconfirmed)**. Have both online to be safe.

### Files
Nothing has to be downloaded by hand besides the PC tools above. For reference (see `FILES.json` next to this
guide for versions, sources and SHA-256 where known):
- EchoMuse controller image `ghcr.io/wilbowes/echomuse-controller:2.27.1@sha256:10fb1e32cbc763dac75280e57d66c7124ada36b2a41e189025560ce19a84f6b3`
  (already built into the Voice 1.0 image) [Voice Dockerfile]. A Voice image without EchoMuse built in will download an
  EchoMuse package checked as signed by Skypane when you turn Echo Dot support on instead (not available yet: the
  first EchoMuse package isn't published) (the Add-ons page says
  about 160 MB to download and 490 MB on disk) [Voice Add-ons page].
- The three bundled WebUSB adb library files (Tango / ya-webadb 2.1.0) [Voice EchoMuse notice].
- emOS and the Dot firmware, which the wizard fetches from EchoMuse's GitHub releases.
- Your Dot's **escrowed stock boot image** `echomuse-stock-boot-<id>.img` (the "undo" file, saved in section 7).
  It belongs to one device: keep it in a private backup, never in a public place.

---

## 3. Before you start (important)

1. **Do not set up a new stock Dot in the Alexa app first.** On Wi-Fi it can auto-update to a Fire OS build
   firebreak doesn't support [EchoMuse docs/rooting.md].
2. **Never keep power-cycling a Dot that won't boot.** The preloader counts boot attempts per slot; when both slots
   run out, the only way back is opening the case and shorting a contact to the bootrom [EchoMuse docs/rooting.md].
3. Close every program that uses adb (Android Studio, scrcpy, phone tools). A background adb server grabs the Dot
   and the wizard then says *"The device is already in use by another program"* [Voice Add-ons page, repair step 5].
4. Only **one** EchoMuse controller may run on the network at a time. Two controllers fight over the Dot
   [Skypane Echo Dot setup sheet]. If Home Assistant's EchoMuse add-on or a separate EchoMuse container is
   installed, keep it **stopped** while Voice's add-on is in use.
5. The unlock "can ruin a device" and is at your own risk [EchoMuse docs/rooting.md].

---

## 4. Backups

The Dot holds no personal data worth keeping besides its Wi-Fi setting, so the important backup is the **stock
boot image** EchoMuse's wizard saves for you.

1. During the emOS install (section 7; step 3 of the wizard's emOS flow) the wizard **escrows the boot partition**
   and offers a download named `echomuse-stock-boot-<id>.img`. **Save it and keep it.** The wizard writing it back
   is the undo [EchoMuse docs/rooting.md].
2. Keep it in a private backup with your other device backups, not in any public repo.
3. Voice's own data: EchoMuse's database lives in the Voice data folder under `/data/echomuse/`
   (`<APPDATA>/echomuse/` on the host) [Voice EchoMuse add-on plan]. Back up the whole Voice appdata folder with
   your usual server backup. It holds tokens; keep it private.

---

## 5. Unlock the Dot with firebreak (amonet)

These are the steps from EchoMuse's unlock guide, which Voice's Add-ons page links to
(https://github.com/wilbowes/EchoMuse/blob/main/docs/rooting.md).

1. **Install the tools once:** adb, fastboot and uv, following firebreak's README for your OS
   (https://github.com/bboe/firebreak#install). On Windows:
   1. `winget install Google.PlatformTools`.
   2. `winget install astral-sh.uv`. Then open a new PowerShell with **Run as administrator** (the unlock was only
      tested from an administrator window) and check `uvx --version`. Keep this window open for the next step.
   3. Install the USB drivers and libusb. In the same administrator PowerShell, paste these commands from
      firebreak 1.12.0's README (if the current README shows others, use those):
      ```
      cd $env:TEMP
      curl.exe -fo fastboot.cab https://catalog.s.download.windowsupdate.com/d/msdownload/update/driver/drvs/2016/10/20940218_0ae8695c01fb84d1fdea5c9a04baf336ec5b1ba7.cab
      curl.exe -fo mtk.cab https://catalog.s.download.windowsupdate.com/d/msdownload/update/driver/drvs/2016/07/20896845_fdc6bb5aa9a9bac99adf85d931d6c21d1130a96e.cab
      curl.exe -fLo libusb.7z https://github.com/libusb/libusb/releases/download/v1.0.30/libusb-1.0.30.7z
      mkdir -Force fastboot, mtk
      expand -F:* fastboot.cab fastboot
      expand -F:* mtk.cab mtk
      pnputil /add-driver fastboot\tplink_winusb.inf /install
      pnputil /add-driver mtk\cdc-acm.inf /install
      $d = "$env:LOCALAPPDATA\Programs\libusb"
      mkdir -Force $d
      tar -xf libusb.7z -C $d VS2022/MS64/dll/libusb-1.0.dll
      Remove-Item -Recurse fastboot.cab, mtk.cab, fastboot, mtk
      [Environment]::SetEnvironmentVariable("Path", [Environment]::GetEnvironmentVariable("Path", "User") + ";$d\VS2022\MS64\dll", "User")
      ```
      Press Enter once more so the last line runs, and wait for the prompt to come back. Then close that window and open
      a new administrator PowerShell for step 4. On our test PC the two drivers were
      already installed, so we did not run these commands there.
      We left out UsbDk, which firebreak's README also installs: firebreak
      uses it for the 3rd gen Dot, not for this one, and it is reported broken on Windows 11 25H2 and later. This
      Dot unlocked without it on Windows 11 26H2 [tested].
2. **Linux only:** turn off USB autosuspend first:
   `echo -1 | sudo tee /sys/bus/usb/devices/*/power/autosuspend` [EchoMuse docs/rooting.md].
3. **Plug the Dot into the PC** with the data cable (the micro-USB port also powers it). Use a USB port on the
   computer itself, not a hub, and unplug other Echos and Android devices from USB.
4. **Run the unlock.** On Windows, in the administrator PowerShell:
   ```
   uvx --managed-python firebreak@latest unlock
   ```
   On macOS or Linux:
   ```
   uvx firebreak@latest unlock
   ```
   It took about 5 minutes [tested]. The ring changes color and can go dark for a while: leave the Dot plugged in
   unless the screen tells you to unplug it.
   `unlock` is the same as `unlock fireos6`: rooted Fire OS 6 on amonet v2, which emOS runs on. It keeps the Echo's
   setup; an older Fire OS 6 is updated to the target build first. firebreak reads the device state, does the
   next step and carries on to the target. If it stops, **run the same command again**: it resumes where it
   stopped [EchoMuse docs/rooting.md].
   - EchoMuse's guide (firebreak v1.5.0) names build 8349 as the Fire OS 6 target. firebreak now installs 8888, and
     EchoMuse's wizard accepts it [tested].
   - **If it asks to erase the Dot, answer `yes`.** A Dot on an old Fire OS 5 (5.5.3.1 in our test) can't keep its
     Alexa setup when it moves to Fire OS 6. You don't need that setup, and erasing installs Fire OS 6 in both slots
     [tested].
   - Other targets, for reference only: `unlock fireos5` = rooted Fire OS 5.5.5.4 on amonet v1.1.0 with TWRP
     3.7.0_9-bboe2; `stock` = back to stock Fire OS 6 (erases the Echo); `--factory-reset` = Fire OS 6 in both
     slots and erases the Echo.
   - Follow firebreak's on-screen prompts exactly (it tells you when to unplug, hold buttons or replug). If it asks
     for fastboot: unplug the cable, hold the **action** button (the one with a dot), plug the cable back in, and let
     go when the ring turns **green**. A ring that stays solid blue can mean a charge-only cable or a bad USB
     connection: try another cable, then another port [firebreak source].
   - **Remember which target you used.** It decides the button for reaching TWRP later: `unlock` / `fireos6`
     (amonet v2) = **+**, `fireos5` (amonet v1.1.0) = **mute** (section 11).
   - When it's done, don't set the Dot up in the Alexa app, even if the ring turns orange. Go on with section 6.
   - **What it downloads.** In our test firebreak fetched the three files below by itself and kept them in
     `%LOCALAPPDATA%\firebreak` on the PC. Keep a private copy: if a download site ever goes away, put the files
     back in that folder with the same names, and firebreak uses them when the checksum matches [firebreak source].
     These are the files for our Dot, which was on Fire OS 5.5.3.1 and was erased. A Dot on another Fire OS, or another
     firebreak version, may need other files, so copy every file in that folder after your own unlock.

     | File | Bytes | sha256 |
     |---|---|---|
     | `amonet-biscuit-v2.0.1.zip` | 73,550,504 | `ea9cada067783a0d83f025bdd669fd5689148f555054475c7c70c634c542f3b5` |
     | `boot-root.zip` | 473,633 | `de49cc88b27a8e77cf97cf0156bee50e4ddc0e116c41aaede06b494e38397be0` |
     | `update-kindle-biscuit_puffin-NS65751_user_8888_0013759592580.bin` | 113,435,156 | `9c6cda9fcad6dd5cc267bdcbf8fcb0b1db245fe34ef92b3f8b323a3f6cc44238` |
5. **If it fails:** run `uvx firebreak@latest report` and post the output in `#support-device-unlocking` on
   EchoMuse's Discord (https://discord.gg/vAPHMDvREG) [EchoMuse docs/rooting.md]. Do not power-cycle repeatedly.
6. **Shorting / test points:** not needed for a normal unlock. Only a Dot left unbootable by a failed run needs the
   case opened and a contact shorted to reach the bootrom: `uvx firebreak@latest short` walks you through it, and
   R0rt1z2's XDA thread has the details
   (https://xdaforums.com/t/unlock-root-twrp-unbrick-amazon-echo-dot-2nd-gen-2016-biscuit.4761416/)
   [EchoMuse docs/rooting.md].
7. The PC that did the unlock is trusted by the Dot. **A different computer may be refused later**; then use the
   PC that did the unlock, or run firebreak again from the new one [Voice Add-ons page, repair notes].

---

## 6. Turn on Echo Dot support in Skypane Voice (once per server)

1. **Add the two ports to the Voice container** (on Unraid: Docker > skypane-voice > Edit), if they aren't there:
   - `Echo Dot link` = **8771** (tcp): the Dots' encrypted link.
   - `Echo Dot pages` = **8772** (tcp): EchoMuse's setup wizard and dashboard.
   Apply, which restarts the container [Voice Unraid template; Skypane Echo Dot setup sheet].
   (Voice itself is on 8770.)
2. Open Skypane Voice > **Add-ons**. Under **Echo Dot support**, turn on **Turn on Echo Dot support**. Wait until the
   status pill says **on**. The **EchoMuse files** row shows which EchoMuse Voice runs: on the Voice 1.0 image it
   reads `EchoMuse v2.27.1 · built into this Voice image`. If EchoMuse isn't built into your Voice image, turning it
   on downloads it first (a progress bar with **Stop**); the row then reads
   `EchoMuse <version> · downloaded <date> · checked (signed by Skypane)`. The **Ports** row lists 8771 and 8772
   [Voice Add-ons page].
3. What Voice does behind the scenes (no action needed) [Voice source; Voice EchoMuse add-on plan]:
   - starts EchoMuse's controller as its own user (10002) inside the container, listening on 127.0.0.1 only;
   - creates its own EchoMuse admin account (`skypane-voice`, random password kept in Voice's encrypted store);
   - sets `controllerEndpoints` to `<VOICE_SERVER_IP>` so Dots find Voice without mDNS, turns EchoMuse's hourly
     GitHub update checks off, and sets device approval to strict with **TLS required** for every Dot link;
   - forwards the Dots' TLS on 8771 byte for byte to EchoMuse, and serves EchoMuse's pages on 8772 (owner login
     only, opened with a ticket from the Add-ons page).

---

## 7. Install emOS and pair the Dot (EchoMuse setup wizard)

Do this on the PC, in Chrome or Edge, with the Dot plugged in by USB. The wizard **only runs commands inside
TWRP**: it does not run the exploit, and it cannot see a Dot that is on Fire OS or emOS [EchoMuse docs/rooting.md].

1. **Let the browser use USB on EchoMuse's pages.** Chrome and Edge only allow WebUSB on secure pages, and Voice's
   pages are plain http on the LAN:
   1. Open `chrome://flags` (in Edge: `edge://flags`; the flag has the same name).
   2. Search for **Insecure origins treated as secure**.
   3. Add exactly the address the Add-ons page shows: `http://<VOICE_SERVER_IP>:8772`.
   4. Set the flag to **Enabled** and press **Relaunch**.
   [Skypane Echo Dot setup sheet; Skypane Echo settings notes]
2. **Stop adb on the PC.** First close every program that uses adb, such as Android Studio and its emulators: any adb
   command starts it again and takes the Dot from the wizard. Then, in PowerShell, run `adb kill-server`, and in Task
   Manager end any `adb.exe` still listed [Voice Add-ons page]. This also drops adb connections over Wi-Fi, for
   example to a converted Echo Show or Echo Spot; those devices keep working.
3. **Put the Dot in TWRP** [EchoMuse docs/rooting.md, Recovery]:
   1. Unplug the Dot's USB cable (its power).
   2. Hold **+** (volume up) if you unlocked with the default `unlock` / `fireos6` (amonet v2), or **mute** if
      you used `unlock fireos5` (amonet v1.1.0).
   3. Plug the cable back in while still holding the button.
   4. Let go when the ring changes: **solid white** = TWRP on amonet v2; **cyan with alternate lights
      flashing** = TWRP on amonet v1.1.0. A **green** ring means fastboot (wrong button): see section 11.
   - Not sure which amonet the Dot has? Follow "Reaching TWRP" in section 11; don't guess over and over.
   - firebreak's current README also has `uvx firebreak@latest twrp`, which "restarts into the recovery already
     there and writes nothing" on an unlocked Echo.
   - A Dot that already runs emOS (moving or repairing it) gets to recovery with `/init recovery` instead
     (section 10).
4. **Windows driver check:** Device Manager should show the Dot (in recovery) as **Android ADB Interface**. If it
   shows **Android Composite ADB Interface**, that's fine too [tested]. If it shows an unknown device or another
   driver: open Zadig > Options > **List All Devices** > pick the Echo >
   **WinUSB** > **Replace Driver** [Voice Add-ons page].
5. In Voice > Add-ons > **Set up an Echo Dot**, press **Open the setup wizard**. EchoMuse's wizard opens on
   `http://<VOICE_SERVER_IP>:8772`, already signed in.
6. Press **Provision device** and pick the Echo in the browser's USB device list.
7. Let the wizard run. It installs emOS and EchoMuse's software, writes the controller address, CA and the Dot's
   own TLS token, and joins your Wi-Fi (you pick the network and type its password in the wizard). **About 10
   minutes; keep the Dot plugged in** [Voice Add-ons page].
8. **When the wizard offers the stock boot image (`echomuse-stock-boot-*.img`), save it** (section 4).
9. If the wizard says the Dot is **already registered**, let it delete the old entry [Voice Add-ons page].

---

## 8. Approve the Dot and add it to Voice

1. Back on Voice > **Add-ons**, the Dot appears under **Echo Dots** (pending).
2. Press **Approve**. Type a **Name** (up to 32 characters, for example "Echo Dot 1") and pick a **Room**.
3. Press **Approve and add to Speakers**. Voice waits (up to about 30 s) for EchoMuse to give the Dot an ESPHome port,
   then adds it to **Speakers** by itself [Skypane Echo Dot setup sheet; Voice EchoMuse add-on plan].
   - There is no address to type: a built-in Dot is stored as host **127.0.0.1** with its EchoMuse ESPHome port
     (from **16001** up to 16999; the next Dot gets a higher number, not always the very next one) and its EchoMuse
     device id. Only the add-on can
     create a 127.0.0.1 speaker; the page refuses loopback for anything typed [Voice source].
   - Approved but not in Speakers yet? Its row shows **Add to Speakers**.
4. Voice treats a built-in Dot as **secure** only while EchoMuse (asked within the last 10 s) says it is approved,
   connected, on TLS and holds its token. Otherwise it shows "not secure" on Speakers, and what it may do is
   your choice, like any speaker [Voice source].

### Wake word settings (Dot's speaker panel in Voice)
From Voice **1.1.10**, set these in Voice: **Speakers** > the Dot's **Settings**. They change this Dot only.
- **Wake word**: after you pick another one, the Dot keeps listening for the old word until it has the new one. Voice
  shows this while it happens.
- **Sensitivity**: Low, Normal, High or Highest. Higher hears you more easily, but also wakes more often by mistake.
- **Wake sound**: Off, Quiet, Medium or Loud.
- **Interrupt an answer**: say the wake word while it's talking, and it stops and listens.
- **Clean up noise**: helps it hear the wake word in a noisy room.
- **All settings in EchoMuse** > **Open in EchoMuse**: opens this Dot's own page, for sound, microphones and everything
  else. Pick **Device** at **Scope** to change something for this Dot only, then press **Push config** at the bottom.

[Voice web app]

### Ring settings (Dot's speaker panel in Voice)
**Look** (Standard, Airy, Malevolent, Pride or Custom), **Custom colors** (listen and think colors), **Show the
volume arc**, and **Identify (30 s)** to make the ring light up so you can find the Dot. Mute is always red and the
volume arc always cyan [Skypane Echo Dot setup sheet].

**Identify doesn't work yet:** it answers "EchoMuse said no (404)". The EchoMuse in Voice (2.27.1) doesn't have that
feature; it came with EchoMuse 2.28.0. Nothing is wrong with your Dot.

### Firmware and emOS updates (Dot's speaker panel in Voice)
The panel shows the Dot's **Firmware** and **emOS** versions, each with an **Install newest** button. Voice asks
first and warns that EchoMuse doesn't sign its releases yet. **Keep the Dot powered until it restarts by itself;
don't unplug it mid-update** [Voice web app].

### Advanced (Add-ons > Advanced)
The Add-ons page has two **Advanced** sections.

Under **Echo Dot support** (EchoMuse itself):
- **Check for EchoMuse updates**: reads Skypane's signed update feed; nothing installs until you press **Update**
  on the "EchoMuse <version> is available" notice (or **Later**). **Go back to <version>** appears after an update.
- **Load a package file**: for no internet; **Choose file…** or **Use inbox**.
- **Remove downloaded files** (only for a downloaded EchoMuse): Dots stay set up but are offline until it is
  downloaded again.
- **Reset sign-in**: if Voice can't sign in to EchoMuse any more; Dots stay set up.
- **Delete EchoMuse's data**: every Dot would need the wizard again; remove the Dots from Speakers first.

Below **Echo Dots** (the Dots):
- **EchoMuse's dashboard** (**Open ↗**): all of EchoMuse's own settings (button, EQ, Bluetooth proxy...),
  signed in for you. For one Dot's wake word, use its **Settings** in Voice instead (above). Before Voice 1.1.10, the
  wake word is set here.
- **Dot terminal, SSH keys and uploads**: root-level tools, off until turned on with your Voice password.
- **Check for Dot updates**: asks EchoMuse's GitHub for newer Dot firmware and emOS (EchoMuse doesn't sign its
  releases yet). Install them from each Dot's speaker panel (above).
- **Test the setup wizard on GitHub Pages** (**Start ↗** / **Stop**): a test page on Skypane's GitHub site that lists a
  Dot over USB and asks this Voice for one wizard address. Off until you press Start; it ends after 2 hours or when
  you sign out.
[Voice Add-ons page]

---

## 9. Verification checks

1. Add-ons page: status **on**, the **EchoMuse files** row shows EchoMuse **v2.27.1** (or the version you
   downloaded), and the Dot is listed under **Echo Dots** as approved and connected.
2. Speakers page: the Dot shows **online** and **not** "not secure" (TLS link with token).
3. Keep the volume at 50 or less for the first test. Say the Dot's wake word (see it, or pick another, in
   **Speakers** > the Dot's **Settings**; before Voice 1.1.10, in EchoMuse's dashboard) and ask "what time is it?". Check Voice's Debug log heard
   it and the reply plays [Voice EchoMuse plan].
4. Set a short timer; check it rings and that a "thinking" notice plays.
5. Press the Dot's action button: nothing harmful should happen.
6. Restart the Voice container: the Dot should reconnect by itself.
7. Ring: change **Look** in the Dot's panel and check that the ring changes. (**Identify** doesn't work yet, see section 8.)
8. Expected device facts from a read of the Dot's ESPHome info (through the controller): model
   `Echo Dot Gen 2 (biscuit)`, project `EchoMuse.Echo Dot Gen 2 (biscuit) 2.0.0`, audio wav 48 kHz mono 16-bit,
   plus an `action_button` event, `ambient_light` sensor and `mic_muted` binary sensor [Voice EchoMuse plan].

---

## 10. Moving the Dot between controllers, re-setup and repair

A Dot is paired to one controller (its address, CA and token). To move it (for example from Home Assistant's
EchoMuse add-on, or from a separate EchoMuse Docker controller, to Voice's built-in add-on), or to repair it:

1. **Plug the Dot into the PC** with the data cable. In **Device Manager > Ports (COM & LPT)** note its port, like
   `COMx` (unplug it and see which port disappears if unsure).
2. **Open its console in PuTTY:** Connection type **Serial**, Serial line `COMx`, Speed **115200**; under
   **Connection > Serial** set **Flow control: None**. Press **Open**. The window stays blank until you press
   **Enter**; then a prompt appears (it may ask for the console password if one was set).
3. **Type the command:**
   - Only Wi-Fi to fix: type `em-wifi`, pick the network by number, type its password. Done; skip the rest.
   - Anything else: type `/init recovery` and press Enter. The Dot restarts into its recovery mode (emOS 0.4 or
     later) [EchoMuse docs/rooting.md].
4. **Close PuTTY** (X, then OK). While PuTTY is open the wizard can't reach the Dot.
5. **Stop adb:** `adb kill-server`, and end any `adb.exe` in Task Manager.
6. **Run the setup wizard** on the new controller (Voice > Add-ons > **Open the setup wizard** > **Provision
   device**). If it says the Dot is already registered, let it delete the old entry.
7. **Approve again.** If the Dot was in Speakers before, **remove the old one from Speakers first**, then approve,
   so it isn't listed twice.
[Voice Add-ons page; Skypane Echo Dot setup sheet]

Still "in use by another program"? Unplug the USB cable for 5 seconds and try again [Voice Add-ons page].

### Using a separate EchoMuse controller instead of the built-in add-on
For example Home Assistant's EchoMuse add-on on `<HA_IP>`: Voice > **Speakers** > **Add a speaker** > **Converted
Echos** > **Echo Dot with EchoMuse** opens **Add an EchoMuse Echo Dot**. Press **Find my Dot** (it runs **Find new
speakers**, which also lists EchoMuse Dots) or **Type its address**: type the controller's address and the Dot's
port (like `<HA_IP>:16001`, or put the port in **Advanced** > **Port**), press **Test (optional)**, tick **Allow
without encryption for this speaker**, press **Add speaker**. EchoMuse's ESPHome link is plaintext (mic audio
included), so Voice then blocks unlock, open, disarm, mode changes and teach for that speaker. Only the owner login
can add it. **Don't run both controllers** [Skypane Echo Dot setup sheet; Voice EchoMuse plan].

---

## 11. Troubleshooting and recovery (un-brick / restore)

| Problem | Fix |
|---|---|
| Wizard: "The device is already in use by another program" | `adb kill-server`, end `adb.exe` in Task Manager, close PuTTY, unplug for 5 s [Add-ons page] |
| Browser lists no device / WebUSB refused | Is the Dot in TWRP (section 7, step 3)? The flag (section 7, step 1) must name exactly `http://<VOICE_SERVER_IP>:8772` and the browser must be relaunched; check the WinUSB driver with Zadig |
| Dot refuses the PC | Use the PC that did the unlock, or re-run firebreak from this PC [Add-ons page] |
| Add-on won't start: "SKYPANE_VOICE_URL must hold this machine's IPv4 address" | Set `SKYPANE_VOICE_URL` in the container to `http://<VOICE_SERVER_IP>:8770` [Voice source] |
| Dot lost Wi-Fi | PuTTY console > `em-wifi` (section 10) |
| Dot "not secure" in Speakers | It is on a plain link or not approved; re-run section 10 to re-pair it with the built-in add-on |
| Voice can't sign in to EchoMuse | Add-ons > Advanced > **Reset sign-in** |
| Two controllers fighting | Stop the Home Assistant EchoMuse add-on (and any other EchoMuse container) |
| Dot boots but emOS is broken | Put the Dot in TWRP (below), open the EchoMuse setup wizard (Voice > Add-ons > **Open the setup wizard**), reconnect, and use the wizard's **Restore escrowed boot image** button (if the page was reloaded, pick your saved `echomuse-stock-boot-*.img`). **Do NOT flash the .img by hand** with TWRP's Install > Image or `dd`: the wizard picks the right partition (`other-boot`) and checks it; writing to an amonet payload partition destroys the unlock. About ten seconds; `/data` is left alone [EchoMuse docs/rooting.md] |
| Want Fire OS back | Restoring the escrowed boot image (row above) returns to the Fire OS the Dot had. Or reinstall Fire OS 5 with `uvx firebreak@latest unlock fireos5` (from emOS it starts recovery by itself): rooted Fire OS 5.5.5.4 on **amonet v1.1.0**, and it **erases `/data`**, taking EchoMuse, its configuration and its credentials with it. Afterwards TWRP is reached with **mute** (cyan ring), not +. Or `uvx firebreak@latest stock` for stock Fire OS 6 (erases the Echo) [EchoMuse docs/rooting.md; firebreak README] |
| Dot won't boot at all | Do **not** keep power-cycling. If it can't reach TWRP: `uvx firebreak@latest short` and R0rt1z2's biscuit XDA thread (bootrom short, case opened) |

### Reaching TWRP / fastboot on the Dot [EchoMuse docs/rooting.md]

Which button depends on which amonet the Dot has:

| Dot state | amonet | TWRP button | TWRP ring |
|---|---|---|---|
| Unlocked with `unlock` / `unlock fireos6` (firebreak's default), emOS on Fire OS 6 | v2 (firebreak installs v2.0.1) | **+** (volume up) | **solid white** |
| Unlocked with `unlock fireos5`, emOS on Fire OS 5, or after reinstalling Fire OS 5 with firebreak | v1.1.0 | **mute** | **cyan, alternate lights flashing** |

1. Unplug power.
2. Hold the button for your amonet (table above).
3. Plug power in while still holding the button.
4. Wait for the ring to change, then let go. Holding the **action** button instead gives **fastboot** (green ring),
   not TWRP.
5. From an emOS Dot that still boots, `/init recovery` on the USB console also enters recovery (section 10).

**Don't know which amonet it has?** emOS runs on both, so having emOS doesn't tell you. Try **+** first: solid
white means v2. If the ring is not solid white, unplug and try **mute** **once**: cyan means v1.1.0. **Stop
there**: don't cycle power more than a couple of times, because every failed boot uses up the preloader's boot
attempts, and "if both slots run out of attempts the device stops booting altogether" [EchoMuse docs/rooting.md].
If neither works, run `uvx firebreak@latest report` and ask in `#support-device-unlocking` on EchoMuse's Discord.
Once you know, write it down in your own private notes for that Dot.

---

## 12. Recording what your Dot runs

Keep a private record of each Dot (not in a public place). Worth noting:
- firebreak version, target (`fireos6` or `fireos5`) and date of the unlock, and so the amonet version (+ or mute).
- Firmware and emOS versions (shown in the Dot's speaker panel in Voice).
- EchoMuse controller version (Add-ons page, **EchoMuse files** row) and the Skypane Voice version.
- The Speakers entry (127.0.0.1 and its 160xx port).
- Where the escrowed `echomuse-stock-boot-<id>.img` is kept, with its SHA-256.

---

## 13. Credits

EchoMuse and emOS by Wil Bowes (MIT, https://github.com/wilbowes/EchoMuse); firebreak by bboe
(https://github.com/bboe/firebreak); amonet by R0rt1z2 and k4y0z; WebUSB adb library (Tango / ya-webadb) by Simon
Chan (MIT). Echo, Echo Dot and Alexa are Amazon's trademarks; EchoMuse is not made or endorsed by Amazon.
