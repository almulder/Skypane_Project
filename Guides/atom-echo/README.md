# M5Stack Atom speakers with Skypane Voice

This guide walks you through setting up a small M5Stack voice speaker with Skypane Voice. Skypane Voice is a
self-hosted voice assistant that runs in one Docker container. You don't need Home Assistant.

[Back to the Guides index](../README.md)

Take it one step at a time. Each step says what you should see before you move on. Anything we haven't
checked on a real device is marked **(unconfirmed)**.

You need **Skypane Voice 1.0 or newer**. Older test versions may not have the guided setup, the
"Is this your speaker?" check, or the Atom Echo in the model list.

---

## 1. Which M5Stack speaker do you have?

| Speaker | Works with Voice today? | How Voice adds it |
|---|---|---|
| **Atom Echo** (the original small cube, also sold as **Atom Voice**) | **Supported, not yet tested by us on a real Atom Echo** | Without encryption. You tick **Allow without encryption**. |
| **Atom VoiceS3R** (formerly Atom EchoS3R) | **In the model list, but not yet tested end to end with Voice.** See [its own guide](../m5stack-atom-voices3r/README.md) | Depends on the firmware you install: see its guide |
| **Voice Pyramid base** (formerly Echo Pyramid) **with an AtomS3R** on top | **In the model list, but untested with Voice.** See [its own guide](../m5stack-voice-pyramid/README.md) | See its guide |

> **Newer models have their own guides now.** Skypane Voice has the Atom VoiceS3R and the
> Voice Pyramid + AtomS3R in its model list. For those, follow
> [M5Stack Atom VoiceS3R](../m5stack-atom-voices3r/README.md) and
> [M5Stack Voice Pyramid + AtomS3R](../m5stack-voice-pyramid/README.md). Section 10 is older
> background on them, from before Voice listed them.

Most of this guide covers the **Atom Echo**. The newer models have their own guides (linked above).
[Section 10](#10-the-newer-models-atom-voices3r-and-voice-pyramid--atoms3r) keeps the older notes about them.

> **Warning: don't put an original Atom Echo (Atom Voice) on the Voice Pyramid base.** M5Stack lists the
> Atom Voice as not compatible with the base, and fitting it may damage it
> ([M5Stack's Voice Pyramid page](https://docs.m5stack.com/en/atom/Voice_Pyramid)). The Pyramid is meant
> for an **AtomS3R** controller.

### What the Atom Echo is

The Atom Echo is a cube about 24 mm (1 inch) wide. It has one microphone, a tiny speaker, one button
(the top of the cube is the button), one colored light, and a USB-C port. It's cheap and fine for a desk,
a bathroom or a closet. Its hearing and its speaker are the weakest of the speakers Voice supports, so it
works best within a few feet of you. For a large or noisy room, pick a [reSpeaker XVF3800](../respeaker-xvf3800/README.md) or a
[Home Assistant Voice PE](../voice-pe/README.md) instead.

### Where to buy

- M5Stack's own shop: <https://shop.m5stack.com/> (search for "Atom Echo" or "Atom Voice")
- Electronics resellers that carry M5Stack, such as DigiKey, Mouser, Adafruit, The Pi Hut or Switch Science.
  Check that the product code matches the one in M5Stack's shop.

### Before you start: what "no encryption" means

ESPHome's own firmware for the Atom Echo has **no encryption**. Voice normally gives each speaker its own
private key, so that only Voice can talk to it. The Atom Echo can't take a key, so:

- Anything on your home network could listen to it, or pretend to be it.
- Voice can do for it whatever you allow on the **Safety** and **Devices** pages, unlocking and disarming
  included. Think about what you allow from this speaker.
- Voice asks you first, every time. Only Voice's owner account, signed in on the Voice page, can add it. Voice checks
  its MAC address (the speaker's hardware address) before adding it and refuses one that doesn't report a
  real one.
- Voice can't update its firmware. You update it by USB yourself ([section 8](#8-updates)).

If that isn't acceptable on your network, use a speaker with encryption ([reSpeaker XVF3800](../respeaker-xvf3800/README.md), reSpeaker Lite
or [Home Assistant Voice PE](../voice-pe/README.md)).

---

## 2. What you need

- The Atom Echo.
- A **USB-C cable that carries data**. Many cheap cables only charge. If no port shows up later, try
  another cable.
- A **computer with Chrome or Edge** for the firmware install. A phone, an iPad, or Safari won't work
  here.
- Your **2.4 GHz Wi-Fi** name and password. The Atom Echo can't join a 5 GHz-only network.
- Skypane Voice running and reachable from your network, version 1.0 or newer, with its
  **Voice URL** set (`SKYPANE_VOICE_URL`). The speaker fetches its replies from that address. Voice will
  tell you if it's missing.
- Optional but recommended: a **fixed address** (a DHCP reservation) for the speaker in your router, so it
  keeps the same IP address.
- A USB power supply (5 V) for where the speaker will live. Any phone charger will do.

---

## 3. If it was in Home Assistant before: remove it there first

Skip this if the speaker is new.

An ESPHome speaker without encryption answers to anything that connects, and it can only use one voice
system at a time. If Home Assistant still has it, the two will fight over it.

1. In Home Assistant, open **Settings → Devices & services → ESPHome**.
2. Click the Atom Echo, open its **⋮** menu, and choose **Delete**.
3. If you also use the ESPHome dashboard (Device Builder) and don't need it there any more, delete it there
   too.

Then reset it ([section 4](#4-factory-reset)). A reinstall alone may keep its old Wi-Fi settings, so
use the button reset or a full erase.

---

## 4. Factory reset

You need this when the speaker is stuck on an old Wi-Fi network, or before giving it to someone.

- **With the button:** press and hold the top of the cube for about **10 seconds**, then let go. The
  speaker forgets its Wi-Fi and restarts. **(unconfirmed on a real device: this is what ESPHome's
  Atom Echo firmware is set up to do.)**
- **Full erase by USB:** ESPHome's Ready-Made Projects installer doesn't offer to erase the speaker, and
  installing over the old firmware can keep its saved Wi-Fi. To wipe it completely, plug it in, open
  **ESPHome Web** (<https://web.esphome.io>) in Chrome or Edge, press **Connect**, pick the port, press
  **Prepare for first use**, and turn on **Erase the device first** before you install. That wipes
  everything, saved Wi-Fi included, and puts a blank ESPHome on it. Then install the speaker firmware
  again ([section 5](#5-install-the-firmware-usb-one-time)). Use this if the speaker had other firmware, or
  the button reset doesn't work. Without that page, `esptool --port COM4 erase-flash` does the same wipe
  (use your own port; [section 5](#if-the-ready-made-projects-page-doesnt-work) says where to get `esptool`).
  **(unconfirmed on a real device.)**

After a reset the speaker needs Wi-Fi again ([section 6](#6-put-it-on-wi-fi)).

---

## 5. Install the firmware (USB, one time)

The Atom Echo needs **ESPHome's own voice assistant firmware**. Voice never downloads or installs firmware
itself. It sends you to ESPHome's installer.

The easiest way to start is inside Voice:

1. Open Voice and go to the **Speakers** page.
2. Scroll down to **Add a speaker**, to the box **Set up a new speaker**.
3. Under **Which speaker is it?**, press **M5Stack Atom Echo** (in **Boards you build into a speaker**). The
   **Guide ↗** link beside it opens this guide.
4. Under **Where is your speaker now?**, choose **New, wiped, or set up with something else**.
5. Voice shows the steps, a yellow note about encryption, and a button **Open the installer ↗**. Press it.
   It opens ESPHome's **Ready-Made Projects** page (<https://esphome.io/projects/>) in a new tab.

On ESPHome's page:

6. Choose **Voice assistant**, then **M5Stack Atom Echo Development Kit**. (These were the names on
   2026-12-28. They change from time to time.)
7. Plug the Atom Echo into the computer with the data cable.
8. Press **Connect**. Chrome shows a list of ports. Pick the one that appeared when you plugged it in.
   If nothing new appears, try another cable or USB port. The Atom Echo uses an FTDI USB chip. If no
   port appears on Windows, install the FTDI driver:
   - Download `FTDI_Windows_Desktop_x64_2.12.36.20.zip` from M5Stack's Atom Voice page
     (<https://docs.m5stack.com/en/atom/atomecho>), or use a copy you saved. The page also has files for
     Windows on ARM and for Mac.
   - Unzip it and plug in the Atom Echo.
   - Open **Device Manager**. Find the device that isn't recognized, usually called `M5Stack` or
     `USB Serial`, and install the driver from the unzipped folder.
   - If it still isn't recognized, install the driver a second time. M5Stack says some computers need that.
9. Press **Install** and confirm. Don't unplug it while it installs. It takes a minute or two.
10. When it's done, the installer may offer to set up Wi-Fi. If it does, pick your 2.4 GHz network and type
    its password. If it doesn't, go on to [section 6](#6-put-it-on-wi-fi).

When it's idle and waiting for the wake word, the light is a soft white (the listen light). You can turn it
off in its settings ([section 9](#9-settings-worth-knowing)).

### If the Ready-Made Projects page doesn't work

You can install the same firmware from a file. **(unconfirmed on a real device.)**

1. Get `m5stack-atom-echo-esp32.factory.bin`, version **26.6.1**, from
   <https://github.com/esphome/wake-word-voice-assistants/releases/tag/26.6.1>, or use a copy you saved.
2. Plug in the Atom Echo and open **ESPHome Web** (<https://web.esphome.io>) in Chrome or Edge. Press
   **Connect**, pick the port, press **Install**, and choose the file.
3. If ESPHome Web isn't available either, use Espressif's `esptool` (version 5, from
   <https://github.com/espressif/esptool/releases>). Unzip it, put the firmware file in the same folder as
   `esptool`, open a terminal in that folder, and run this with your own port in place of `COM4`:

   ```sh
   esptool --port COM4 write-flash 0x0 m5stack-atom-echo-esp32.factory.bin
   ```

   On Linux the port looks like `/dev/ttyUSB0`. On Linux and Mac, and in Windows PowerShell, type `./esptool`
   instead of `esptool`.
4. Go on to [section 6](#6-put-it-on-wi-fi). The speaker's own hotspot works without any website.

---

## 6. Put it on Wi-Fi

Skip this if the installer already did it.

Pick one:

- **The speaker's own hotspot:** after the install, a speaker with no Wi-Fi starts its own Wi-Fi network,
  named after the speaker (something like `m5stack-atom-echo-xxxxxx`). It's open: it has no password. Join
  it from a phone or computer. A page should open by itself. If it doesn't, open `http://192.168.4.1` in a
  browser. Pick your 2.4 GHz network, type its password, and save.
- **By USB:** plug it into the computer, open **ESPHome Web** (<https://web.esphome.io>) in Chrome or Edge,
  press **Connect**, pick the port, then **⋮** → **Configure Wi-Fi**. The Ready-Made Projects installer's
  own Wi-Fi prompt after an install (step 10) works the same way.

**Bluetooth setup doesn't work on the Atom Echo.** The firmware ESPHome's installer puts on it has no
Improv Wi-Fi over Bluetooth. Voice's own **Has the firmware but isn't on Wi-Fi** steps mention **Improv
Wi-Fi** over Bluetooth: skip that and use one of the options above.

You can't set up Wi-Fi inside the Voice page itself. Browsers only allow that on secure (https) pages, and
Voice uses plain http on your home network.

---

## 7. Add it in Voice

1. On the **Speakers** page, press **Find new speakers**. Voice searches your network. This can take up
   to about a minute. You can search again after about 30 seconds.
2. The Atom Echo shows in the list with a warning that its firmware has no encryption, and a button
   **Add without encryption**. Press it.
   - Not in the list? Your router's device list shows its IP address. Type it as **Speaker's address**
     in the form (for example `<SPEAKER_IP>`, the IP address, not a name like `speaker.local`), then press
     **Test (optional)**.
3. Voice fills in the form and opens **Is this your speaker?**. Check what it shows:
   - **Model:** M5Stack Atom Echo
   - **Name:** the speaker's name, like `m5stack-atom-echo-xxxxxx`
   - **Address**, **MAC** and **Firmware**
   If it's not your speaker, press **No, that's not it**.
4. Check the **Name** (for example `Office`) and the **Room**.
5. Read the yellow warning. When you came from the list, **Allow without encryption for this speaker** is
   already ticked. You can untick it. If you typed the address, tick it yourself. **Yes, add it** stays
   greyed out until it's ticked.
6. Press **Yes, add it** (or **Add speaker**).

You need to be signed in on the Voice page with Voice's owner account to add a speaker without encryption.

Voice won't add it if:
- it doesn't report its real MAC address,
- another speaker without encryption with the same MAC is already added, or
- a different device answers at that address than the one you confirmed. Search again and confirm the new
  one.

Now say the wake word. It's **"Okay Nabu"** unless you changed it ([section 9](#9-settings-worth-knowing)).
You can also press the button once.

---

## 8. Updates

Voice **can't** update an Atom Echo, because it has no encryption. To update it:

1. Plug it into a computer with the data cable.
2. Open ESPHome's Ready-Made Projects page (<https://esphome.io/projects/>), choose the Atom Echo,
   **Connect**, and **Install**, as in [section 5](#5-install-the-firmware-usb-one-time).
3. It should keep its Wi-Fi **(unconfirmed)**. Voice should find it again by itself. If its IP address
   changed, Voice looks for it by its MAC address and shows **Moved to a new address**. If it still shows
   **offline**, remove it on the Speakers page and add it again.

Update only when something isn't working or a new ESPHome release fixes something you need.

---

## 9. Settings worth knowing

On Voice's **Speakers** page, press **Settings** on the speaker's row to open its panel. What you see there comes from the speaker
itself. These are the ones that matter on the Atom Echo:

- **Wake word engine location:** keep it on **On device**. The other choice, **In Home Assistant**, sends
  audio to a server to listen for the wake word. Voice doesn't listen for wake words itself, so in that
  mode the speaker won't work properly: it may react to anything it hears, or not at all. **(unconfirmed:
  which of the two happens.)**
- **Wake word:** the firmware includes **Okay Nabu**, **Hey Jarvis** and **Hey Mycroft**. If the firmware
  offers the list, Voice shows a **Wake word** choice; if not, it shows **Listens for** with the word it uses.
  Which one you see on the Atom Echo is **(unconfirmed)**. The firmware starts with Okay Nabu.
- **Use listen light:** a soft white light while it's waiting for the wake word. Turn it off for a dark
  bedroom.
- **Follow-up:** how long Voice keeps listening after an answer, so you can reply without the wake word.
- Voice's own settings for the speaker: **name**, **room**, and **on/off**.

What the light means:

| Light | Meaning |
|---|---|
| Off, or soft white | Waiting for the wake word |
| Blue, slowly pulsing | Listening to you |
| Blue, quickly pulsing | Thinking |
| Blue, steady | Talking |
| Red for 2 seconds | Something went wrong |
| Green, quickly pulsing | A timer is ringing. Press the button to stop it. |

The button: one press stops a ringing timer, or else starts listening without the wake word. Holding it for
about 10 seconds resets the speaker ([section 4](#4-factory-reset)).

Not on the Atom Echo: a mute switch, a volume knob, a light ring, Beam lock, and firmware updates from Voice.
Those belong to other speakers.

---

## 10. The newer models: Atom VoiceS3R and Voice Pyramid + AtomS3R

> Skypane Voice 1.0 has their own guides:
> [Atom VoiceS3R](../m5stack-atom-voices3r/README.md) and
> [Voice Pyramid + AtomS3R](../m5stack-voice-pyramid/README.md). Use those. The notes below are kept for older
> versions of Voice.

**Older test versions of Voice didn't list these.** Voice's guided setup doesn't offer them, and nobody has tested
them with Voice. Everything in this section is **(unconfirmed)**.

What they are:

- **Atom VoiceS3R** (formerly Atom EchoS3R): the successor to the Atom Echo. It's about the same size,
  with a faster chip and more memory, one microphone, and a small speaker.
- **Voice Pyramid** (formerly Echo Pyramid) base with an **AtomS3R** controller: a small speaker base with
  a real speaker, four RGB light bars and touch sliders. The AtomS3R clips on top and does the work. It's
  still a one-microphone desk or small-room speaker.
  - Buy an **AtomS3R** for the Pyramid. The AtomS3R comes in two screen versions (ST7735 and GC9107
    display controllers), and M5Stack offers a firmware build for each: pick the one that matches yours.
  - **Don't put an original Atom Echo (Atom Voice) on the Pyramid** (see the warning at the top). The Atom
    VoiceS3R also appears not to fit it.

How they would probably work with Voice:

1. M5Stack publishes ESPHome configurations for both
   (<https://github.com/m5stack/esphome-yaml>). They need **ESPHome 2026.12.0 or newer** if
   you build them yourself.
2. Unlike the Atom Echo, these configurations ask for **encryption without a fixed key** ("keyless"). That
   means the speaker waits for a key, and Voice would give it its own private key when you add it, as it
   does for a [reSpeaker](../respeaker-xvf3800/README.md).
3. To install the firmware, by USB the first time, either:
   - use M5Stack's ready-built firmware: its Home Assistant guides for these models link to it (flash it with
     M5Stack's WebBurner, then set up Wi-Fi with ESPHome Web). M5Stack's GitHub release 2026.12.1
     has ready-built files made from configurations that wait for a key. The two newer guides name the exact
     files. Or
   - build and install it yourself with the ESPHome Device Builder (ESPHome's dashboard, which also runs on
     its own in Docker, without Home Assistant).

   M5Stack's configurations include Improv Wi-Fi over USB and over Bluetooth.
4. In Voice, open **Another ESPHome voice speaker** on the Speakers page and follow its three steps: reset,
   Wi-Fi, then **Find new speakers** and **Add**. Voice shows **Is this your speaker?** and then gives it its
   key. The **Model** line would show what the speaker reports, not a name from Voice's list.
5. Voice would only update its firmware if the configuration includes an update feed. **(unconfirmed)**

If you try one, please open an issue on this repository with what worked, so it can be added to Voice's model list.

---

## 11. Troubleshooting

**No port shows up in the installer**
- Try another USB-C cable. Many only charge.
- Try another USB port, directly on the computer, not on a hub.
- Use Chrome or Edge on a computer, not a phone.
- On Windows, install the FTDI driver ([section 5](#5-install-the-firmware-usb-one-time), step 8) and try
  again.

**Find new speakers doesn't list it**
- Check it's on your **2.4 GHz** Wi-Fi: your router should list it.
- Voice searches the network it's on (and the networks of speakers already added). A speaker on another
  network or guest Wi-Fi won't show. Type its IP address in the form instead.
- Voice leaves out a speaker without encryption that doesn't report its MAC address, or doesn't report
  itself as a voice speaker. Type its IP address and press **Test (optional)** to see why.
- If the list shows **a blank ESPHome board** ("Found 1 blank board: install the speaker firmware
  first."), it only has ESPHome Web's blank firmware, not the speaker firmware. Press **Set up** on it, or
  do [section 5](#5-install-the-firmware-usb-one-time).
- If it's still in Home Assistant, remove it there ([section 3](#3-if-it-was-in-home-assistant-before-remove-it-there-first)).

**"This speaker doesn't say its MAC address, so Voice can't add it without encryption."**
- The firmware isn't ESPHome's own Atom Echo firmware, or is very old. Reinstall it ([section 5](#5-install-the-firmware-usb-one-time)).

**"This answers without encryption on the usual speaker port (6053)…"**
- Voice didn't recognize it as an Atom Echo with ESPHome's own firmware. If you built your own firmware for
  it, Voice only allows it with encryption: add an `api: encryption:` section to your configuration and
  add it as **Another ESPHome voice speaker**.

**"A speaker with the same MAC address is already added without encryption."**
- It's already on the Speakers page, maybe under another name or address. Remove the old one first.

**Voice says a different device answers at that address** (the **different device** pill)
- Your router gave its address to something else. Voice looks for the speaker by its MAC address and moves
  it to its new address by itself if it finds it.
- **Set up again** isn't for the Atom Echo: it's only for speakers with encryption. If it doesn't come back,
  remove it and add it again. Press **Find new speakers** again and confirm the right
  speaker. Give it a fixed address in your router so it doesn't happen again.

**It doesn't wake up**
- Check **Wake word engine location** is **On device** ([section 9](#9-settings-worth-knowing)).
- Say "Okay Nabu" clearly, within a few feet. The Atom Echo has one small microphone.
- Press the button once: if it listens then, the wake word or the distance is the problem.

**It wakes up but nothing answers, or the light turns red**
- Check Voice's **Log** page: it shows each request step by step.
- Check the Voice URL is set and reachable from the speaker's network.

**It worked, then stopped after a router restart**
- Its IP address probably changed. Voice looks for it by its MAC address and shows **Moved to a new
  address** (or **Found at a new address**) when it finds it. If it stays **offline**, remove it and add it
  again. Give it a fixed address in your router so it doesn't happen again.

---

## Credits

Atom Echo firmware by ESPHome (<https://github.com/esphome/wake-word-voice-assistants>). Atom VoiceS3R and
Voice Pyramid configurations by M5Stack (<https://github.com/m5stack/esphome-yaml>). M5Stack, Atom Echo,
Atom Voice, Atom VoiceS3R, AtomS3R and Voice Pyramid are names of M5Stack. This guide isn't made or endorsed
by M5Stack, ESPHome or the Open Home Foundation.

---

[Back to the Guides index](../README.md)
