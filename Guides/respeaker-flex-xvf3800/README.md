# Seeed reSpeaker Flex XVF3800 (Circular-4, with XIAO ESP32-S3) with Skypane Voice

This guide shows how to set up a Seeed reSpeaker Flex XVF3800 Circular-4 with a XIAO ESP32-S3 as a speaker
for Skypane Voice. Skypane Voice is a self-hosted voice assistant that runs in one Docker container. You don't
need Home Assistant. It covers flashing the DSP image, building the community ESPHome firmware yourself, and
adding the speaker to Voice.

[Back to the Guides index](../README.md)

> **Read this first: this speaker is for advanced users, and nobody has tested it with Skypane Voice yet.**
>
> - **There is no ready-made firmware.** No one offers a web installer or a prebuilt file for the Flex. Not
>   formatBCE, not Seeed, and not Skypane (yet). You have to **build the firmware yourself** with ESPHome,
>   from a community project by Wkstr.
> - **You also have to flash the sound chip (the XMOS DSP) yourself**, once, with Seeed's tool.
> - Skypane Voice **1.0 or newer** knows this model and can recognize it when you add it. But the
>   firmware has only been reported working with Home Assistant. **It has never been tested with Skypane
>   Voice.**
> - Updates don't arrive by themselves. You rebuild and reflash when you want a new version.
>
> If you want a speaker that works with a few clicks, get the **reSpeaker XVF3800 4-Mic Array with XIAO**
> instead and follow [its own guide](../respeaker-xvf3800/README.md). **Don't flash the 4-Mic Array firmware onto a Flex.** Section 4 says why.

Go through the steps in order. Each one says what you should see when it worked.

---

## 1. What it is

The reSpeaker Flex XVF3800 Circular-4 is a Seeed Studio kit made of:

- A **mic board with 4 PDM microphones** in a circle. A 24-pin flat (FPC) cable joins it to the main board.
- A **core board** with the XMOS XVF3800 sound chip (the "DSP") and an AIC3104 audio codec. The DSP cancels
  echo, reduces noise and aims the microphones at the person talking.
- A **10 W amplifier** and a **3.5 mm audio jack**.
- A **XIAO ESP32-S3** board (in the XIAO version) that runs the speaker firmware and connects to Wi-Fi.

It's **not** the same as the round reSpeaker XVF3800 4-Mic Array:

| | reSpeaker XVF3800 4-Mic Array | reSpeaker **Flex** Circular-4 |
|---|---|---|
| Microphones | On the same board | On a separate board, joined by a cable |
| Lights | Ring of 12 LEDs | **No lights** |
| Mute button | Yes (turns off the mics in the DSP) | **No.** Only RST and SafeMode buttons, plus the XIAO's BOOT and RESET |
| Ready-made firmware | Yes (formatBCE, web installer) | **No** (build it yourself) |
| ESP32 pins | Same (see below) | Same (see below) |
| Audio clock | 48 kHz | 16 kHz or 48 kHz, depending on the DSP image |

The ESP32 pins match on both boards: I2C SDA GPIO5 and SCL GPIO6, I2S LRCLK GPIO7, BCLK GPIO8, mic data
GPIO43, speaker data GPIO44. The difference is the DSP image, the clock and what's attached around it.

### Where to buy

Seeed sells the Flex Circular-4 in its own store:
<https://www.seeedstudio.com/reSpeaker-Flex-XVF3800-Circular-4-p-6737.html>

**Get the version with the XIAO ESP32-S3.** The base kit (SKU 100005504, listed at $54.90) has no XIAO and no
Wi-Fi. The price and stock of the XIAO version are **(unconfirmed)**, and one reseller (The Pi Hut) showed it
as sold out.

---

## 2. What you need

- **The reSpeaker Flex XVF3800 Circular-4 with XIAO ESP32-S3.**
- **A speaker.** Use a passive speaker on the amplifier output, or a powered speaker on the 3.5 mm jack. Which
  amplifier chip is on the board is **(unconfirmed)**: Seeed's wiki says TPA3139D2, the product page says
  TPA3116D2.
- **A computer** (Windows, macOS or Linux) where you can install software:
  - **ESPHome** (the command-line version or the ESPHome Device Builder), **version 2026.10.0 or newer**.
  - **Python 3.12 or newer** and **git**, to install ESPHome and run the build (section 6.3).
  - **dfu-util**, to flash the DSP image (section 5).
  - Optional: **esptool**, if you want to flash the XIAO by hand.
- **A USB-C cable that carries data.** Some cables only charge.
- **A USB power adapter** for everyday use.
- **Your 2.4 GHz Wi-Fi name and password.** The ESP32-S3 can't use 5 GHz Wi-Fi.
- **Skypane Voice 1.0 or newer**, running on a machine on the **same network** as the speaker.
- **Some comfort with YAML and the command line.** You'll edit a config file and run a build.

---

## 3. Before you start: remove it from Home Assistant

If this speaker was ever added to Home Assistant, remove it there first:

1. In Home Assistant, open **Settings > Devices & services > ESPHome**.
2. Find the speaker, open its menu (three dots) and choose **Delete**.

Why: the firmware lets one system at a time be the voice assistant. If Home Assistant still connects, Voice
may not hear the wake word, or the speaker may stop listening at random.

If you never added it to Home Assistant, skip this step.

---

## 4. Why you can't use the 4-Mic Array firmware

The formatBCE XVF3800 firmware (and its web installer) is made for the 4-Mic Array. **Don't flash it onto a
Flex**, even though the pins match:

1. **It updates the DSP by itself.** That firmware carries the 4-Mic Array's DSP image (version 1.1.0). If
   the chip has another version, it flashes its own over it. The Flex runs its own image (v1.0.4), and Wkstr
   warns that the wrong image "would break the array geometry".
2. **It drives a mute line on the DSP.** Wkstr says that on the Flex this line (X0D30) is the amplifier's
   SD/FAULT line, and that writing it as a mute could damage the amplifier. Seeed's pages don't document this
   line, so this is **(unconfirmed)**. Don't test it.
3. **It expects parts the Flex doesn't have:** the 12-LED ring, the mute button, and control of the codec
   from the ESP32. On the Flex, the XMOS firmware owns the codec.

formatBCE himself wrote that he hadn't worked with the Flex, but was "pretty sure" neither of his firmwares
would fit. One user reported in 2026-07 that the 4-Mic Array config "appears to be working" on a Flex. That
report doesn't account for the automatic DSP update, so **don't rely on it**.

---

## 5. Flash the DSP image (one time)

The ESP32 firmware in this guide **doesn't** update the DSP for you, so you do it once by hand.

1. Open Seeed's reSpeaker Flex repository: <https://github.com/respeaker/reSpeaker_Flex>. The DSP images are
   in the `xmos_firmwares/i2s/v1.0.4` folder and on the
   [v1.0.4 release page](https://github.com/respeaker/reSpeaker_Flex/releases/tag/v1.0.4). A newer v1.0.5
   exists, but its listed changes are only for the USB images, and the firmware in this guide was written for
   v1.0.4.
2. Download the **I2S** image, **not** the USB image. Start with the 16 kHz circular image:
   `respeaker_flex_i2s_c16k2ch_v1.0.4.bin`.
   - A 48 kHz image (`respeaker_flex_i2s_c48k2ch_v1.0.4.bin`) also exists. Start with 16 kHz anyway: see the
     note on clocks below.
3. Install **dfu-util** on your computer.
   - Windows: download `dfu-util-0.11-binaries.tar.xz` from <https://dfu-util.sourceforge.net/releases/>,
     extract it, and open a Command Prompt in its `win64` folder.
   - macOS: `brew install dfu-util`
   - Linux: `sudo apt install dfu-util`. Put `sudo` in front of the `dfu-util` commands below.
4. Start the sound chip in **Safe Mode**. The I2S firmware can't be updated over USB, so a board that already
   has it only shows up this way:
   1. Unplug all power from the board.
   2. Hold the **SafeMode** button on the core board (Seeed also calls it Boot). This is not the BOOT button on
      the small XIAO board.
   3. While you hold it, plug the USB cable from your computer into the **core board's** USB-C port, the one
      close to the **RST** button. Don't use the XIAO's port. Then let go.
5. Run `dfu-util -l`. You should see **reSpeaker DFU Upgrade** in the list.
   - Windows says `Cannot open DFU device` with `LIBUSB_ERROR_NOT_SUPPORTED`? Open
     [Zadig](https://zadig.akeo.ie/), choose **Options > List All Devices**, pick **reSpeaker XVF3800 Flex**,
     and install the **WinUSB** driver. Then do steps 4 and 5 again.
6. Flash the image, using the path to the file you downloaded:

   ```
   dfu-util -R -e -a 1 -D respeaker_flex_i2s_c16k2ch_v1.0.4.bin
   ```

7. Unplug the cable and plug it back in.

Steps 3 to 7 come from [Seeed's wiki](https://wiki.seeedstudio.com/respeaker_flex_introduction/). We have not
tried them on a real Flex **(unconfirmed)**.

**It worked if** dfu-util finishes without an error. The board won't show up in `dfu-util -l` after a normal
restart: that's right for the I2S image. Once the speaker firmware is on (section 6), its **DSP Status** should
be **OK** and its **Firmware Version** **1.0.4**.

**Which image is on the board from the factory?** Seeed's wiki says the XIAO version "usually" ships with an
I2S image. Its file names there (`inthost-lr16` / `lr48`) don't match the names in the repository, so the
factory image is **(unconfirmed)**. Flash the image yourself to be sure.

**About the clocks:** Seeed's README says the 16k images run I2S at 16 kHz and the 48k images at 48 kHz,
with a 24.576 MHz clock from the DSP. Wkstr's config notes say some early 48k images actually run at 16 kHz.
Only a test on real hardware settles this, so the **16 kHz image is the safer start**.

---

## 6. Build and install the speaker firmware

The firmware comes from Wkstr's
[Respeaker-Flex-ESPHome-integration](https://github.com/Wkstr/Respeaker-Flex-ESPHome-integration). It's built
on formatBCE's components (the `respeaker_xvf3800` component, the satellite core and the decimator).

> **License note:** Wkstr's repository has no license file. You may build it for your own use, but whether
> anyone may share a finished build is **(unconfirmed)**. That is one reason Skypane doesn't offer a download
> yet.

### 6.1 Get the example config

1. Download `config/flex-c16k2ch-example.yaml` from Wkstr's repository. It matches the 16 kHz DSP image from
   section 5. It uses the `packages/hardware.yaml` package.
   - If you flashed the 48 kHz image, use the matching 48k example and `packages/hardware-48k.yaml`. **The
     hardware package must match the DSP image.**
2. Save it on your computer as, for example, `respeaker-flex.yaml`, next to a `secrets.yaml` file.

### 6.2 Change it for Skypane Voice

Make these changes in your copy. Each one says why.

1. **Pin the versions.** Where the config pulls Wkstr's packages from `main`, set `flex_ref` (under
   `substitutions:`) to the full commit id:

   ```yaml
   flex_ref: dc522c4138779996a77e493960d62279807f140f
   ```

   That was the last commit when this guide was written (2026-11-13), and it's also tagged `v1.0.0`. Use the
   full id: the short form `dc522c4` makes the build fail. Keep `respeaker_ref` and `respeaker_lite_ref` at
   `2026.10.4`, as Wkstr set them. That way the build doesn't change under you.
2. **Remove the fixed API key.** The example has:

   ```yaml
   api:
     encryption:
       key: !secret api_key
   ```

   Delete the `key: !secret api_key` line, so it reads only `encryption:`. (Or delete the whole `api:` block
   in your file: the base package already has `api:` with a bare `encryption:`.) Without a fixed key, Voice
   can add the speaker itself (see section 8).
3. **Remove the OTA password** (`password: !secret ota_password` under `ota:`). Leave the `ota:` block
   otherwise as it is.
4. **Put in your Wi-Fi.** In `secrets.yaml`, set the names the example uses for the Wi-Fi name and password.
   For example:

   ```yaml
   wifi_ssid: "<YOUR_WIFI_NAME>"
   wifi_password: "<YOUR_WIFI_PASSWORD>"
   ```

   Never share this file.
5. **Optional: add Improv over USB**, so you can change the Wi-Fi later without a rebuild. Add this at the
   top level:

   ```yaml
   improv_serial:
   ```

   This is **(unconfirmed)** on this board: Wkstr's config and formatBCE's core don't include it.
   Don't add `improv_ble` with a button authorizer: the Flex has no button for it.
6. **Never add** these to your config. They're from the 4-Mic Array firmware and are unsafe or wrong on the
   Flex:
   - a `firmware:` block under `respeaker_xvf3800` (it would flash the DSP automatically),
   - `mute_switch` (it would write the amplifier's SD/FAULT line),
   - an `aic3104` audio DAC (the DSP owns the codec),
   - LED ring or mute-button settings.

### 6.3 Build and flash

1. Install **Python 3.12 or newer** and **git**, then install ESPHome:

   ```
   python -m pip install esphome
   ```

   Check it with `esphome version`: it must be 2026.10.0 or newer. Run the commands below in the folder with
   your `respeaker-flex.yaml`. The computer needs internet access during the build.
2. Connect the **XIAO's** USB-C port to your computer.
3. Build and flash in one go:

   ```
   esphome run respeaker-flex.yaml
   ```

   Pick the USB serial port when ESPHome asks.
   - Or build with `esphome compile respeaker-flex.yaml` and flash the factory file with esptool:
     `esptool write-flash 0x0 firmware.factory.bin`. With a current ESPHome the file is in
     `.esphome/build/<name>/build/` **(unconfirmed)**, where `<name>` is the `name:` in your config
     (`respeaker-flex-c16` in the example). Keep a copy of this file: you can flash it again later without a new
     build. It holds your Wi-Fi password, so don't share it.
   - If the XIAO isn't found, hold its **BOOT** button while you plug it in, then try again.
4. Watch the log. **It worked if** the speaker connects to Wi-Fi and the log shows an IP address. Write it
   down: it's `<SPEAKER_IP>` in the rest of this guide.

If the build fails with an error about a component or a version, see section 11.

---

## 7. Wi-Fi

In this setup the Wi-Fi name and password are **built into the firmware** (from `secrets.yaml`). There's no
setup hotspot or captive portal.

- **Changing Wi-Fi:** edit `secrets.yaml`, then build and flash again over USB.
- If you added `improv_serial` (6.2 step 5), you can also set Wi-Fi over USB with an Improv tool such as the
  ESPHome web page **(unconfirmed on this board)**.
- **Give the speaker a fixed address** in your router (a DHCP reservation). Voice connects to the IP address,
  so it must not change.

---

## 8. Add it in Skypane Voice

1. Open Skypane Voice and go to the **Speakers** page. Under **Add a speaker**, the Flex's tile is in
   **Boards you build into a speaker**, marked **Experimental · Untested with Voice**. Its steps (**Build it yourself
   (advanced)**) have a **Full guide ↗** button that opens this guide, and a **Find new speakers** button.
   Wkstr's build instructions are in his repository, linked in [section 6](#6-build-and-install-the-speaker-firmware).
2. Press **Find new speakers**. If the Flex shows up, press **Add** next to it.
   - If it doesn't show up, type `<SPEAKER_IP>` in **Speaker's address**. Leave the port empty (it uses 6053).
     Type the IP address, not a name like `speaker.local`. Give it a **Name** and a **Room**, then press
     **Add speaker** (or **Test (optional)** first).
3. Voice shows **"Is this your speaker?"** with what it found. Check that it's the Flex: the firmware calls
   itself **seeedstudio.Respeaker Flex XVF3800 Satellite**, and the device name is like
   `respeaker-flex-assistant` or `respeaker-flex-c16`.
4. Voice says it will give the speaker its own key. Press **Yes, add it**. Adding can take up to 15 seconds
   while the speaker gets its key. After that, only Voice can talk to it.
   - Voice **never** adds the Flex without encryption. If it says the speaker answered without encryption,
     your build has no `encryption:` under `api:`. Put the bare `encryption:` back (6.2 step 2), flash it
     again, and add it again.
5. Add it **right after** you set it up, so nothing else on your network gets to it first.
6. Say the wake word and ask something short. **It worked if** you hear a reply from the speaker.

If you built the firmware **with** a fixed key anyway, open **Advanced: a port, or a key for firmware I
built** and type the key there before you add it.

---

## 9. Updates

Skypane doesn't host firmware for the Flex, so **there are no automatic updates**. To update:

1. Check Wkstr's repository for new commits, and read what changed.
2. Change the pinned commit (`flex_ref`, with the full commit id) in your config (6.2 step 1) and rebuild.
3. Flash it wirelessly with `esphome run respeaker-flex.yaml` (pick the network option) or over USB.
4. Leave the DSP image alone unless Seeed releases a new one **and** the firmware notes say it's needed.

Keep your `respeaker-flex.yaml` and `secrets.yaml` safe. You need them for every update.

---

## 10. Reset

The Flex has **no mute or action button** for a factory reset. The firmware has a factory-reset setting, but
nothing triggers it on the Flex.

To reset:

1. **Remove the speaker from Skypane Voice** (Speakers page), and from Home Assistant if it's there.
2. Plug the XIAO into your computer and **flash the firmware again over USB** (section 6.3). To wipe the
   saved settings as well, erase the flash first (`esptool erase-flash`), then flash.
3. Add it again in Voice (section 8).

**If you reflashed it and didn't remove it first:** when the speaker comes back at the same address without
its old key, its row on the Speakers page shows **different speaker**, and **Find new speakers** lists it as
**different or reset**. Press **Set up again** (on its row or in that list) and confirm. Voice removes the old
entry and adds the speaker at that address with a new key. Its name and room stay; its settings and
permissions start fresh. If Voice says the speaker has a key of its own, your build still has a fixed key:
remove it (6.2 step 2) and flash again, or remove the speaker in Voice and add it with the key under
Advanced.

The **RST** button on the core board only restarts the DSP, and **SafeMode** is a Seeed DSP function. Neither
resets the Wi-Fi or the ESP32 settings.

---

## 11. Troubleshooting

| Problem | What to try |
|---|---|
| Build fails on a component or version | Check that ESPHome is 2026.10.0 or newer. Wkstr's packages point at formatBCE repositories that were archived or renamed (now `formatBCE/Respeaker-ESPHome-integration`). If GitHub no longer redirects them, the build can't fetch them. Whether the pinned versions still build with the newest ESPHome is **(unconfirmed)**. |
| No sound from the mics, or the wake word never triggers | The hardware package doesn't match the DSP image. Use `hardware.yaml` with the 16k image, or `hardware-48k.yaml` with the 48k image. If you used a 48k image, try the 16k image and `hardware.yaml`. |
| Audio sounds too fast, too slow or garbled | Same cause: the clock doesn't match. See the clock note in section 5. |
| You flashed the 4-Mic Array firmware by mistake | Unplug it. Reflash the Flex DSP image (section 5), then this guide's firmware (section 6). |
| Voice can't find it | Use the IP address. Check that Voice and the speaker are on the same network and that port 6053 isn't blocked. |
| Voice asks for a key | Your build still has a fixed key. Remove it (6.2 step 2) and reflash, or type the key under Advanced. |
| Voice says it answered without encryption | Your build has no `encryption:` under `api:`. Voice never adds the Flex that way. Put the bare `encryption:` back (6.2 step 2) and reflash. |
| Its row shows **different speaker** after a reflash | It no longer has the key Voice gave it. Press **Set up again** (section 10), or remove it and add it again. |
| It works, then stops listening | Home Assistant (or another system) may still be connected. Remove it there (section 3). |
| Volume is low or can't be changed much | Volume is set in software only. The ESP32 can't control the codec on the Flex. |
| The XIAO isn't found over USB | Use a data cable. Hold BOOT while you plug it in. |

---

## 12. Known limits

- **Untested with Skypane Voice.** Wkstr reports both the 16k and 48k images working, but only with Home
  Assistant.
- **No ready-made firmware, web installer or automatic updates.** You build, flash and update it yourself.
- **No lights.** Voice won't show LED or light-color options for this speaker.
- **Mic mute is software only.** The firmware has a **Microphone Mute** switch. There's no hardware mute
  button and no red mute light, so there's no hardware guarantee the mics are off.
- **No button for Wi-Fi reset or factory reset.** Reset means reflashing over USB.
- **Volume is software only**, and the audio may run at 16 kHz. How well the wake word and media playback
  work at 16 kHz is **(unconfirmed)**.
- **Uncertain license.** Wkstr's repository has no license, so it's unclear whether builds may be shared.
- **Wkstr's project** isn't Seeed's official firmware. Whether Wkstr is linked to Seeed is **(unconfirmed)**,
  even though the firmware name starts with "seeedstudio.".

---

## Credits and sources

- Firmware YAML: Wkstr, <https://github.com/Wkstr/Respeaker-Flex-ESPHome-integration>
- Components (respeaker_xvf3800, satellite core, decimator): formatBCE,
  <https://github.com/formatBCE/Respeaker-ESPHome-integration>
- DSP images: Seeed Studio, <https://github.com/respeaker/reSpeaker_Flex>
- Seeed wiki: <https://wiki.seeedstudio.com/respeaker_flex_xiao_introduction/>,
  <https://wiki.seeedstudio.com/respeaker_flex_introduction/>,
  <https://wiki.seeedstudio.com/respeaker_flex_xiao_doa_vad/>
- Discussion on the Flex and the 4-Mic Array firmware:
  <https://github.com/formatBCE/Respeaker-XVF3800-ESPHome-integration/issues/45>
