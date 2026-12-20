# M5Stack Atom VoiceS3R with Skypane Voice

This guide walks you through setting up an **M5Stack Atom VoiceS3R** (formerly called the **Atom EchoS3R**,
SKU **C126**) as a voice speaker for Skypane Voice. Skypane Voice is a self-hosted voice assistant that runs
in one Docker container. You don't need Home Assistant.

[Back to the Guides index](../README.md)

Take it one step at a time. Each step says what you should see before you move on. Anything we haven't
checked on a real device is marked **(unconfirmed)**.

You need **Skypane Voice 1.0 or newer**. Voice lists the Atom VoiceS3R on its Speakers page, with a **Guide ↗**
link back to this page.

---

## Status: read this first

Skypane Voice 1.0 lists the Atom VoiceS3R, but it has not been tested end to end on a real unit
yet **(unconfirmed)**. How Voice adds it, and how safe the connection is, depends on the firmware you put on it:

| Firmware | Encryption | How Voice adds it |
|---|---|---|
| **M5Stack's prebuilt firmware** (GitHub release `2026.10.0`, file `atom-voices3r-satellite.factory.bin`) | **None** | You tick **Allow without encryption**. |
| **Older Atom EchoS3R prebuilt** (GitHub release `2026.3.0`, file `atom-echos3r-voice-assistant.factory.bin`) | **None** | You tick **Allow without encryption**. |
| **Firmware built from M5Stack's current files** (`main` branch, ESPHome 2026.12 or newer) | **Yes**. Voice gives the speaker its own key. | You press **Yes, add it**. You must add it **within 15 minutes** of plugging it in. |

What is missing today:

- **M5Stack has not yet published a prebuilt file with encryption.** Their current files on GitHub support
  encryption, but no release has been built from them yet (as of 2026-12-18). M5Stack's build system is
  already set up to publish one in a future release, probably named
  `m5stack-atom-voices3r-voice-assistant.factory.bin` **(unconfirmed)**.
- Until then you have two choices:
  1. **Easy:** flash M5Stack's prebuilt file and add it to Voice **without encryption**
     ([section 4A](#4a-easy-way-m5stacks-prebuilt-file-no-encryption)).
  2. **Safer, more work:** build the firmware yourself from M5Stack's current files
     ([section 4B](#4b-safer-way-build-the-encrypted-firmware-yourself)).
- Adding the encrypted build to Voice has **not yet been tested end to end on a real Atom VoiceS3R
  (unconfirmed)**. Voice already supports the same "speaker has encryption on but no key yet" setup used by
  other ESPHome speakers.
- Voice doesn't offer firmware updates for this speaker yet ([section 8](#8-updates)).

---

## 1. What it is

The Atom VoiceS3R is a small M5Stack voice module built around an ESP32-S3 (the AtomS3R controller). It runs
ESPHome firmware that listens for a wake word, sends what you say to Voice, and plays Voice's answer through
its small speaker. It has one button (on GPIO41), a status light, and a USB-C port for power and flashing.

It is small and cheap. It suits a desk, bedroom or small room. For a large or noisy room, a speaker with a
better microphone array, such as a reSpeaker XVF3800 or a Home Assistant Voice PE, will hear you better.

**Name changes.** M5Stack renamed the **Atom EchoS3R** to **Atom VoiceS3R** in October 2026. It is the same
hardware (C126). Older shop pages, videos and firmware may still use the old name.

When it runs, the speaker shows up on your network as **`atom-voices3r-XXXXXX`** (the last six characters
come from its network address), with the friendly name **M5Stack Atom VoiceS3R Voice Assistant**.

## 2. Where to buy

- M5Stack's own shop: <https://shop.m5stack.com/> (search for "Atom VoiceS3R" or the SKU **C126**).
- Electronics resellers that carry M5Stack, such as DigiKey, Mouser or Switch Science.

The price was about **US$14.50** when we last looked **(unconfirmed; not rechecked)**.

Make sure you buy the **Atom VoiceS3R / Atom EchoS3R (C126)**. The original **Atom Echo** (also sold as
"Atom Voice") is a different, older speaker with [its own guide](../atom-echo/README.md).

## 3. What you need

- The Atom VoiceS3R.
- A **USB-C data cable**. Some cheap cables only charge and can't flash. If your computer doesn't notice the
  speaker, try another cable.
- A computer with **Google Chrome or Microsoft Edge** (the web flasher needs Web Serial, which Firefox and
  Safari don't have).
- Your **2.4 GHz Wi-Fi** name and password. The ESP32-S3 can't join 5 GHz-only networks.
- Skypane Voice **1.0 or newer**, running and reachable from your computer.
- Optional, but recommended: a way to give the speaker a **fixed IP address** in your router (a "DHCP
  reservation"). Voice talks to speakers by IP address.
- Only for [section 4B](#4b-safer-way-build-the-encrypted-firmware-yourself): a computer with **Docker** (or
  Python) to run **ESPHome 2026.12 or newer**.

**If the speaker is already in Home Assistant:** remove it there first (see [section 6](#6-reset-and-removing-it-from-home-assistant)).
Don't run the speaker in Home Assistant and Voice at the same time.

---

## 4A. Easy way: M5Stack's prebuilt file (no encryption)

This is the simplest path. The trade-off: the connection between Voice and the speaker is **not encrypted**,
so anything on your network could pretend to be this speaker.

1. Plug the Atom VoiceS3R into your computer with the USB-C cable.
2. Open M5Stack's web flasher for the Atom VoiceS3R Home Assistant satellite:
   <https://burner.m5stack.com/YN4M2Y>
   - We couldn't check which version this link serves. It is probably the same `2026.10.0` build with no
     encryption **(unconfirmed)**.
   - If that link doesn't work, download
     <https://github.com/m5stack/esphome-yaml/releases/download/2026.10.0/atom-voices3r-satellite.factory.bin>
     and flash it with **ESPHome Web** (<https://web.esphome.io/>): **Connect**, pick the speaker's port,
     **Install**, choose the downloaded file.
3. Pick the speaker's serial port when Chrome asks, and start the flash. Wait until it says it is done.
   **What you should see:** the flasher reports success. Don't unplug the speaker during flashing.
4. Continue with [section 5 (Wi-Fi)](#5-connect-it-to-wi-fi).

Don't use the ready-made YAML snippet on M5Stack's documentation page that points at
`examples/voice_assistant/atom-voices3r-satellite.factory.yaml`. That file was renamed on GitHub
(the folder is now `examples/voice-assistant/`, with a dash), so the old link no longer works.

## 4B. Safer way: build the encrypted firmware yourself

M5Stack's current files (on the `main` branch) turn encryption on **without a built-in key**. The first
program that connects gives the speaker its key, and after that only that program can talk to it. Voice does
this for you when you press **Yes, add it**. M5Stack's files are MIT licensed, so you may build them yourself.

You need **ESPHome 2026.12.0 or newer**. Older ESPHome versions will refuse to build it. The firmware also
pulls in an audio component from `github://n-IA-hane/esphome-audio-stack` (MIT licensed) while it builds, so
the build computer needs internet access.

1. Get M5Stack's files:

   ```sh
   git clone https://github.com/m5stack/esphome-yaml.git
   cd esphome-yaml
   ```

2. Build the factory firmware with the ESPHome Docker image (version 2026.12 or newer):

   ```sh
   docker run --rm -v "$PWD":/config ghcr.io/esphome/esphome:2026.12.1 \
     compile examples/voice-assistant/atom-voices3r-satellite.factory.yaml
   ```

   The first build takes a while (it downloads the ESP32 toolchain). Use any `2026.12.x` or newer image tag.

3. Find the finished file. It is named **`firmware.factory.bin`**, inside the build folder ESPHome prints at
   the end (under `.esphome/build/atom-voices3r/...`) **(unconfirmed exact path)**.
4. Plug the speaker into your computer, open **ESPHome Web** (<https://web.esphome.io/>), press **Connect**,
   pick the speaker's port, press **Install**, and choose the `firmware.factory.bin` you just built.
   **What you should see:** ESPHome Web reports the install finished.
5. Continue with [section 5 (Wi-Fi)](#5-connect-it-to-wi-fi). **Watch the clock from here:** see the
   15-minute note below.

### The 15-minute window (encrypted build only)

The encrypted build only accepts its key for **15 minutes after it powers on**. After that it refuses new
connections until you power it off and on again. So:

- Do the Wi-Fi setup and the Voice setup **in one go**, right after plugging the speaker in.
- If you run out of time, **unplug the speaker, wait 5 seconds, plug it back in**, and add it to Voice right
  away. Power-cycling opens a fresh 15-minute window. This only matters until Voice has given it a key.

---

## 5. Connect it to Wi-Fi

The firmware gives you three ways to set up Wi-Fi. Use whichever is easiest. On the encrypted build these all
work only during the first 15 minutes after power-on.

**Option 1: ESPHome Web over USB (what M5Stack recommends)**

1. Keep the speaker plugged into your computer.
2. In **ESPHome Web** (<https://web.esphome.io/>), press **Connect** and pick the speaker's port.
3. Press **Connect to Wi-Fi**, choose your 2.4 GHz network, and type the password.
   **What you should see:** ESPHome Web says the device is connected, and may show its IP address.

**Option 2: Bluetooth (Improv)**

Supported by the encrypted build from M5Stack's current files. Home Assistant's companion app or the Improv
web page (<https://www.improv-wifi.com/>) can find the speaker over Bluetooth and send it your Wi-Fi details.
Bluetooth switches itself off a few seconds after the speaker joins Wi-Fi. Whether the older prebuilt files
offer this too is **(unconfirmed)**.

**Option 3: Its own Wi-Fi hotspot**

If the speaker can't join Wi-Fi, it starts its own Wi-Fi hotspot. Join it from a phone or laptop; a setup page
should open (if not, browse to `http://192.168.4.1`). Pick your network and type the password.

After Wi-Fi is set up, you can move the speaker to where it will live and power it from any USB power supply.
(On the encrypted build, that unplug starts a new 15-minute window, which is fine: add it to Voice right after
it comes back.)

**Find its IP address.** Look in your router's list of connected devices for **`atom-voices3r-XXXXXX`**.
Now is a good time to give it a fixed address in your router. In the rest of this guide it is `<SPEAKER_IP>`.

---

## 6. Reset and removing it from Home Assistant

### If it was in Home Assistant

1. In Home Assistant, go to **Settings → Devices & services → ESPHome**.
2. Open the Atom VoiceS3R entry and **delete** it.
3. If you had installed it from the ESPHome add-on/dashboard, you can leave that config alone or remove it.
   Don't let Home Assistant re-adopt it.

If Home Assistant had already given the speaker an encryption key, Voice can't use it until you either
reflash it (section 4) or factory reset it (below). Voice can't read a key that Home Assistant set.

### Factory reset

- **Hold the button for at least 10 seconds.** This runs the firmware's factory reset: it erases the saved
  Wi-Fi details and any saved encryption key. Afterwards, set up Wi-Fi again (section 5) and add it to Voice
  again (section 7).
- **Encrypted build that was already in Voice:** after a factory reset or a reflash at the same IP address,
  its row on the **Speakers** page shows **different speaker**. Press **Set up again** (on that row, or in the
  **Find new speakers** list) within 15 minutes of the speaker powering on. Voice removes the old entry and
  adds the speaker again with a new key. The name and room stay; its settings and permissions start fresh.
  **Set up again** is only for the encrypted build: with the no-encryption firmware, remove the speaker in
  Voice and add it again.
- A **short press** of the button stops a ringing timer.
- **Unplugging and plugging it back in** does not erase anything. On the encrypted build it reopens the
  15-minute key window (only useful before Voice has given it a key).

If the speaker won't boot properly, reflash it over USB (section 4). That always works as a last resort.

---

## 7. Add it in Skypane Voice

1. Open Skypane Voice and go to the **Speakers** page.
2. Press **Find new speakers**. Voice looks for ESPHome speakers on your network (this can take up to about a
   minute). In the list it shows, press **Add without encryption** for the no-encryption firmware, or **Add**
   for the encrypted build. If it shows an **unplug, replug** note instead, the encrypted build's 15-minute
   window has closed: unplug the speaker, plug it back in, and search again.
   - If it isn't found, type `<SPEAKER_IP>` in the address box instead (the IP address, not a name like
     `atom-voices3r-xxxxxx.local`). Leave the port empty (it uses the normal **6053**).
3. Voice shows **Is this your speaker?** with what the speaker reports about itself. Check that it is your
   Atom VoiceS3R (for example, the name `atom-voices3r-XXXXXX` and the model **M5Stack Atom VoiceS3R**).
   Depending on the firmware, it reports one of these project names:
   - `m5stack.atom-voices3r-voice-assistant` (M5Stack's prebuilt files and the factory build from section 4B)
   - `m5stack.voices3r-satellite` (a config built from M5Stack's base file only)
   - `m5stack.atom-echos3r-voice-assistant` (the older Atom EchoS3R prebuilt)
4. Then:
   - **No-encryption firmware (section 4A):** Voice shows a warning and the **Allow without encryption**
     box. Read the warning, tick the box, then press **Yes, add it**.
   - **Encrypted firmware (section 4B):** Voice says it will give this speaker its own key. Press
     **Yes, add it**. Do this within 15 minutes of the speaker powering on.
5. **What you should see:** the speaker appears in your speaker list. Say the wake word and ask something
   simple. The light should react, and you should hear Voice answer.

Leave the **Encryption key** box under **Advanced** empty. It is only for firmware you built yourself with a
fixed key written into the YAML (`api: encryption: key:`), which this guide doesn't use.

---

## 8. Updates

- **Voice doesn't update this speaker's firmware yet.** M5Stack's firmware has no update feed that Voice can
  use, so Voice would need its own. Until it has one, updates are manual.
- To update by hand, either:
  - reflash over USB as in section 4 (your Wi-Fi details normally survive a reflash of the same firmware;
    if the speaker loses them, redo section 5), or
  - if you build the firmware yourself (section 4B), update it over the network with ESPHome
    (`esphome run ... --device <SPEAKER_IP>`). On the encrypted build, ESPHome then needs the key Voice gave
    the speaker, which Voice doesn't show, so **reflashing over USB is simpler (unconfirmed)**.
- After a reflash with the encrypted build, the speaker may need its key again. If its row shows
  **different speaker**, power-cycle the speaker and press **Set up again** within 15 minutes (see
  [section 6](#factory-reset)). Or remove it from Voice, power-cycle the speaker, and add it again within
  15 minutes.
- When M5Stack publishes a release with an encrypted Atom VoiceS3R file, you can switch from section 4B to
  that file.

---

## 9. Troubleshooting

| Problem | What to try |
|---|---|
| Chrome doesn't list a serial port | Try another USB-C cable (it may be charge-only) or another USB port. Unplug for 5 seconds and try again. |
| ESPHome refuses to build in section 4B | Your ESPHome is too old. Use **2026.12.0 or newer**. |
| The M5Stack docs YAML link gives "not found" | The folder was renamed to `examples/voice-assistant/` (dash). Use section 4B or the prebuilt file instead. |
| Speaker isn't found by **Find new speakers** | Type its IP address instead. Make sure Voice and the speaker are on the same network and that nothing blocks port 6053. |
| Encrypted build: Voice can't connect, or the speaker drops the connection right away | The 15-minute window has probably closed. Unplug the speaker for 5 seconds, plug it back in, and press **Find new speakers** again right away. |
| The speaker's row shows **different speaker** after a reset or reflash (encrypted build) | Unplug it for 5 seconds, plug it back in, and press **Set up again** within 15 minutes. If Voice says the speaker has a key of its own, factory reset it first. |
| Voice says the speaker needs a key | The speaker already has a key from somewhere else (for example Home Assistant). Factory reset it (hold the button 10 seconds) or reflash it, then add it again. |
| Voice asks you to tick **Allow without encryption** but you expected encryption | The speaker is running a prebuilt file without encryption. Flash your own build (section 4B) if you want encryption. |
| It hears you poorly | Move it closer to where you talk, away from fans and TVs. This is a small, single-module speaker. |
| It forgot its Wi-Fi | Redo section 5. If it keeps happening, check that your router's 2.4 GHz band is on. |

---

## 10. Known limits

- **No encrypted prebuilt file from M5Stack yet.** You either build it yourself or use it without encryption.
- **15-minute key window** on the encrypted build. If you miss it, power-cycle the speaker.
- **Not tested end to end on a real Atom VoiceS3R with Voice yet (unconfirmed).**
- **No firmware updates from Voice** yet.
- **We couldn't check which firmware the M5Stack web flasher link serves (unconfirmed).**
- **Single speaker in Voice or Home Assistant, not both.** Pick one.
- 2.4 GHz Wi-Fi only.

---

## Sources

- M5Stack ESPHome configs (MIT): <https://github.com/m5stack/esphome-yaml>
  - Base config: `common/atom-voices3r-satellite-base.yaml`
  - Factory example: `examples/voice-assistant/atom-voices3r-satellite.factory.yaml`
  - Releases: <https://github.com/m5stack/esphome-yaml/releases>
- M5Stack docs page: <https://docs.m5stack.com/en/homeassistant/applications/voice_assistant/atom_voices3r>
- ESPHome Web: <https://web.esphome.io/>

---

[Back to the Guides index](../README.md)
