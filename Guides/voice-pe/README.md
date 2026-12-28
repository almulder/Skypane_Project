# Home Assistant Voice Preview Edition with Skypane Voice

This guide sets up a **Home Assistant Voice Preview Edition** ("Voice PE") as a speaker for **Skypane Voice**, the
self-hosted voice assistant that runs in one Docker container. **You do not need Home Assistant.** The Voice PE
keeps its normal (stock) firmware: Skypane Voice talks to it directly and gives it its own private encryption key.

> **Tested:** we run a Voice PE with Skypane Voice at home, on its stock firmware, and it works great.

[Back to the Guides index](../README.md)

> **Version needed:** Skypane Voice **1.0 or newer**. On older versions the "Set up a new speaker" guide,
> the "Is this your speaker?" check, the **Set up again** button and some of the other buttons named below are
> missing.

Placeholders used in this guide:

| Placeholder | Meaning |
| --- | --- |
| `<VOICE_URL>` | The address of your Skypane Voice web page, for example `http://<SERVER_IP>:8770` |
| `<SERVER_IP>` | The LAN address of the computer or server that runs the Voice container |
| `<SPEAKER_IP>` | The LAN address your router gave the Voice PE |

---

## 1. What it is and where to buy it

The Voice PE is a small, finished voice speaker made by Nabu Casa for the Open Home Foundation (the people behind
Home Assistant and ESPHome). It has:

- 2 microphones with an XMOS sound chip that removes echo and background noise, so it can hear the wake word while
  it is playing sound
- a small built-in speaker and a **3.5 mm jack** for a better external speaker
- a turning **dial** (volume) with an **LED ring**, a **center button** (the top of the dial), and a **mute switch**
  on the side
- a **USB-C** port for power (and for installing firmware)
- an ESP32-S3 chip with **2.4 GHz Wi-Fi only**

Its firmware is open source (ESPHome License: GPLv3 for the C++/runtime code, MIT for the rest):
<https://github.com/esphome/home-assistant-voice-pe>.

**Where to buy:** the official page <https://www.home-assistant.io/voice-pe/> lists the shops that sell it in
your country. Buy from one of those, so you get a genuine unit.

**Good to know before you buy:** it hears well in a normal room. It has 2 microphones (the [reSpeaker XVF3800](../respeaker-xvf3800/README.md) has
4). Its built-in speaker is fine for spoken replies; for
music, plug a speaker into the 3.5 mm jack.

---

## 2. What you need

- The **Voice PE** and its USB-C power. Any good USB-C phone charger works; use a cable that is not damaged.
- **Skypane Voice 1.0 or newer**, running, and its web page open (`<VOICE_URL>`), signed in.
- Your **2.4 GHz Wi-Fi** name and password. (5 GHz-only networks will not work. Most home routers offer both on one
  name; that is fine.)
- To put it on Wi-Fi, **one** of these:
  - a computer or **Android** phone with **Bluetooth** and **Chrome** (or Edge), or
  - a computer with Chrome or Edge and a **USB-C cable that carries data** (some cheap cables only charge).
- **iPhone and iPad can't do the Wi-Fi step.** Their browsers can't use Bluetooth or USB from a web page. Borrow a
  computer or an Android phone for that one step.
- **Only if it was used with Home Assistant before:** access to that Home Assistant, to delete the device there
  first (section 4).

You do **not** need ESPHome Builder, Home Assistant, a Nabu Casa account, or to install any firmware on a new unit:
the stock firmware already works with Skypane Voice.

---

## 3. Which situation are you in?

| Your Voice PE is... | Do this |
| --- | --- |
| **New, straight out of the box** | Section 6 (Wi-Fi), then section 7 (add it in Voice) |
| **Used with Home Assistant before** | Section 4 (remove it from Home Assistant), section 5 (factory reset), section 6, section 7 |
| **Acting broken, or you want a clean start** | Section 5 (reset or reinstall), section 6, section 7 |
| **Already on your Wi-Fi, never added to anything** | Section 7 |

Why the reset matters: when Home Assistant (or anything else) adds a Voice PE, it gives the speaker its own
encryption key. The speaker then only talks to whoever has that key. Skypane Voice can only give a key to a speaker
that **does not have one yet**. A factory reset clears the old key (and the saved Wi-Fi), so Voice can give it a
new one.

---

## 4. If it was in Home Assistant: remove it there first

Skip this if the speaker was never in Home Assistant.

Do this **before** the reset, or Home Assistant may keep trying to connect to it.

1. Open Home Assistant and go to **Settings → Devices & services**.
2. Open the **ESPHome** integration and find the Voice PE (often named "Home Assistant Voice" plus a short code).
3. Open its **⋮** (three dots) menu and choose **Delete**. Confirm.
4. If you no longer use Home Assistant at all, you can also just turn that Home Assistant off.

Also check that no other system (another Home Assistant, ESPHome Builder dashboard, or a test install) still has this
speaker added. Only one system should own it.

> Deleting it in Home Assistant does **not** remove the key from the speaker. You still need the factory reset in
> section 5.

---

## 5. Factory reset (or a clean reinstall)

Pick **A** (simplest) or **B** (if A doesn't work or the speaker is acting broken).

### A. Reset with the center button

The center button is the top of the dial (press down on the middle).

1. Keep the speaker plugged in and switched on. Wait until it has finished starting up.
2. **Press and hold the center button.**
3. After about **10 seconds** the LED ring starts a "reset coming" animation and the speaker plays a sound. **Keep
   holding.** (If you let go now, the reset is cancelled.)
4. At about **22 seconds** the ring turns **solid red** and it plays a second sound. **Now let go.**
5. The speaker resets and restarts. This removes its saved Wi-Fi and its encryption key (and its light settings).

The timings above come from the Voice PE's open-source firmware. The exact look of the animation may differ by
firmware version. If it is unclear whether it worked, keep holding until the ring is solid red, then let go.

After the reset it is not on Wi-Fi any more. The ring twinkles warm white (waiting for Wi-Fi setup over Bluetooth)
or twinkles red (not connected). That is expected: go to section 6.

**Already added in Skypane Voice?** A reset (or a reinstall, B below) also clears the key Voice gave it, so Voice
can't talk to it any more. Put it back on Wi-Fi (section 6). If it comes back at the same address, its row on the
Speakers page shows **different speaker**, and **Find new speakers** lists it as "different or reset". Press
**Set up again** (on its row or in that list) and confirm: Voice removes the old entry and adds the speaker again
with a new key. Its name and room stay; its settings and permissions start fresh. Or remove it on the Speakers page
and add it again (section 7).

### B. Reinstall the firmware by USB

This writes a fresh copy of the official firmware. It also wipes the old key and Wi-Fi.

1. On a **computer** (not a phone or tablet), open **Chrome** or **Edge**. (Safari and Firefox can't do this.)
2. Go to the official installer:
   <https://toolbox.openhomefoundation.org/home-assistant-voice-preview-edition/install>
   (it may send you on to Nabu Casa's firmware page, `firmware.nabucasa.com`; that is the same official installer).
   In Skypane Voice the same link is on **Speakers → Set up a new speaker → Home Assistant Voice PE**.
3. Plug the Voice PE into the computer with a **USB-C cable that carries data**.
4. Press **Connect**. Your browser shows a list of ports: pick the one that appeared when you plugged in the
   speaker, then **Connect** in that list, then **Install**.
   - **No port in the list?** Try another USB-C cable (many only charge), then another USB port.
   - **Still no port, or the install won't start?** Put the speaker in install mode by hand: unplug it, hold the
     **center button** down, plug the USB cable into the computer while still holding, wait about 3 seconds, then let
     go. The ring may stay dark; that is normal. Press **Connect** again. When the install is done, unplug the speaker
     and plug it back in. We worked this out from the firmware source and the chip maker's docs, and have not
     tried it on a real Voice PE **(unconfirmed)**.
5. Install the **latest stable** version (not a beta). Keep the page open and the speaker plugged in until it says
   it is done (about a minute). It restarts by itself.
6. If it asks for Wi-Fi, pick your 2.4 GHz network and type its password. Then you can skip section 6.
7. The installer page talks about adding the device to Home Assistant. **Ignore that.** You add it to Skypane Voice
   instead (section 7).

#### If the official installer page is gone: install from a saved file

We have not tried these steps on a real Voice PE **(unconfirmed)**. They come from the ESPHome and esptool docs.

You need the file `home-assistant-voice-esp32s3.factory.bin` (from the
[firmware's GitHub releases](https://github.com/esphome/home-assistant-voice-pe/releases), or your own saved copy).
Don't use the `.ota.bin` file here: that one is only for updates. Don't use the files with `8mb` in the name: they are
a separate build for boards with 8 MB of storage, and the normal installer doesn't use them.

**In the browser:**

1. In Chrome or Edge on a computer, open <https://web.esphome.io>.
2. Plug in the Voice PE with a data USB-C cable, press **Connect** and pick its port.
3. Press **Install**, choose the saved `.factory.bin` file and start the install. Keep the speaker plugged in until it
   is done. Then go to section 6.
4. If Voice later says the speaker still has a key from before, do the reset in A above.

**Without any website (Windows):**

1. Download `esptool` for Windows (a zip file) from <https://github.com/espressif/esptool/releases>, or use your saved
   copy. Unzip it and put the `.factory.bin` file in the same folder as `esptool.exe`.
2. Plug in the Voice PE. Open **Device Manager → Ports (COM & LPT)** and note its COM number.
3. Open a Command Prompt in that folder and run this, with your own COM number in place of `COM4`:

   ```
   esptool.exe --chip esp32s3 --port COM4 write-flash --erase-all 0x0 home-assistant-voice-esp32s3.factory.bin
   ```

4. `--erase-all` clears everything first, including the old key and Wi-Fi. When it finishes, unplug the speaker, plug
   it back in, and go to section 6.

---

## 6. Put it on your Wi-Fi

A new or reset Voice PE waits to be told your Wi-Fi. It uses **Improv Wi-Fi**, an open standard, over Bluetooth or
USB. Skypane Voice can't do this step inside its own page (browsers only allow Bluetooth and USB on secure `https`
pages, and Voice runs on plain `http` at home), so a separate official page does it in a new tab.

Skypane Voice shows these same steps on **Speakers → Set up a new speaker → Home Assistant Voice PE → Has the
firmware but isn't on Wi-Fi**.

### Option 1: Bluetooth (from a computer or an Android phone)

1. Put the phone or computer near the speaker. Turn its Bluetooth on.
2. In **Chrome** (or Edge), open <https://www.improv-wifi.com/>.
3. Press **Connect**. A list of nearby Bluetooth devices appears: pick the Voice PE (it shows as
   "ha-voice-pe"), then **Pair** / **Connect**.
4. If it asks you to confirm on the device, **press the speaker's center button** once.
5. Choose your **2.4 GHz** Wi-Fi network, type the password, and press **Save** / **Connect**.
6. Wait until it says it is connected. The speaker restarts its connection; the ring changes from the "no
   connection" pattern.

### Option 2: USB (from a computer)

1. Plug the speaker into the computer with a **data** USB-C cable.
2. In Chrome or Edge, open the official installer (section 5B, step 2) or <https://web.esphome.io>.
3. Press **Connect** and pick the speaker's port.
4. Choose the Wi-Fi option (on ESPHome Web: **⋮ → Configure Wi-Fi**). **Do not** reinstall unless you want to.
5. Choose your **2.4 GHz** network and type the password.
6. Unplug it from the computer and plug it into its normal power where it will live.

### Give it a fixed address (recommended)

In your router's settings, reserve the speaker's current address (`<SPEAKER_IP>`) so it never changes ("DHCP
reservation" or "static lease"). Skypane Voice finds the speaker by address, and also checks its MAC address, so a
fixed address avoids "offline" surprises later.

---

## 7. Add it in Skypane Voice

Do this **soon after** the Wi-Fi step. Until the speaker has its key, any device on your network could pretend to be
it, so the sooner Voice gives it a key, the better.

### Find it

1. Open `<VOICE_URL>` and go to **Speakers**.
2. Under **Add a speaker**, press **Find new speakers**. The search can take up to about a minute.
3. It appears under **Seen on your network** with its model and address. Press **Add** next to it.
   - Not in the list? Use the typed-address path below.

### Name, room and "Is this your speaker?"

**From the search (you pressed Add):** Voice fills in the address, **Name** and **Room** for you and opens the box
**Is this your speaker?** right away.

- Check the filled-in **Name** (for example change it to "Kitchen") and **Room**. If the name matches a room in
  your house, Voice picks that room for you.

**Typed address (it wasn't in the list):**

- Type its address (`<SPEAKER_IP>`, from your router's list of devices) in **Speaker's address**. Use the number,
  not a name like `something.local`. You don't need to open **Advanced**; the port is 6053 by default.
- Type a **Name** (for example "Kitchen") and pick a **Room**. If the name matches a room in your house, Voice
  picks it for you.
- Press **Add speaker** (or **Test (optional)** first). Voice looks at the speaker and opens the box
  **Is this your speaker?**

**Either way, the box shows:**

- **Model:** Home Assistant Voice PE
- **Name:** the speaker's own name
- **Address:** `<SPEAKER_IP>`
- **MAC:** the speaker's hardware address
- **Firmware:** its version and ESPHome version

It says: "Voice will give this speaker its own key. After that, only Voice can talk to it."

4. Check that it is really your speaker (for example, the MAC matches the one in your router's device list for the
   address you expected). Then press **Yes, add it**. If something looks wrong, press **No, that's not it**.
5. Voice gives the speaker its key. This can take up to 15 seconds. You see **Added ...**.

**No "Allow without encryption" step.** That checkbox is only for speakers whose firmware has no encryption at all
(for example the [M5Stack Atom Echo](../atom-echo/README.md)). The Voice PE's firmware supports encryption, so Voice always keys it. If you ever
see that checkbox for a Voice PE, stop and check that you have the right device.

### Try it

6. Say the wake word to it and ask something. What it heard shows up in the list at the top of the Speakers page,
   and on the **Log** page.

---

## 8. Settings worth knowing

Open **Speakers**, then the speaker's **Settings** button. The panel shows the speaker's own settings, grouped. The
exact list comes from the speaker's firmware, so names can differ slightly by version.

- **Wake word** group: which wake word it listens for.
- **Conversation** group: whether it keeps listening for a follow-up after it answers.
- **Settings** group:
  - **Wake word sensitivity**: more sensitive hears you from further away, but may wake up by mistake.
  - **Mute**: stops it listening, even for the wake word. The **hardware mute switch** on the side does the same
    and overrides the software setting; when muted, red lights show next to the microphones.
  - **Chime when it hears the wake word** (the firmware's "Wake sound").
  - **LED ring**: turn the idle light on or off. Hold the center button while turning the dial to change the ring's
    color.
  - **Beta firmware** (if shown): leave this **off**. On, the speaker follows test versions.
  - **Restart**.
- **Speaker volume**: or just turn the dial. Touching the dial shows the volume on the ring.
- **Advanced (for tinkerers)** and **Diagnostics**: leave these alone unless you are troubleshooting.

The speaker's **center button** also works without Voice's page: one press starts listening (like saying the wake
word), and stops a ringing timer or alarm, or a reply that is playing.

**What the LED ring means** (from the official firmware):

| Ring | Meaning |
| --- | --- |
| Off | Idle (unless you turned the ring on) |
| Slow clockwise spin | Heard the wake word, waiting for you to talk |
| Fast clockwise spin | Listening |
| Two opposite LEDs fading in and out | Thinking |
| Fast counter-clockwise spin | Replying |
| Warm white twinkle | Waiting for Wi-Fi setup (Bluetooth) |
| Red twinkle | No Wi-Fi, or not connected to its voice system yet |
| Fast red pulse | Error |
| Red LEDs by the microphones | Muted |

The firmware calls its voice system "Home Assistant"; with Skypane Voice the same lights mean "connected to Voice".

---

## 9. Firmware updates

The Voice PE updates itself from its maker's official update server (`firmware.esphome.io`), stable versions only
unless you turn on Beta. **Voice never downloads or installs firmware itself, and never updates on its own.**

1. **Speakers → the speaker's Settings → Firmware**.
2. Press **Check for updates**. Voice asks the speaker, and shows "up to date" or "The speaker reports a newer
   version: ...". **What's new** and **Release notes** show the maker's notes.
3. Press **Install update**, then **Install now** in the box that asks. Or **Not now**.
4. Keep it plugged in. It takes about 2 to 5 minutes, then it restarts by itself. It won't hear you until it's back.
   You can leave the page.
5. It keeps its key and Wi-Fi after an update. Nothing to redo in Voice.

---

## 10. Troubleshooting

**Find new speakers lists it under "1 more belongs to another system".**
Open that line to see the message. It still has a key from before. Delete it in Home Assistant (section 4),
factory reset it (section 5), put it on Wi-Fi (section 6) and search again.

**Add speaker says "This speaker still has a key from before".**
Same cause and fix as above.

**Add speaker says "The speaker turned Voice away. ... its setup window may have closed".**
Unplug it for a few seconds, plug it back in, and add it within a few minutes. If that doesn't help, reinstall the
newest firmware by USB (section 5B).

**Find new speakers says to set `SKYPANE_VOICE_URL` first.**
The Voice container needs to know its own LAN address to know which network to search. Set the container's
`SKYPANE_VOICE_URL` variable to `http://<SERVER_IP>:8770` (your Voice address), restart the container, and search
again. Or skip searching and type `<SPEAKER_IP>` in **Speaker's address**.

**It doesn't show up when searching.**
- Is it on Wi-Fi? Check your router's device list. A red twinkle on the ring means it isn't connected.
- Is it on the same network (same subnet) as the Voice server? Guest Wi-Fi or a separate IoT network may block it.
- Type its address in **Speaker's address** instead.

**The Bluetooth Wi-Fi setup can't find the speaker.**
- It must be **not** on Wi-Fi yet (new, or reset). The Bluetooth setup is only on while it has no Wi-Fi.
- Use Chrome or Edge on a computer or Android phone (not an iPhone or iPad).
- Move closer, or use the USB option instead.

**No port shows up in the USB installer.**
Try another USB-C cable (many only charge), another USB port, and Chrome or Edge on a computer. Still no port, or the
install won't start? Put the speaker in install mode by hand: unplug it, hold the **center button** down, plug the USB
cable into the computer while still holding, wait about 3 seconds, then let go. The ring may stay dark; that is
normal. Press **Connect** again. When the install is done, unplug the speaker and plug it back in. We have not tried
this on a real Voice PE **(unconfirmed)**.

**It joined Wi-Fi but keeps dropping.**
Make sure it joined a 2.4 GHz network with a good signal. Some "smart" or mesh routers steer devices badly; a
separate 2.4 GHz network name can help. Reserve its address in the router.

**The speaker shows "different speaker" in Voice.**
A different or reset speaker answers at its address (for example after a factory reset or a USB reinstall). If it
is your Voice PE, press **Set up again** and confirm: Voice gives it a new key and keeps its name and room. If Voice
says "The speaker at this address has a key of its own", it still has a key from somewhere else: reset it
(section 5), wait until it's back on Wi-Fi, then press **Set up again**. Or remove it and add it again (section 7).

**The speaker shows "offline" in Voice.**
Check it has power and Wi-Fi. If its address changed, reserve the address in your router; Voice checks the MAC, so
a different device at the old address is never trusted.

**It hears the wake word poorly.**
Raise **Wake word sensitivity**, move it away from walls and the TV, and check the mute switch is off.

**The reset doesn't seem to start.**
Make sure you hold the **center** button (the middle of the dial), not turn the dial, and keep holding until the ring
is solid red (about 22 seconds). If it still won't reset, reinstall by USB (section 5B).

**I want to move it back to Home Assistant.**
Remove it from Skypane Voice on the Speakers page, factory reset it (section 5), and add it in Home Assistant as a
new device.

---

## Credits

Home Assistant Voice Preview Edition is a product of Nabu Casa / the Open Home Foundation. Its firmware is
[home-assistant-voice-pe](https://github.com/esphome/home-assistant-voice-pe) (ESPHome License: GPLv3 for the
C++/runtime code, MIT for the rest) by the Open Home Foundation / ESPHome. Skypane Voice is a separate project and
is not made or endorsed by them. Home Assistant is a trademark of its owners.

---

[Back to the Guides index](../README.md)
