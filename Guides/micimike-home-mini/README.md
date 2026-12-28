# MiciMike Home Mini Drop-In PCB (MM-HM1) with Skypane Voice

This guide covers the MiciMike Home Mini Drop-In PCB (model MM-HM1, by MiciMike ReV Devices), a replacement board for a 1st-generation Google Home Mini. It explains how to install the maker's firmware, put the speaker on Wi-Fi with Improv, and add it to Skypane Voice, a self-hosted voice assistant that runs in one Docker container. Home Assistant is not needed.

[Back to the Guides index](../README.md)

> **You need Skypane Voice 1.0 or newer.** Voice lists this board as **MiciMike Home Mini board** under **Boards you build into a speaker**, with a **Guide ↗** link back to this page.
>
> **The 15-minute rule.** The board's factory firmware accepts Wi-Fi setup over Bluetooth and an encryption key only during the **first 15 minutes after it is powered on**. Wi-Fi setup over USB should keep working after that (unconfirmed on this board). This is an EN 18031 security requirement, so it is not a Voice limit. If you take longer, unplug the speaker, plug it back in, and finish within 15 minutes. After Voice has given the speaker its key, the timer no longer matters, until you factory reset it.

---

## 1. What it is

- A replacement circuit board for a **1st-generation Google Home Mini** (the model with the **Micro-USB** power port). You open your own Home Mini and swap the board.
- It has an **ESP32-S3** (16 MB flash) and an **XMOS XU316** audio chip that cleans up the microphone sound.
- It runs **ESPHome** firmware from the maker: <https://github.com/iMike78/home-mini-v1-drop-in-pcb> (the firmware is in the `esphome` folder).
- It has its own wake word on the speaker (micro wake word) and works as an ESPHome voice assistant, so it talks to Voice directly. Home Assistant is not needed.
- On your network it shows up as `micimike-XXXXXX`, where XXXXXX is the end of its MAC address. Its friendly name is "MiciMike voice assistant". Over Bluetooth it shows up as `micimike`.
- It reports the ESPHome project `imike78.MiciMike` (factory firmware) or `imike78.micimike`. Voice knows both.

Hardware license: CERN-OHL-S-2.0. No separate license is stated for the firmware files.

## 2. Where to buy

- **Pre-order only, on Crowd Supply:** <https://www.crowdsupply.com/micimike-rev-devices/micimike-home-mini-drop-in-pcb>
- The maker's page (<https://micimike.com/v2/home-mini-gen1.html>) points to Crowd Supply. Its own checkout is "coming soon".
- Price and ship date: (unconfirmed).
- Whether boards from Crowd Supply arrive with the firmware already installed: (unconfirmed). Plan to flash it yourself (section 4).
- **You supply your own gen-1 Google Home Mini.** The board does not include one.

## 3. What you need

- The MM-HM1 board and a **new FPC cable** (the flat ribbon cable between the board and the USB board). The maker's
  build guide says the cable is bought separately, so check that your order includes one.
- A **gen-1 Google Home Mini** (Micro-USB model), a plastic opening tool and a screwdriver. The steps are in
  [Fit the board](#fit-the-board) below.
- A **Micro-USB data cable** (not a charge-only cable) and a computer, to flash the firmware.
- A **2.4 GHz Wi-Fi** network.
- A way to set Wi-Fi with **Improv**:
  - **Improv over Bluetooth (BLE):** a phone or computer with Bluetooth and a browser that supports Web Bluetooth (for example Chrome), using <https://www.improv-wifi.com/>, or the Home Assistant Companion app. Voice itself has no Bluetooth.
  - or **Improv Serial** over the Micro-USB cable, also from <https://www.improv-wifi.com/>.
- **Skypane Voice 1.0 or newer**, on the same network as the speaker.

**Microphones and the mute pad.** The board has a hardware mute pad/switch. The maker's README says the pad must be pulled to GND to power the microphones; otherwise the board stays muted. If the speaker never hears you, check this first.

### Fit the board

These steps follow the maker's build guide, which has photos: <https://github.com/iMike78/home-mini-v1-drop-in-pcb/wiki>. We have not tried them
ourselves.

1. Unplug the Home Mini. Pry off the rubber foot on the bottom with the plastic tool.
2. Remove the four screws. Open the case slowly: a flat FPC cable joins the two halves.
3. Lift the black locking flap on the FPC connector and slide the cable out.
4. Remove the four screws that hold the speaker housing.
5. Unplug the speaker cable, then remove the next four screws. They seem to hold the metal cooling block (unconfirmed).
   Lift the block off and keep it for step 9.
6. Lift out the old board with the plastic tool. **Keep the sticky rings around the microphones.** You need them again in step 8.
7. Push the new FPC cable into the new board, **copper side facing down**, and close the black flap.
8. Stick the saved rings around the microphones on the new board, in the same places as on the old one. This is our
   reading: the maker's guide says to save the rings but not when to put them back. Then put the new board in. It fits
   only one way round.
9. Put the metal cooling block back and refit its screws.
10. Plug the speaker cable back in, then refit the speaker housing and its screws.
11. Push the other end of the FPC cable into the USB board, **copper side facing down**, and close the flap.
12. Close the case and refit the four screws.
13. Put the foot back on, lined up so the board's reset button sits at its marked position.

## 4. Install the firmware (USB)

There is **no web installer page** for this board. Flash it over USB with one of these options.

In Voice, **Speakers > Add a speaker > MiciMike Home Mini board** shows the same short steps, with **Open MiciMike's releases page ↗**, **Open ESPHome Web ↗** and **Full guide ↗** buttons.

### Option A: the ready-made file (easiest)

1. Download **`micimike-factory.bin`** from the latest release on the maker's GitHub:
   <https://github.com/iMike78/home-mini-v1-drop-in-pcb/releases/latest/download/micimike-factory.bin>
   (At the time of writing the latest release is v0.9.8.4, from 2026-12-10.)
2. Connect the board to your computer with the Micro-USB cable.
3. Flash the file at offset `0x0` with any ESP32 flashing tool, for example:
   - <https://web.esphome.io/> (Chrome or Edge): Connect, pick the serial port, then **Install** and choose `micimike-factory.bin`.
   - or `esptool`, which needs no web page. Install it with `pip install esptool` (needs Python), or download the
     ready-made Windows, Mac or Linux package from <https://github.com/espressif/esptool/releases> and unzip it.
     With the package, put `micimike-factory.bin` in the same folder as `esptool`. Open a terminal in the folder that
     holds `micimike-factory.bin` and run:
     ```
     esptool --chip esp32s3 --port <SERIAL_PORT> write-flash 0x0 micimike-factory.bin
     ```
     With the package on Linux and Mac, and in Windows PowerShell, type `./esptool` instead of `esptool`.
     (`<SERIAL_PORT>` looks like `COM8` on Windows. esptool older than version 5 uses `esptool.py` and `write_flash`
     instead.)
4. Unplug and plug the speaker back in when it finishes. **The 15-minute window starts now.**

> Do **not** use the release's `manifest.json` with an ESP Web Tools installer. It points at `micimike-voice.bin`, which is an update image, not a full USB image, so the board may not boot if you flash it at offset 0. Use `micimike-factory.bin`.

### Option B: build it yourself

1. Install **ESPHome 2026.11.1 or newer** (the firmware requires at least 2026.11.1).
2. Clone the repo, then run:
   ```
   esphome run esphome/micimike-factory.yml --device <SERIAL_PORT>
   ```
   (`micimike-factory.yml` includes `micimike-voice.yml`.)
3. **Do not add an encryption key** to the YAML. The firmware is meant to stay key-less so Voice can give it a key. Its `api:` block has `encryption:` with no key on purpose.

### Why the factory firmware matters

The factory firmware has the 15-minute setup window and a network-update lock. Both are part of the maker's EN 18031 compliance. Keep the factory firmware. Removing the window with a custom build is possible but **not recommended**.

## 5. Put it on Wi-Fi

The board has **no fallback hotspot, no captive portal and no web page**. Wi-Fi can be set only with Improv.

- **Over Bluetooth:** only **within 15 minutes of power-on**.
- **Over USB:** this should keep working after the 15 minutes (unconfirmed on this board).

Either way, Voice can give the speaker its key only within 15 minutes of power-on. If more time has passed, unplug the
speaker and plug it back in.

### Over Bluetooth

1. Plug the speaker in (or unplug it and plug it back in to restart the 15 minutes).
2. Open <https://www.improv-wifi.com/> in Chrome on a device with Bluetooth, or use the Home Assistant Companion app, and connect to the device named `micimike`.
3. When asked to authorize, **touch the center button** on top of the speaker.
4. Pick your 2.4 GHz network and type its password.
5. About 5 seconds after Wi-Fi connects, the speaker turns Bluetooth off. It turns it back on if Wi-Fi drops.

### Over USB (Improv Serial)

1. Keep the speaker connected by Micro-USB. If more than 15 minutes have passed, unplug it and plug it back in, so there
   is time for Voice to give it its key.
2. Open <https://www.improv-wifi.com/> (or <https://web.esphome.io/>), connect to the serial port, and enter your Wi-Fi details.

### If the Improv website is gone

The setup page is two small open-source packages, so you can run it from your own computer. It needs Python, and Chrome
or Edge. This local copy is put together from the packages' own instructions and we have not tried it with this board.

1. Make a new folder with two folders in it, `ble` and `serial`.
2. Download [`ble-sdk-2.0.0.tgz`](https://registry.npmjs.org/@improv-wifi/ble-sdk/-/ble-sdk-2.0.0.tgz) and
   [`serial-sdk-3.1.1.tgz`](https://registry.npmjs.org/@improv-wifi/serial-sdk/-/serial-sdk-3.1.1.tgz)
   into the new folder. (They are the npm packages `@improv-wifi/ble-sdk` and `@improv-wifi/serial-sdk`.)
3. Open a terminal in the new folder and unpack each file into its own folder:
   ```
   tar -xf ble-sdk-2.0.0.tgz -C ble
   tar -xf serial-sdk-3.1.1.tgz -C serial
   ```
4. In the new folder, save this as `index.html`:
   ```html
   <script type="module" src="ble/package/dist/web/launch-button.js"></script>
   <script type="module" src="serial/package/dist/web/serial-launch-button.js"></script>
   <p>Bluetooth: <improv-wifi-launch-button></improv-wifi-launch-button></p>
   <p>USB: <improv-wifi-serial-launch-button></improv-wifi-serial-launch-button></p>
   ```
5. In that folder run `python -m http.server 8000`.
6. On the same computer open `http://localhost:8000` in Chrome or Edge. Use the word `localhost`, not the computer's
   address, or the browser blocks Bluetooth and USB.
7. Power-cycle the speaker if more than 15 minutes have passed. Then use the Bluetooth or USB button and follow the same
   steps as above.

### Once it is on Wi-Fi

Go straight to section 7. **The same 15-minute timer also covers the key Voice gives it.**

## 6. Reset it (and remove it from Home Assistant first)

**If the speaker was in Home Assistant before:** in Home Assistant, open **Settings > Devices & services > ESPHome**, and **delete** the MiciMike device. If you skip this, Home Assistant keeps trying to connect with the old key, and the speaker can belong to only one system at a time.

**Factory reset:**

1. Touch and **hold the center button**.
2. At about **10 seconds** the LEDs and a sound warn "Factory Reset Coming Up". Keep holding.
3. At **22 seconds or more** a confirm sound plays and the LEDs turn **red**.
4. **Let go.** The speaker resets.

A factory reset **clears the encryption key** (and Wi-Fi). On the next boot the network-update lock is back on and the **15-minute window is open again**. Set up Wi-Fi again (section 5), then give it a key from Voice again, within 15 minutes of power-on:

- **If it is back at the same address:** on the **Speakers** page its row shows **different speaker**. Press **Set up again** (on its row, or beside it in **Find new speakers**). Voice deletes the old key, gives the speaker a new one, and keeps its name and room. Its settings and permissions start fresh.
- **Or:** press **Remove** on its row and add it again (section 7).

## 7. Add it to Skypane Voice

**Start within 15 minutes of plugging the speaker in.** If you are not sure how long it has been, unplug it, plug it back in, wait for it to join Wi-Fi, then start.

1. Open Voice and go to the **Speakers** page.
2. Press **Find new speakers**. The speaker shows up as `micimike-XXXXXX`. Press **Add** beside it.
   - If it does not show up, type `<SPEAKER_IP>` in **Speaker's address**. The port is the usual ESPHome port, `6053`, so you do not need to change it.
     Leave **Encryption key** (under **Advanced: a port, or a key for firmware I built**) **empty** (Voice gives the speaker its own key), check the **Name** and **Room**, and press **Add speaker**.
3. Voice fills in the name and room and asks **"Is this your speaker?"**, with the model, name, address, MAC and firmware. Check them, and check the MAC against the sticker or your router.
4. Press **Yes, add it**. Giving the speaker its key can take up to 15 seconds.
5. Say the wake word. What it hears shows in the speaker list.

You should **not** see the **Allow without encryption** box for this speaker. This firmware accepts a key, so Voice always encrypts it. If that box appears, something else is answering at that address; see Troubleshooting.

After the key is saved:

- The speaker counts as set up. The 15-minute timer no longer applies, so it can be restarted any time.
- **Network updates are unlocked.** Until a key is set, the firmware locks network updates with a random password; once a key exists it unlocks them.
- Only Voice, which holds the key, can talk to the speaker.

## 8. Updates

- The firmware updates itself from the maker's GitHub releases with its built-in update entity:
  `https://github.com/iMike78/home-mini-v1-drop-in-pcb/releases/latest/download/manifest.json`
- A hidden **Beta firmware** switch changes this to `manifest-beta.json`. Leave it off unless you want test builds.
- These updates install `micimike-factory.ota.bin`, so updated speakers **keep** the 15-minute window and the update lock.
- **If the speaker has v0.9.8.3 or older, its own update check fails and it cannot update itself.** Flash v0.9.8.4 or
  newer once over USB (section 4). After that, updates work.
- Network updates from Voice or the ESPHome dashboard work only **after Voice has given the speaker its key**.
- If an update ever fails, you can always reflash `micimike-factory.bin` over USB (section 4), then set up Wi-Fi and add it again.

## 9. Troubleshooting

| What you see | What to do |
|---|---|
| Voice says "This speaker only accepts a new key for 15 minutes after it starts", or **Find new speakers** lists it with an **unplug, replug** tag ("setup window closed") | The 15-minute window has closed. **Unplug the speaker, plug it back in**, wait for Wi-Fi, and add it again within 15 minutes. The speaker never restarts itself while it is not set up, so waiting does not help. |
| The Improv page connects but Wi-Fi setup fails or is refused | Over Bluetooth, the likely cause is the same: more than 15 minutes since power-on. Power-cycle and try again quickly, or use USB (section 5). For Bluetooth, remember to **touch the center button** to authorize. |
| No `micimike` device in the Bluetooth list | Bluetooth is off while the speaker is on Wi-Fi. Factory reset it (section 6), or use Improv Serial over USB. |
| Not found by **Find new speakers** | Make sure Voice and the speaker are on the same network (mDNS does not cross VLANs). Type `<SPEAKER_IP>` by hand. Check that it joined 2.4 GHz Wi-Fi. |
| Voice says it already has a key, or the key does not work | It still has a key from Home Assistant or an older Voice setup. Delete it from Home Assistant (section 6), then factory reset it. If you know the old key, you can type it in the key field instead. |
| The speaker was added before, came back after a reset, and its row shows **different speaker** | A factory reset erased its key. Within 15 minutes of power-on, press **Set up again** (section 6), or remove the old entry on the **Speakers** page and add it again. If Set up again says the speaker turned Voice away, the window has closed: unplug it, plug it back in, and press it again. |
| **Allow without encryption** shows up | This board should always take a key. Check that the address is really the MiciMike (MAC, name `micimike-XXXXXX`). Do not tick the box for this speaker. |
| The wake word never triggers and the mic level stays flat | Check the **mute pad/switch**: it must be pulled to GND to power the microphones. |
| Network update from ESPHome fails with a password error | The update lock is still on because no key is set. Add it to Voice first, or update over USB. |
| Flashing worked but the speaker does not boot | You may have flashed `micimike-voice.bin` or used the web manifest. Reflash **`micimike-factory.bin`** at offset `0x0`. |

## 10. Known limits

- **Pre-order only.** Price, ship date and whether units arrive pre-flashed are (unconfirmed).
- **You need your own gen-1 Google Home Mini** (Micro-USB). Later Google models do not fit.
- **15-minute setup window** after every power-on until a key is set. This is by design (EN 18031). Voice cannot extend it.
- **Wi-Fi only through Improv** (Bluetooth or USB). There is no hotspot or web page, and Voice cannot set Wi-Fi for you because it has no Bluetooth.
- **No web installer.** Flash `micimike-factory.bin` over USB.
- **Not yet tested on real hardware with Voice.** The steps follow the firmware source and how Voice handles other key-less ESPHome speakers. The full flow (connect, then give the key, then reconnect) is expected to work but is (unconfirmed) on this board.
- The board has two microphones, and the firmware uses two processed microphone channels.
- A factory reset erases the key, so the speaker must be added to Voice again.

## Sources

- Firmware: <https://github.com/iMike78/home-mini-v1-drop-in-pcb/tree/main/esphome> (`micimike-factory.yml`, `micimike-voice.yml`, `readme.md`)
- Releases: <https://github.com/iMike78/home-mini-v1-drop-in-pcb/releases>
- Maker README: <https://github.com/iMike78/home-mini-v1-drop-in-pcb/blob/main/README.md>
- Maker wiki, with the step-by-step build guide: <https://github.com/iMike78/home-mini-v1-drop-in-pcb/wiki>
- esptool: <https://github.com/espressif/esptool>
- Improv web packages: <https://github.com/improv-wifi/sdk-ble-js> and <https://github.com/improv-wifi/sdk-serial-js>
- ESPHome provisioning window: <https://github.com/esphome/esphome/tree/dev/esphome/components/provisioning>
- Crowd Supply: <https://www.crowdsupply.com/micimike-rev-devices/micimike-home-mini-drop-in-pcb>

---

[Back to the Guides index](../README.md)
