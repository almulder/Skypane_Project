# Seeed reSpeaker XVF3800 with Skypane Voice

This guide shows how to set up a Seeed reSpeaker XVF3800 as a speaker for Skypane Voice. Skypane Voice is a
self-hosted voice assistant that runs in one Docker container. You don't need Home Assistant.

[Back to the Guides index](../README.md)

Go through the steps in order. Each one says what you should see when it worked.

> **Version needed:** the Speakers page features in this guide (Set up a new speaker, Find new speakers,
> "Is this your speaker?", Set up again, firmware updates and the reSpeaker settings) need **Skypane Voice 1.0
> or newer**.

---

## 1. What it is

The reSpeaker XVF3800 is a round board from Seeed Studio with:

- **4 microphones** and an XMOS XVF3800 sound chip (the "DSP"). The DSP cleans up the sound: it cancels echo,
  reduces noise and aims the microphones at the person talking.
- A small **XIAO ESP32-S3** board that runs the speaker firmware and connects to Wi-Fi.
- A ring of **12 colored lights** (LEDs).
- A **Mute** button. It turns off the microphones inside the sound chip, and a red light shows it.
- A **speaker connector** (JST) with a built-in amplifier, and a **3.5 mm headphone jack**.

With the Skypane firmware it listens for the wake word on the device. When it hears the wake word, it sends
your request to Skypane Voice and plays the reply.

The firmware is formatBCE's
[Respeaker-ESPHome-integration](https://github.com/formatBCE/Respeaker-ESPHome-integration) (GPLv3 / MIT),
built by Skypane. Skypane's build gets updates from Skypane's own page (see section 9).

### Where to buy

Buy it from the Seeed Studio store or one of Seeed's resellers. **Get the version with the XIAO ESP32-S3.**
The reSpeaker XVF3800 comes in two versions:

| Version | Works with this guide? |
|---|---|
| reSpeaker XVF3800 **with XIAO ESP32-S3** | Yes |
| reSpeaker XVF3800 USB Mic Array (no XIAO) | Not as sold. Without the XIAO board it's a USB microphone for a computer and has no Wi-Fi. Buy the XIAO version |

---

## 2. What you need

- **The reSpeaker XVF3800 with XIAO ESP32-S3.**
- **A speaker.** The board has no speaker of its own. Use one of these:
  - A small passive speaker with a **JST plug** that fits the board's speaker connector. Seeed says the
    connector supports speakers up to **5 W**. formatBCE notes that the amplifier on the board starts to
    distort above **about 2.5 to 3 W**, so don't turn it up too far.
  - **Or** a powered speaker (one with its own power) plugged into the **3.5 mm jack**.
- **A case (optional).** The speaker works without one. Seeed's wiki describes a case held together by three
  clips and links 3D files for printing one.
- **A computer with Chrome or Edge.** You need it once, to install the firmware over USB. A phone, an iPad,
  Safari or Firefox won't work: the installer uses Web Serial, which only Chrome and Edge on a computer support.
- **A USB-C cable that carries data.** Some cables only charge. If no port shows up when you press Connect
  (step 4), try another cable.
- **A power supply** for the speaker's everyday use: any good USB power adapter with a USB-C cable.
- **Your 2.4 GHz Wi-Fi name and password.** The ESP32-S3 can't use 5 GHz Wi-Fi.
- **Skypane Voice 1.0 or newer**, running on a machine on the **same network** as the speaker.

Throughout this guide, `<VOICE_ADDRESS>` means the address you open Skypane Voice at (for example
`http://<VOICE_IP>:8770`), and `<SPEAKER_IP>` means the speaker's IP address on your network.

---

## 3. Was it ever in Home Assistant? Do this first

**Skip this section if the speaker is new, or if it was never added to Home Assistant or any other system.**

When Home Assistant adds a speaker, it gives the speaker its own encryption key. Skypane Voice can't connect to
a speaker that has a key from another system. Also, an ESPHome speaker sends its voice to **one** system only.
So:

1. **Delete it from Home Assistant.** In Home Assistant, go to **Settings → Devices & services → ESPHome**,
   open the reSpeaker, then use the **⋮** menu and choose **Delete**.
2. **Factory reset the speaker** (see section 8). Installing the firmware again (section 4) also gives it a
   fresh start.

If you skip this, Voice's search shows it as **"Belongs to another system (for example Home Assistant): delete
it there and reset it first, then search again."**

---

## 4. Install the firmware (once, over USB)

You can start in Voice, which leads you to the right page:

1. Open Skypane Voice at `<VOICE_ADDRESS>` and go to **Speakers**.
2. Under **Add a speaker**, in **Set up a new speaker**, pick **Seeed reSpeaker XVF3800**.
3. For **Where is your speaker now?**, choose **New, wiped, or set up with something else**.
4. Read the checklist, then press **Open the installer ↗**. The installer opens in a new tab.

Or go straight to the installer:
**https://almulder.github.io/Skypane_Project/speakers/respeaker-xvf3800/**

### On the installer page

1. **Plug the USB-C cable into the small XIAO board's USB-C port.** Don't use the USB-C port next to the
   headphone jack: that one is for the sound chip (XMOS), not for the firmware.
2. Press **Connect**. Your browser shows a list of ports. Pick the speaker's port and press **Connect** in that
   list.
   - **No port in the list?** Try another USB-C cable (it may be charge-only), or another USB port on the
     computer.
   - **Still nothing?** Unplug the speaker. Hold the **BOOT** button on the XIAO board, plug the cable back in
     while holding it, then let go. Press **Connect** again.
3. Press **Install** and confirm. The install takes a few minutes. Keep the cable plugged in.
4. When it says **Installation complete!**, press **Next**.
5. When it asks for Wi-Fi, pick your **2.4 GHz** network, type its password and press **Connect**. (This is
   Improv Wi-Fi over USB.) If the Wi-Fi step doesn't appear or fails, wait a few minutes for the sound chip
   update (below), then use section 5.
6. When it says **Device connected to the network!**, press **Visit Device**. (The installer names the button
   that way, but it opens section 6 of this guide, "Add it in Skypane Voice".) There's no Home Assistant
   button: Skypane Voice adds the speaker. **Skip** is fine too: then go to section 6 yourself. If the
   installer goes straight to its menu instead (the speaker was already on Wi-Fi), press **Visit Device** there.

The installer page also says this under the **Connect** button.

At the time of writing, the installer page offers firmware **2026.12.6-s2** (formatBCE's 2026.12.6), built
with ESPHome 2026.12.1. Newer releases may be listed there later.

### If the installer page doesn't work

You can install the same firmware from a file. **(We have not tried this on a real speaker.)**

1. Download `firmware-esp32s3-2026.12.6-s2.bin` from the
   [release page](https://github.com/almulder/Skypane_Project/releases/tag/respeaker-xvf3800-2026.12.6-s2).
   Don't use the `.ota.bin` file: that one is only for updates.
2. Install Python 3.10 or newer, then run `python -m pip install esptool`.
3. Plug the USB-C cable into the **XIAO** board's port and run this in the folder with the file:

   ```
   python -m esptool --chip esp32s3 write-flash 0x0 firmware-esp32s3-2026.12.6-s2.bin
   ```

   If it can't find the speaker, hold the XIAO's **BOOT** button while you plug it in, then try again.
4. Leave the speaker plugged in and wait a few minutes: it may be updating its sound chip (see the next part).
   Then set up Wi-Fi (section 5, Way 1). If the Wi-Fi page still can't find the speaker after that, unplug it,
   plug it back in and wait a few minutes again.

Installing from a file may keep the speaker's old settings and key **(unconfirmed)**. If it was used with
another system before, factory reset it too (section 8).

### Important: don't unplug it after the first start

The first time the speaker starts with new firmware, it may **update its sound chip (DSP)**. That takes a few
minutes, and the speaker doesn't join Wi-Fi until it's done.

> **Don't unplug it during this update.** If the power goes off in the middle, the sound chip can stop
> working. Wait until the lights settle and the speaker shows up on your network.

If the sound chip does stop working, see "The sound chip (DSP) says Update failed or No response" in section 10.

---

## 5. Wi-Fi setup (if it isn't on Wi-Fi yet)

**Skip this if you set Wi-Fi in the installer.**

Use this if the speaker already has the firmware but isn't on your Wi-Fi, for example after a factory reset or
a change of Wi-Fi password. In Voice, under **Set up a new speaker**, pick the reSpeaker and choose **Has the
firmware but isn't on Wi-Fi**. Voice shows the same two ways:

**Way 1: Bluetooth (no cable)**

1. On a computer or Android phone with Bluetooth, open **https://www.improv-wifi.com/** in **Chrome**. (This
   doesn't work on an iPhone or iPad.)
2. Press **Connect** and pick the reSpeaker.
3. When it asks, **press the speaker's Mute button.** This proves you're standing next to it.
4. Pick your **2.4 GHz** network, type its password and connect.
5. When it says **Provisioned!**, press **Next**. It opens section 6 of this guide.

Bluetooth is only on while the speaker has no Wi-Fi. It turns off once the speaker connects, and comes back if
the Wi-Fi is lost.

**Way 2: USB from a computer**

1. Plug it into the XIAO board's USB-C port.
2. Open the installer page (section 4) and press **Connect**.
3. Choose **Connect to Wi-Fi** (or **Change Wi-Fi**), not Install. You don't need to install again.

**How to tell it worked:** your router's device list shows a new device with a name like
`respeaker-xvf3800-xxxxxx` (the last six characters are different on each speaker). That entry also shows its
IP address, which is your `<SPEAKER_IP>`.

---

<!-- The installer's next_url links to this heading: don't rename it. -->
## 6. Add it in Skypane Voice

**Add it right after setting it up.** Until Voice gives it a key, any device on your network could pretend to
be it.

The **Visit Device** button in the installer (or **Next** after Bluetooth Wi-Fi setup) brings you here, and so
does **Visit Device** in the installer's menu later. The steps are in Voice, not on the installer page.

1. In Voice, go to **Speakers**. Under **Add a speaker**, press **Find new speakers**. (You can also press
   **It's done: find my speaker** in the setup guide.)
   - The search looks on the network of the address Voice runs at. A search can take up to about a minute.
     After one, you can search again after about 30 seconds (the button shows the countdown).
2. Your reSpeaker shows up in the list. Press **Add** next to it. Voice fills in the form below with the
   speaker's address, sets **Name** to its network name (`respeaker-xvf3800-xxxxxx`) and guesses a **Room**.
3. **Before you press anything else**, change **Name** to something you'll recognize (like "Office") and pick
   the **Room** in the form. "Yes, add it" uses whatever is in these two fields. (You can rename it later with
   the **Rename** button on its row.)
4. Voice also shows **Is this your speaker?** with its model, name and MAC address. Check them:
   - The **model** should be the Seeed reSpeaker XVF3800.
   - The **name** should match what your router shows (`respeaker-xvf3800-xxxxxx`).
   - The **MAC** should match your router's entry for it.

   If they don't match, press **No, that's not it**.
5. If they match, press **Yes, add it**. This adds the speaker. Voice shows "Adding… (giving the speaker its
   key can take up to 15 seconds)" while it gives the speaker **its own private encryption key**. You never
   need to know or type this key. Voice also notes its MAC address and checks it every time it connects, so
   another device can't take its place.

**Not in the list?** Type `<SPEAKER_IP>` in **Speaker's address** (the IP address, not a name like
`speaker.local`), fill in Name and Room, then press **Test (optional)**. Voice shows **Is this your
speaker?**: check it as in step 4, then press **Yes, add it**.

Leave **Advanced** alone. The port (6053) and the encryption key there are only for firmware you built
yourself with your own key.

You don't need **Allow without encryption** for this speaker. That box is only for speakers whose firmware has
no encryption (like the [M5Stack Atom Echo](../atom-echo/README.md) or ESP32-S3-BOX). The reSpeaker gets a key.

### Try it

Say **"Okay Nabu"** and then a question. The lights change while it listens, and the reply plays on your
speaker.

The firmware has these wake words: **Okay Nabu, Hey Jarvis, Hey Mycroft** and **Kenobi**. You choose which one
it listens for in the speaker's settings (section 7).

---

## 7. Settings worth knowing

In **Speakers**, press **Settings** on the reSpeaker's row. The panel shows the speaker's own settings. It opens
with a **Wake word** section, and the rest are grouped under headings such as **Controls**, **Settings**,
**Advanced (for tinkerers)** and **Diagnostics**. The speaker must be online to change them.

| Setting | What it does |
|---|---|
| **Wake word** (top of the panel) | Choose **Okay Nabu**, **Hey Jarvis**, **Hey Mycroft** or **Kenobi**. It listens for the one you pick. |
| **Microphone off (privacy)** | Stops it listening, even for the wake word. Same as the Mute button. |
| **Wake word sensitivity** (in the Wake word section) | More sensitive hears you from further away, but may wake by mistake. |
| **Wake word threshold** (slider, 0-99) | **0** (the default) turns it off, and the sensitivity above decides. **1-99** sets one cutoff for every wake word. Lower wakes more easily, and more often by mistake. Higher is stricter. Start at 0 and only change it if the sensitivity choices don't suit your room. |
| **Beam lock** | Keeps the microphones aimed at you from the wake word until your request ends. Off by default. Turn it on if a TV or other people talking cause trouble. |
| **LED ring** | The idle look of the light ring (color and effect), or off. Off by default, so the ring is dark while it waits. Listening, timer, mute and error lights still show. |
| **Speaker volume** | How loud replies are. |
| **Sound chip (DSP)** (Diagnostics) | **OK** means the sound chip works. **Update failed** or **No response**: see section 10. |
| **Reflash the sound chip** (Diagnostics) | Installs the sound chip's firmware again. Only use it if the speaker hears nothing or plays nothing. A new board can show **OK** and still hear and play nothing (Seeed ships a sound chip build that doesn't work with this firmware): this fixes it. Keep it plugged in for a few minutes afterward. |

Other ESPHome settings (gain, logger and similar) are under **Advanced (for tinkerers)**. You can leave them as
they are.

**Output gain** (under **Advanced (for tinkerers)**, 0-6 dB, default 0): this adds up to +6 dB to the outputs.
formatBCE warns not to raise it when the board's own amplifier drives your speaker, because it distorts. It's
meant for an external amplifier on the headphone jack.

---

## 8. Factory reset

A factory reset erases the speaker's settings, its Wi-Fi and the key it got from Voice or Home Assistant.

1. **If it's in Home Assistant, delete it there first** (section 3). **If it's in Voice, remove it** from the
   Speakers page.
2. **Hold the Mute button.** After about **10 seconds** you hear a warning sound and the light ring pulses
   **orange**.
3. **Keep holding.** At about **22 seconds** you hear a second sound and the ring turns **red**.
4. **Let go.** It erases its settings and restarts.

To cancel, let go before the second sound. You hear a cancel sound and nothing is erased.

After a reset, put it back on Wi-Fi (section 5) and add it in Voice again (section 6).

**Reset it without removing it from Voice first?** (Or installed the firmware again, section 4.) Then its row
in **Speakers** shows **different speaker**, and **Find new speakers** lists it as **different or reset**. Put it
back on Wi-Fi first, then press **Set up again** (on its row or in the list). Voice removes the old entry and adds
the speaker with a new key. Its name and room stay, but its settings and permissions start fresh.

---

## 9. Firmware updates

The speaker downloads updates from Skypane's install page and checks them itself. **Voice never installs
anything on its own.** It only shows what's available and starts the install when you press the button.

1. In **Speakers**, open the reSpeaker's **Settings**.
2. Under **Firmware**, press **Check for updates**.
3. If a newer version is available, **Install update** appears. **Release notes** shows what changed.
4. Press **Install update**. Voice asks **Install <version> on <name>?**: keep it plugged in, it takes about
   2-5 minutes, and it restarts by itself. Press **Install now**.
5. Voice shows the progress, then "Installing / restarting". After the restart, **don't unplug it**: it may
   also be updating its sound chip for a few minutes. You can leave the page while it works.
6. When it's done, Voice says it's listening again.

Skypane's build follows **stable** releases only. It doesn't have formatBCE's "Firmware channel" (Beta /
Incubator) choice.

---

## 10. Troubleshooting

**No port shows up when I press Connect.**
Use a USB-C cable that carries data, and plug into the **XIAO** board's port (not the one by the headphone
jack). Still nothing? Hold the XIAO's **BOOT** button while you plug it in. Use Chrome or Edge on a computer.

**Voice's search doesn't find it.**
- Wait a few minutes after the first install: it may still be updating its sound chip, and it isn't on Wi-Fi
  until that's done.
- Check that it's on your **2.4 GHz** Wi-Fi and on the same network as Voice. Your router's device list should
  show `respeaker-xvf3800-xxxxxx`.
- Type `<SPEAKER_IP>` in **Speaker's address** and press **Test**.
- If Voice says to **set SKYPANE_VOICE_URL**, set that container variable to `http://<VOICE_IP>:8770` (this
  machine's address on your home network) and restart Voice. Or add the speaker by its IP address instead.

**Voice says "Belongs to another system (for example Home Assistant)"** or **"This speaker still has a key
from before"**.
It still has a key from another system. Delete it there (section 3), factory reset it (section 8), wait until
it's back on Wi-Fi, then search or press **Test** again.

**Its row says "different speaker" ("A different or reset speaker answers at this address").**
The speaker was reset or got new firmware while it was still in Voice, or another device now has its address.
If it's your reSpeaker, press **Set up again** (section 8). If Voice says the speaker "has a key of its own",
it still has a key from another system: reset it (section 8), wait until it's back on Wi-Fi, then press **Set up
again**. If it's a different device, press **Remove** and add your reSpeaker again (section 6).

**Voice says "The speaker turned Voice away."**
If you reset it a while ago, its setup window may have closed. Unplug it for a few seconds, plug it back in,
and add it within a few minutes. If that doesn't help, install the newest firmware (section 4).

**It's added, but nothing happens when I say the wake word.**
- Make sure the microphone isn't muted (red light, or **Microphone off** in Settings).
- If Home Assistant still has the speaker, the speaker may be sending its voice there. Remove it from Home
  Assistant.
- Check **Sound chip (DSP)** in Settings (next item).
- A new board can show **OK** and still hear and play nothing (Seeed ships a sound chip build that doesn't work
  with this firmware). Press **Reflash the sound chip** (Diagnostics) and keep it plugged in for a few minutes.
- Try a different wake word sensitivity, or the **Wake word threshold** slider.

**The sound chip (DSP) says Update failed or No response.**
- **Update failed:** restart the speaker (unplug it, wait a few seconds, plug it back in) and leave it plugged
  in so it can try again. Or press **Reflash the sound chip** in Settings and keep it plugged in. If it still
  says **Update failed** after that, use the USB steps under **No response** below.
- **No response:** put the sound chip's firmware back over USB. These steps come from formatBCE's
  [XVF3800 page](https://github.com/formatBCE/Respeaker-ESPHome-integration/blob/main/readme/xvf3800/README.md)
  and [Seeed's wiki](https://wiki.seeedstudio.com/respeaker_xvf3800_introduction/).
  1. Install **dfu-util**.
     - Windows: download `dfu-util-0.11-binaries.tar.xz` from <https://dfu-util.sourceforge.net/releases/>,
       extract it, and open a Command Prompt in its `win64` folder.
     - macOS: `brew install dfu-util`
     - Linux: `sudo apt install dfu-util`. Put `sudo` in front of the `dfu-util` commands below.
  2. Download [Seeed's firmware repository](https://github.com/respeaker/reSpeaker_XVF3800_USB_4MIC_ARRAY) as a
     **ZIP** (**Code > Download ZIP**) and extract it. Don't save the single file from the browser: it can get
     damaged. The file you need is `xmos_firmwares/i2s/respeaker_xvf3800_i2s_master_v1.0.9_48k.bin`. Don't use
     the `slave` file: the speaker stays silent with it.
  3. Start the chip in **Safe Mode**: unplug all power, hold the **Mute** button, and plug the USB cable from
     your computer into the **XMOS** USB-C port (the one next to the headphone jack). Let go when the red light
     flashes. This is needed because the chip's normal firmware for this speaker can't be updated over USB.
  4. Run `dfu-util -l`. You should see **reSpeaker DFU Upgrade** in the list.
     - Windows says `Cannot open DFU device` with `LIBUSB_ERROR_NOT_SUPPORTED`? Open
       [Zadig](https://zadig.akeo.ie/), choose **Options > List All Devices**, pick **reSpeaker 3800** or
       **reSpeaker XVF3800 4-Mic Array**, and install the **WinUSB** driver. Then do step 3 again.
  5. Run this, with the path to the file from step 2:

     ```
     dfu-util -R -e -a 1 -D respeaker_xvf3800_i2s_master_v1.0.9_48k.bin
     ```

     It worked if it ends with `Done!`. A warning about an invalid DFU suffix is normal.
  6. Unplug the cable, then power the speaker the way you normally do. It now installs its own newer sound chip
     firmware, which takes a few minutes. Don't unplug it. After that, **Sound chip (DSP)** should show **OK**.

**Replies sound distorted.**
Turn the volume down. Use a speaker within the board's limits (section 2), and don't raise Output gain with
the board's own amplifier.

**The update stopped or failed.**
Keep it plugged in and wait for it to restart. Then press **Check for updates** again and install again.

---

## Credits

- Firmware: [formatBCE/Respeaker-ESPHome-integration](https://github.com/formatBCE/Respeaker-ESPHome-integration)
  (GPLv3 / MIT), built by Skypane with ESPHome. Each Skypane release lists its exact sources.
- Wake word threshold slider adapted from
  [jercoates/respeaker-xvf3800-esphome-2026](https://github.com/jercoates/respeaker-xvf3800-esphome-2026).
- Hardware and XMOS DSP firmware: Seeed Studio.

---

[Back to the Guides index](../README.md)
