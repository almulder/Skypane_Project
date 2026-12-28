# M5Stack Voice Pyramid + AtomS3R with Skypane Voice

This guide walks you through setting up the M5Stack **Voice Pyramid** speaker base (formerly **Echo
Pyramid**, product code **A167**) with an **AtomS3R** controller on top, and adding it to Skypane Voice.
Skypane Voice is a self-hosted voice assistant that runs in one Docker container. You don't need Home
Assistant.

[Back to the Guides index](../README.md)

You need **Skypane Voice 1.0 or newer**. On the **Speakers** page, the **Guide ↗** link next to this
speaker's tile opens this guide.

> **Status: in Voice's model list, but not yet tested on a real device.** Voice knows this model and can
> add it, but nobody has tried it with Voice end to end yet. Anything we haven't checked is marked
> **(unconfirmed)**. If you try it, please open an issue with what worked and what didn't.

Take it one step at a time. Each step says what you should see before you move on.

---

## 1. What it is

- The **Voice Pyramid** is a small speaker base with a real speaker, a light ring and touch sliders.
- The **AtomS3R** is a tiny controller with a small screen that clips on top. It runs the firmware, listens
  for the wake word on the device itself, and talks to Voice over Wi-Fi.
- It's a one-microphone desk or small-room speaker. It cancels its own echo in software, not with a
  dedicated audio chip like the reSpeaker XVF3800 has. For a large or noisy room, a reSpeaker XVF3800 or a
  Home Assistant Voice PE will hear you better.
- The firmware is M5Stack's own ESPHome configuration (MIT license):
  <https://github.com/m5stack/esphome-yaml>

### Two things that matter before you start

**1. Your AtomS3R's screen type.** AtomS3R boards ship with one of two screen chips, **ST7735** or
**GC9107**. Both use the same firmware otherwise, but you must install the version that matches your
screen. M5Stack's product page says it changed the screen chip from GC9107 to ST7735 on 2026-05-14, so an
older AtomS3R probably has **GC9107** and a newer one **ST7735**. If you aren't sure, try **ST7735** first
(it's the default in M5Stack's configuration). If the screen stays blank or shows garbage after the install,
install the **GC9107** version instead. The rest still works either way **(unconfirmed)**.

**2. Which firmware you install decides whether it has encryption.**

| Firmware | Where it comes from | Encryption | How Voice adds it |
|---|---|---|---|
| **M5Stack's current ready-made firmware** (GitHub release 2026.12.1) | A file you download and install in the browser | **Keyless**: it waits for a key | Voice gives it its own private key when you add it |
| **M5Stack's earlier ready-made firmware** (GitHub release 2026.10.0) | A file you download and install in the browser | **Most likely none** **(unconfirmed)** | You tick **Allow without encryption** |
| **Built from M5Stack's current configuration** (2026-12-09 or later) | You build it with ESPHome 2026.12.0 or newer | **Keyless**: it waits for a key | Voice gives it its own private key when you add it |

Use the 2026.12.1 file ([section 5A](#5a-m5stacks-2026121-file-easiest)). It is made from M5Stack's
configuration with encryption, so you don't need to build anything. We haven't tried it on a real speaker yet
**(unconfirmed)**. Voice checks which kind your speaker has when you add it, so you don't have to tell it.

In the rest of this guide, "ready-made firmware (no encryption)" means the earlier 2026.10.0 files. The
2026.12.1 files behave like "your own keyless build".

### What "no encryption" means

Voice normally gives each speaker its own private key, so that only Voice can talk to it. With the
earlier ready-made firmware (no encryption):

- Anything on your home network could listen to it, or pretend to be it.
- Voice can do for it whatever you allow on the **Safety** and **Devices** pages, unlocking and disarming
  included. Think about what you allow from this speaker.
- Voice asks you first. Only the Voice owner account, signed in on the Voice page, can add it. Voice checks its MAC
  address (the speaker's hardware address) and refuses one that doesn't report a real one.
- Voice can't update its firmware. You install new firmware by USB yourself ([section 8](#8-updates)).

If that isn't acceptable on your network, install the 2026.12.1 file
([section 5A](#5a-m5stacks-2026121-file-easiest)), or use another speaker with
encryption ([reSpeaker XVF3800](../respeaker-xvf3800/README.md), reSpeaker Lite or
[Home Assistant Voice PE](../voice-pe/README.md)). The XVF3800 and Voice PE have their own guides.

---

## 2. Where to buy

You need **two** parts:

- The **Voice Pyramid** base (A167).
- An **AtomS3R** controller to put on top.

Both are sold by M5Stack: <https://shop.m5stack.com/> (search for "Voice Pyramid" and "AtomS3R"). Product
page: <https://docs.m5stack.com/en/atom/Voice_Pyramid>. Resellers that carry M5Stack (such as DigiKey,
Mouser or Switch Science) may also have them. Check that the product code matches M5Stack's shop.

> **Warning: don't put an Atom Voice (the original Atom Echo) on the Voice Pyramid.** M5Stack says not to
> use the two together. The Pyramid is made for the **AtomS3R**.

---

## 3. What you need

- The Voice Pyramid with the AtomS3R fitted on top.
- A **USB-C cable that carries data**. Many cheap cables only charge. If no port shows up later, try
  another cable.
- A **computer with Chrome or Edge** for the firmware install. A phone, an iPad, or Safari won't work for
  this step.
- Your **2.4 GHz Wi-Fi** name and password. ESP32 speakers can't join a 5 GHz-only network.
- Skypane Voice 1.0 or newer, running and reachable from your network, with its **Voice URL** set
  (`SKYPANE_VOICE_URL`). The speaker fetches its replies from that address. Voice tells you if it's
  missing.
- Optional but recommended: a **fixed address** (a DHCP reservation) for the speaker in your router, so it
  keeps the same IP address.
- A 5 V USB power supply for where the speaker will live.
- Only for building it yourself: **ESPHome 2026.12.0 or newer** (the ESPHome Device Builder, or the
  `esphome` command line). The Device Builder also runs on its own in Docker, without Home Assistant.

---

## 4. If it was in Home Assistant before: remove it there first

Skip this if the speaker is new.

A speaker can only work with one voice system at a time. If Home Assistant still has it, the two will
fight over it.

1. In Home Assistant, open **Settings → Devices & services → ESPHome**.
2. Click the speaker (its name starts with `atoms3r-voice-pyramid-`), open its **⋮** menu, and choose
   **Delete**.
3. If you also use the ESPHome dashboard (Device Builder) and don't need it there any more, delete it there
   too.

Then factory reset it (below) or reinstall the firmware ([section 5](#5-install-the-firmware)). A
reinstall is the surest way to clean it.

### Factory reset

- Press and hold the **AtomS3R's button** (the screen side of the Atom is the button) for **at least 10
  seconds**, then let go. The speaker forgets its Wi-Fi and settings and restarts.
- A **short** press does something else: it stops a ringing timer. Don't confuse the two.
- A firmware reinstall by USB ([section 5](#5-install-the-firmware)) also gives you a clean speaker.

If the speaker is already added in Voice with **your own keyless build**, a reset or reinstall wipes the key
Voice gave it. Its row on the **Speakers** page then shows **different speaker**. Put it back on Wi-Fi, and
within 15 minutes of it starting, press **Set up again** (on its row on the Speakers page, or in the **Find new speakers** list). Voice removes
the old entry and adds the speaker again with a new key. Its name and room stay; its settings and
permissions start fresh. With the **ready-made firmware** (no encryption), there's no Set up again: remove
it on the Speakers page and add it again.

---

## 5. Install the firmware

Use **5A**. Pick **5B** only if you want to change something in the firmware.

### 5A. M5Stack's 2026.12.1 file (easiest)

1. Download the file that matches your screen, or use a copy you saved:
   - **ST7735:** <https://github.com/m5stack/esphome-yaml/releases/download/2026.12.1/m5stack-atoms3r-voice-pyramid-voice-assistant-st7735.factory.bin>
   - **GC9107:** <https://github.com/m5stack/esphome-yaml/releases/download/2026.12.1/m5stack-atoms3r-voice-pyramid-voice-assistant-gc9107.factory.bin>
2. Plug the AtomS3R into the computer with the data cable.
3. In Chrome or Edge, open **ESPHome Web** (<https://web.esphome.io/>). Press **Connect**, pick the USB serial
   port that appears, press **Install**, and choose the file. Don't unplug it until the page says it's done.
   - **No port, or it can't connect?** Try another cable or USB port. Then put the AtomS3R in download mode:
     keep it plugged in, hold its **reset button** until the green light inside comes on, then let go. The
     green light goes off. Try again.
4. Unplug the speaker, wait 5 seconds, and plug it back in. This starts the new firmware and gives you a fresh
   15 minutes to set up Wi-Fi and add it to Voice.
5. Go to [section 6](#6-put-it-on-wi-fi).

**Without ESPHome Web:** use Espressif's `esptool` (version 5, from
<https://github.com/espressif/esptool/releases>). Unzip it, put the firmware file in the same folder as
`esptool`, open a terminal in that folder, and run this with your own port in place of `COM4` and the file for
your screen **(unconfirmed on a real device)**:

```sh
esptool --port COM4 write-flash 0x0 m5stack-atoms3r-voice-pyramid-voice-assistant-st7735.factory.bin
```

On Linux and Mac, and in Windows PowerShell, type `./esptool` instead of `esptool`. Then do steps 4 and 5.

**M5Stack's WebBurner** also has firmware for this speaker: <https://burner.m5stack.com/W68PDQ> (ST7735) and
<https://burner.m5stack.com/7NH39D> (GC9107). Its pages don't show us which version they install. If you use
one, disconnect the port on that page and restart the speaker when it's done, then set up Wi-Fi
([section 6](#6-put-it-on-wi-fi)). Voice tells you whether it has encryption when you add it.

### 5B. Build it yourself (keyless encryption)

Do this only if you want to change something in the firmware. It takes longer the first time, because ESPHome
downloads its build tools.

1. Get M5Stack's configuration from the main branch. Either:
   - **Clone the repository** (`git clone https://github.com/m5stack/esphome-yaml`) and build
     `examples/voice-assistant/atoms3r-voice-pyramid-satellite.factory.yaml`. Note the folder is
     `voice-assistant` with a **hyphen** on the main branch (older releases used `voice_assistant` with an
     underscore). The file includes `../../common/atoms3r-voice-pyramid-satellite.yaml` from the same
     clone, so build it from inside the cloned folder, not as a copied single file.
   - Or, in the ESPHome Device Builder, use M5Stack's dashboard import source
     `github://m5stack/esphome-yaml/common/atoms3r-voice-pyramid-satellite.yaml@main` as a package in a
     small configuration of your own **(unconfirmed: we haven't tried this route)**.
2. Set the screen type: the substitution `lcd_variant` is `st7735` by default. If your
   AtomS3R has the GC9107 screen, put `-s lcd_variant gc9107` right after `esphome` in the command in step 4,
   for example `esphome -s lcd_variant gc9107 run atoms3r-voice-pyramid-satellite.factory.yaml`
   **(unconfirmed: we haven't tried this)**.
3. **Don't add your own `key:`** under `api: encryption:`. Leave it keyless. Voice gives the speaker its key
   when you add it. (If you do set your own key, type that key in Voice under **Advanced: a port, or a key
   for firmware I built → Encryption key** when you add it.)
4. Build and install with **ESPHome 2026.12.0 or newer**, over USB the first time (for example
   `esphome run atoms3r-voice-pyramid-satellite.factory.yaml` from the folder, and pick the USB port).
5. Keep your copy of the configuration. You'll need it for updates.

Notes:

- The configuration pulls in extra parts from GitHub (M5Stack's own ESPHome branches and an audio
  component). Those are pinned to branches, so a build that works today may break later **(unconfirmed)**.
  If a build fails, try again with the newest ESPHome, or check M5Stack's repository for changes.
- The configuration also stops Wi-Fi setup by Bluetooth and hotspot 15 minutes after start. If you miss it,
  restart the speaker. Wi-Fi setup over USB keeps working.

---

## 6. Put it on Wi-Fi

Use whichever is easiest. All of them work with both firmware choices.

- **By USB:** close any other installer page, open **ESPHome Web** (<https://web.esphome.io/>) in Chrome or
  Edge, press **Connect**, pick the port, then press **Configure Wi-Fi** (M5Stack's page calls it **Connect to
  Wi-Fi**). Pick your 2.4 GHz network and type the password. This keeps working after the 15 minutes; Bluetooth
  and the hotspot stop until you restart the speaker.
- **By Bluetooth:** on a computer or Android phone with Chrome, open <https://www.improv-wifi.com/>, press
  **Connect**, and pick the speaker. No button press is needed. (Not on iPhone.) Bluetooth turns itself off
  once the speaker is on Wi-Fi, and comes back if it loses Wi-Fi.
- **By its own Wi-Fi hotspot:** if it can't join a network, the speaker opens its own hotspot. Join it from
  a phone, and a setup page opens (or browse to `http://192.168.4.1`) where you pick your network
  **(unconfirmed: the hotspot name and address)**.

In Voice, the **Speakers** page also has short steps for this: under **Set up a new speaker**, pick **M5Stack
Voice Pyramid** (under **Ready-made speakers**). It shows the steps and the buttons **Open M5's Voice Pyramid
page ↗**, **Open ESPHome Web ↗**, **Full guide ↗** and **Find new speakers**.

When it's on Wi-Fi, your router's device list shows it as `atoms3r-voice-pyramid-xxxxxx` (the last six
characters are from its MAC address).

---

## 7. Add it in Voice

1. On the **Speakers** page, press **Find new speakers**. Voice searches your network. This can take up to
   about a minute. You can only search again after a short wait.
2. The speaker shows in the list as `atoms3r-voice-pyramid-xxxxxx` (or **AtomS3R Voice Pyramid Voice
   Assistant**):
   - With the **ready-made firmware** (no encryption), it shows a warning and an **Add without encryption**
     button. Press it.
   - With the **2026.12.1 file** or **your own keyless build**, it shows an **Add** button. Press it.
   - Not in the list? Type its IP address as **Speaker's address** in the form (for example
     `<SPEAKER_IP>`, the IP address, not a name like `speaker.local`), then press **Test (optional)**.
3. Voice fills in the form and opens **Is this your speaker?**. Check what it shows:
   - **Model:** M5Stack Voice Pyramid
   - **Name:** `atoms3r-voice-pyramid-xxxxxx`
   - **Address**, **MAC** and **Firmware**

   If it's not your speaker, press **No, that's not it**.
4. Check the **Name** (for example `Office`) and the **Room**.
5. Only for the ready-made firmware (no encryption): read the yellow warning. **Allow without encryption for
   this speaker** must be ticked. It's already ticked when you came from the list. If you typed the address,
   tick it yourself. **Yes, add it** stays greyed out until it's ticked.
6. Press **Yes, add it** (or **Add speaker**).
   - With the keyless build, Voice now gives the speaker its own private key. Add it right after setting it
     up: until it has its key, any device on your network could pretend to be it.
   - It accepts a key from Voice only for **15 minutes** after it starts. If it's been longer, unplug it, plug
     it back in, and add it right away.

You need to be signed in on the Voice page with the Voice owner account to add a speaker without encryption.

Voice won't add it if:
- it doesn't report its real MAC address (no-encryption firmware only),
- another speaker without encryption with the same MAC is already added, or
- a different device answers at that address than the one you confirmed. Search again and confirm the new
  one.

Now say the wake word. It's **"Okay Nabu"** unless you changed it **(unconfirmed for this firmware's
default)**. Voice's replies play through the Pyramid's speaker **(unconfirmed: not tested with Voice
yet)**.

---

## 8. Updates

Voice has no update feed for this speaker, so it won't offer firmware updates for it.

- **Ready-made firmware (no encryption):** Voice can't update it. Move to the 2026.12.1 file instead (below).
- **The 2026.12.1 file:** when M5Stack publishes a newer one, install it by USB
  ([section 5A](#5a-m5stacks-2026121-file-easiest)). If the speaker loses its key, press **Set up
  again** within 15 minutes of it starting ([Factory reset](#factory-reset)), or remove it in Voice and add it
  again.
- **Your own build:** pull the newest M5Stack configuration (`git pull` in your clone), check the ESPHome
  version it needs, and build and install again. A USB install is the safe route. An over-the-air update
  from the ESPHome Device Builder needs the speaker's key, which Voice holds, so it may not work
  **(unconfirmed)**. If you reinstall over USB and it loses its key, press **Set up again** within 15 minutes
  of it starting ([Factory reset](#factory-reset)), or remove it in Voice and add it again.
- **Moving from the 2026.10.0 file to the 2026.12.1 file:** remove the speaker on the Speakers page, install
  the 2026.12.1 file by USB ([section 5A](#5a-m5stacks-2026121-file-easiest)), then add it again
  within 15 minutes of plugging it in. Voice gives it a key this time.

Newer files appear at <https://github.com/m5stack/esphome-yaml/releases>.

Update only when something isn't working or a new release fixes something you need.

---

## 9. Troubleshooting

**No USB port shows up in the installer.**
Use a data cable, try another USB port, and close any other program that might be using the port (like
another browser tab with an installer or a serial monitor). Use Chrome or Edge on a computer.

**The screen is blank or garbled after installing.**
You probably picked the wrong screen type. Install the other version (ST7735 or GC9107).

**It doesn't show up in Find new speakers.**
- Check it's on your 2.4 GHz Wi-Fi: look in your router's device list for `atoms3r-voice-pyramid-`.
- Voice and the speaker must be on the same network, or Voice must be able to reach it. Type its IP
  address in the form instead.
- If it was in Home Assistant, remove it there first ([section 4](#4-if-it-was-in-home-assistant-before-remove-it-there-first)).

**Yes, add it stays greyed out.**
Your firmware has no encryption. Tick **Allow without encryption for this speaker**. If you don't want
that, install the 2026.12.1 file ([section 5A](#5a-m5stacks-2026121-file-easiest)).

**Voice says it doesn't report a real MAC address.**
Reinstall the firmware by USB and try again. Voice won't add a speaker without encryption unless it can
check its hardware address.

**I built my own firmware and Voice can't connect.**
If you set your own `key:`, type it under **Advanced: a port, or a key for firmware I built → Encryption
key**. If you left it keyless and it was already given a key by something else (for example Home
Assistant), factory reset it (hold the button 10 seconds) and add it again. It accepts a key from Voice only
for 15 minutes after it starts: if it's been longer, unplug it, plug it back in, and add it right away.

**Its row says "different speaker".**
A different or reset speaker answers at its address (for example after a factory reset or a USB reinstall of
your keyless build). Press **Set up again** (on its row on the Speakers page, or in the **Find new speakers** list) within 15 minutes of the
speaker starting, or remove it and add it again ([Factory reset](#factory-reset)). If Voice says the speaker
has a key of its own, reset it, wait until it's back on Wi-Fi, then press Set up again. With the ready-made
firmware (no encryption), remove it and add it again.

**It hears me poorly, or hears itself.**
It's a one-microphone speaker. Move it closer, away from walls and noisy things, and turn its volume down
a little.

**The ESPHome build fails.**
Use ESPHome 2026.12.0 or newer. Build from inside your clone of the repository, so the `../../common/...`
include is found. The external parts are pinned to branches and may have changed; check M5Stack's
repository for updates.

**It stopped answering after a Wi-Fi change.**
Hold the button 10 seconds to reset it, then set up Wi-Fi again ([section 6](#6-put-it-on-wi-fi)). If its
IP address changed, remove it in Voice and add it again.

---

## 10. Known limits

- **Not tested with Voice on a real device yet.** Wake word, replies, timers and announcements are all
  **(unconfirmed)** without Home Assistant.
- **The 2026.10.0 files most likely have no encryption** **(unconfirmed)**. Use the 2026.12.1 files, which
  wait for a key from Voice.
- **No update feed:** Voice never updates this speaker's firmware for you.
- **One microphone** with software echo cancelling: fine for a desk or small room, not for a large or
  noisy one.
- **Timers:** the firmware has a ringing-timer feature (a short button press stops it). Whether Voice
  timers use it is **(unconfirmed)**.
- **Music player:** the firmware includes a Sendspin music player. Voice doesn't use it for music; only
  voice replies and announcements matter here **(unconfirmed how it behaves alongside Voice)**.
- **Two screen versions** share one firmware name. Voice can't tell which screen you have; you pick it
  when installing.
- Don't use an **Atom Voice** (original Atom Echo) on the Pyramid.

---

## Credits

- Firmware and configuration: M5Stack, <https://github.com/m5stack/esphome-yaml> (MIT license).
- M5Stack's own guide:
  <https://docs.m5stack.com/en/homeassistant/applications/voice_assistant/atoms3r_voice_pyramid>
- Wake word and voice features: ESPHome, <https://esphome.io/>.

---

[Back to the Guides index](../README.md)
