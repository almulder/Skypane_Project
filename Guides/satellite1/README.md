# FutureProofHomes Satellite1 with Skypane Voice

This guide covers the **FutureProofHomes Satellite1.1 Smart Speaker** and the **Satellite1 Dev Kit**. It explains how to install the firmware, connect the speaker to Wi-Fi, reset it, and add it to Skypane Voice. Skypane Voice is a self-hosted voice assistant that runs in one Docker container; you don't need Home Assistant.

[Back to the Guides index](../README.md)

**Status:** Supported in **Skypane Voice 1.0 or newer** (the Satellite1 is on the Speakers page list). You use the maker's official firmware, and you don't need a special Skypane build. Nobody has tested it with Voice on a real speaker yet, so see [Known limits](#known-limits).

---

## What it is

The Satellite1 is an open-source ESPHome voice speaker made by FutureProofHomes.

- **Two forms, one firmware.** The Dev Kit is a Core board plus a HAT board. The Smart Speaker is that same Dev Kit inside an enclosure. Both run the same firmware.
- **Sound chip.** An XMOS XU316 audio chip handles the microphones, including echo cancellation (AEC), so it can hear you while it plays sound. The XMOS has its own firmware. The ESP32 firmware carries the XMOS firmware and keeps it updated, so you never flash the XMOS separately (see [Updates](#updates)).
- **Wake word on the speaker.** The speaker listens for the wake word itself (microWakeWord), like the Home Assistant Voice PE. Voice does not have to stream audio all the time to find the wake word.
- **Encryption.** The official firmware asks for an encryption key and comes without one. Voice gives the speaker its own private key when you add it, so you do **not** need to tick "Allow without encryption."
- **Name on your network:** `satellite1-XXXXXX`, where the last six characters come from its MAC address. Its friendly name is "Satellite1."
- **Reported model:** `FutureProofHomes.Satellite1`. This is how Voice recognizes it.

## Where to buy

From the maker, at [futureproofhomes.net](https://futureproofhomes.net):

| Version | Price (when this was written) |
|---|---|
| Satellite1.1 Smart Speaker (assembled) | $149.99 |
| Satellite1 Dev Kit (Core + HAT, no enclosure) | $89.99 |

The Satellite1.1 was backordered and sold out in mid-December 2026. Check the store for current stock. Speakers ship with the firmware already installed.

## What you need

- Skypane Voice **1.0 or newer**.
- A **30 W USB-C PD power supply**. Plug it into the HAT's **CORE/ESP** USB-C port. The **XMOS/SNDCARD** port does not power the amplifier, so the speaker will be quiet or silent if you power it from that port.
- A **2.4 GHz** Wi-Fi network. The speaker can't use 5 GHz. Ethernet is optional and needs firmware **v0.3.0 or newer**: add the PoE/W5500 module and the speaker finds it on its own. The v0.3.0 release notes call this module upcoming, so check the store.
- To install or reinstall firmware: a computer with **Chrome or Edge** (not a phone, Safari or Firefox) and a USB-C cable that **carries data**.
- To set up Wi-Fi over Bluetooth instead: a phone or computer with Bluetooth and Chrome (not an iPhone).

## Step 1: If it was in Home Assistant, remove it there first

A speaker that Home Assistant already set up has Home Assistant's key in it. Voice can't take it over until that key is gone.

1. In Home Assistant, go to **Settings → Devices & services → ESPHome**.
2. Find the Satellite1, open its menu (three dots), and choose **Delete**.
3. Reset the speaker ([Step 3](#step-3-reset-to-factory-if-needed)) or reinstall its firmware with **Erase** ticked ([Step 2](#step-2-install-the-firmware-only-if-needed)). Either one clears the old key.

Don't run the speaker in Home Assistant's ESPHome integration and in Voice at the same time.

## Step 2: Install the firmware (only if needed)

New speakers already have the firmware, so you can skip this step. Use it if the speaker was flashed with something else, or if a reset didn't fix it.

1. On the computer, open the maker's web installer in Chrome or Edge: **[FutureProofHomes docs: Flash via USB-C](https://docs.futureproofhomes.net/satellite1-flash-via-usb-c/)**.
2. Connect a data USB-C cable to the **CORE/ESP32** port.
3. The page asks which firmware to flash. Choose **Stable** (not Beta) and click **Next**, then **Install**. (The maker's written steps call this last button **Connect**.)
4. Your browser shows a list of ports. Pick the speaker's port (it shows up as a USB JTAG device) and click **Connect**. In the window that opens, click **Install**. It asks whether to erase the device. Tick **Erase** if the speaker was used with Home Assistant or anything else: that removes the old Wi-Fi settings and any old key. Then click **Next** and **Install**.
5. When the installer asks, set up Wi-Fi in the same window. Pick your 2.4 GHz network and type its password.
6. **Leave it plugged in for a few minutes.** On the first start after a flash, the speaker checks its XMOS sound chip. If the chip has a different version, the speaker re-flashes it. A blue LED ring shows the progress. Don't unplug it or restart it during this.

**Port doesn't show up?** Try a different cable, because many USB-C cables only carry power. If it still doesn't appear:
1. Separate the Core board from the HAT.
2. Hold the **BOOT** button on the Core while you plug in the USB-C cable.
3. Release BOOT after about 3 seconds.
4. Run the web installer again. When it is done, unplug the cable and put the HAT back on the Core board.

**Don't want to take it apart?** Unplug the speaker. Hold the **right (Action) button** on the HAT while you plug the USB-C cable into the HAT's **CORE/ESP32** port. Let go after about 3 seconds, then run the web installer again.

**Other options:**
- **Install from a saved file (if the maker's page is gone).** Every [GitHub release](https://github.com/FutureProofHomes/Satellite1-ESPHome/releases) includes `satellite1.factory.bin` (full install) and `satellite1.ota.bin` (updates only). Use the **factory** file here. We have not tried these steps on a real Satellite1 **(unconfirmed)**; they come from the ESPHome and esptool docs.
  - **In the browser:** in Chrome or Edge on a computer, open <https://web.esphome.io>. Plug a data USB-C cable into the **CORE/ESP32** port, click **Connect**, pick the speaker's port, click **Install** and choose the saved `satellite1.factory.bin`. When it is done, leave the speaker plugged in for a few minutes while it checks its XMOS chip (item 6 above). Then go to [Step 4](#step-4-put-it-on-wi-fi). If Voice later says the speaker still has a key, do [Step 3](#step-3-reset-to-factory-if-needed).
  - **Without any website (Windows):**
    1. Download `esptool` for Windows (a zip file) from <https://github.com/espressif/esptool/releases>, or use your saved copy. Unzip it and put `satellite1.factory.bin` in the same folder as `esptool.exe`.
    2. Plug in the speaker. Open **Device Manager → Ports (COM & LPT)** and note its COM number.
    3. Open a Command Prompt in that folder and run this, with your own COM number in place of `COM4`:

       ```
       esptool.exe --chip esp32s3 --port COM4 write-flash --erase-all 0x0 satellite1.factory.bin
       ```

    4. `--erase-all` also clears the old Wi-Fi and key. When it finishes, unplug the speaker, plug it back in, and leave it alone for a few minutes while it updates its XMOS chip (item 6 above). Then go to [Step 4](#step-4-put-it-on-wi-fi).
- Tinkerers can adopt the speaker in their own ESPHome dashboard with `config/satellite1.dashboard.yaml`. That build has **no** update entity, **no** update feed and **no** "Beta firmware" switch, so updates through Voice won't work with it. Most people should use the web installer.

## Step 3: Reset to factory (if needed)

Reset the speaker if it was in Home Assistant, if you need to clear its Wi-Fi, or if it isn't behaving.

1. Hold the **right (Action) button** for about **22 seconds**. A red LED ring circles clockwise.
2. Release the button when the LEDs turn **blue**.
3. Wait. The speaker erases its XMOS chip, which can take a few minutes, and restarts with the factory firmware. Then blue LEDs circle again while the XMOS is re-flashed. **Don't unplug it** until the lights settle.

After the reset the speaker has no Wi-Fi, and Bluetooth Wi-Fi setup is turned on again.

**Already added in Voice?** A reset (or a reinstall with **Erase**) also clears the key Voice gave it. Once the speaker is back on Wi-Fi at the same address, its row on the **Speakers** page shows **different speaker**. Press **Set up again** there (on the speaker's row, or in the **Find new speakers** list). Voice removes the old entry and adds the speaker again with a new key. Its name and room stay; its settings and permissions start fresh. You can also remove it and add it again ([Step 5](#step-5-add-it-in-skypane-voice)).

## Step 4: Put it on Wi-Fi

Choose one:

- **During the USB install (Step 2).** The installer asks for Wi-Fi at the end.
- **Over Bluetooth.** On a phone or computer with Bluetooth, open [Improv Wi-Fi](https://www.improv-wifi.com/) in Chrome and click **Connect**. If it asks, press the speaker's **right (Action) button** to allow it. Then pick your 2.4 GHz network. This doesn't work on an iPhone.
- **Over USB later.** Open the web installer and follow [Step 2](#step-2-install-the-firmware-only-if-needed), items 1 to 3. When your browser shows the list of ports, pick the speaker's port and click **Connect**. In the window that opens, choose the Wi-Fi option, not **Install** **(unconfirmed)**. You don't need to reinstall.
- **Ethernet (firmware v0.3.0 or newer).** If you added the PoE/W5500 module, plug in the cable. The speaker finds the module on its own.

Give the speaker a fixed IP address (a DHCP reservation) in your router so Voice can always reach it.

## Step 5: Add it in Skypane Voice

1. In Voice, open the **Speakers** page.
2. Under **Set up a new speaker**, pick **FutureProofHomes Satellite1** where it asks **Which speaker is it?** A **Guide ↗** link next to it opens this guide.
3. Under **Where is your speaker now?**, choose **Already on my Wi-Fi**. (Choose **New, wiped, or set up with something else** to get the installer link from [Step 2](#step-2-install-the-firmware-only-if-needed), or **Has the firmware but isn't on Wi-Fi** for [Step 4](#step-4-put-it-on-wi-fi).)
4. Click **Find new speakers**. The speaker shows up as `satellite1-XXXXXX`. Click **Add** next to it. If it isn't listed, type its IP address in the form instead (`<SPEAKER_IP>`, port 6053). Your router can show you the address.
5. Voice connects and asks **"Is this your speaker?"** It shows the model (Satellite1), the name, the address, the MAC and the firmware version. Check that the MAC matches your speaker.
6. Click **Yes, add it**. Voice gives the speaker its own private key. After that, only Voice can talk to it.

**The first connection can be slow.** After a flash or a reset, the speaker holds back audio until its XMOS check finishes. If it has to re-flash the XMOS, that takes minutes. It also waits for its network and a short delay before it accepts a voice connection. If the add seems to hang, wait until the LED ring settles and try again. Don't unplug or restart the speaker while the blue ring is moving.

You will **not** see the "Allow without encryption" box for this speaker. If you do see it, the speaker isn't running the official firmware (see [Troubleshooting](#troubleshooting)).

## Updates

- **Where updates come from.** The official firmware checks FutureProofHomes' update feed (stable: `manifest.json`; beta: `manifest-beta.json`, both in the FutureProofHomes/Documentation repo). Voice doesn't download or carry any firmware. When an update is available and you click **Install** on the speaker's update control in Voice, the speaker downloads the update itself from FutureProofHomes.
- **Beta firmware.** The speaker has a **Beta firmware** switch. Turning it on makes the speaker use the beta feed. Leave it off unless you want to test pre-releases.
- **XMOS updates come with it.** Each ESP32 firmware release contains a matching XMOS image. On the first start after an update, the speaker re-flashes the XMOS if its version differs. You never update the XMOS separately. (Manual "XMOS Flash" and "XMOS Full Erase and Reinstall" buttons exist only in the optional debug build.)
- **Versions when this was written.** The stable release is v0.3.0 (December 22, 2026). It was built with ESPHome 2026.10.2 and includes XMOS v1.2.0. The stable release before it was v0.2.2 (December 15, 2026), with XMOS v1.1.0. The beta feed still offers v0.3.0-beta.1 (December 18, 2026), which is older than the stable release. The firmware needs at least ESPHome 2026.10.2.
- **After an update,** leave the speaker powered for a few minutes, just as after a first install.

## Troubleshooting

| Problem | What to try |
|---|---|
| No sound, or very quiet | Power it from the HAT's **CORE/ESP** port with a 30 W USB-C PD supply, not from the XMOS/SNDCARD port. |
| Voice can't find it | Make sure it's on 2.4 GHz Wi-Fi (or Ethernet) on the same network as Voice. Type `<SPEAKER_IP>` by hand. Check that nothing blocks port 6053. |
| Add hangs or times out right after a flash or reset | The XMOS check or re-flash is still running. Wait until the LED ring stops, then try again. |
| Voice says the speaker still has a key from before | It still has Home Assistant's key or another key. Remove it from Home Assistant ([Step 1](#step-1-if-it-was-in-home-assistant-remove-it-there-first)), then reset it ([Step 3](#step-3-reset-to-factory-if-needed)) or reinstall with **Erase**. |
| Speakers page shows **different speaker** after a reset or reinstall | The speaker no longer has Voice's key. Press **Set up again** on its row (or in **Find new speakers**) to give it a new key. If Voice says it has a key of its own, reset it, wait until it's back on Wi-Fi, then press **Set up again**. See [Step 3](#step-3-reset-to-factory-if-needed). |
| Voice shows "Allow without encryption" | It's running a custom build with no key settings. Reinstall the official firmware with the web installer. |
| Voice doesn't recognize the model | Make sure you're on Voice 1.0 or newer and that the speaker runs FutureProofHomes firmware. The speaker must report `FutureProofHomes.Satellite1`. |
| No update offered in Voice | Dashboard (adopted) builds have no update feed. Reinstall from the web installer to get updates. |
| Web installer finds no port | Use a data cable on the CORE/ESP32 port, or use the BOOT-button or Action-button method in [Step 2](#step-2-install-the-firmware-only-if-needed). |
| Reset or install fails partway | Separate the Core from the HAT, hold BOOT while plugging in, release after 3 seconds, and re-flash. Then put the HAT back on. To do it without taking the speaker apart, use the Action-button method in [Step 2](#step-2-install-the-firmware-only-if-needed). |

## Known limits

- **Not yet tested on a real Satellite1 with Voice.** The firmware is set up like the Voice PE, which works with Voice. That is, it waits for a key and has none built in. So Voice is expected to set its key and keep it after a restart **(unconfirmed)**.
- **How long the XMOS auto-flash takes**, and whether Voice reconnecting during it causes trouble, has not been measured **(unconfirmed)**. To be safe, wait for the lights to settle.
- **Music Assistant / Sendspin features** are built into the firmware for Home Assistant setups. Whether they cause errors or just go unused without Home Assistant is **(unconfirmed)**. Voice's speaking, listening, timers and wake word don't depend on them.
- **Hardware revisions.** The maker ships one firmware for the Dev Kit and the Smart Speaker. Whether every board revision behaves the same is **(unconfirmed)**.
- **Reset timing and power notes** (22-second hold, 30 W PD, the XMOS/SNDCARD port) come from the maker's docs and may change with new hardware.
- **Wi-Fi is 2.4 GHz only.**

## License and credits

Firmware by **FutureProofHomes**: [Satellite1-ESPHome](https://github.com/FutureProofHomes/Satellite1-ESPHome) (ESPHome firmware) and [Satellite1-XMOS](https://github.com/FutureProofHomes/Satellite1-XMOS) (sound chip firmware). The ESPHome firmware uses the ESPHome License: GPLv3 for the C++/runtime files and MIT for the rest. The sound chip firmware uses the XMOS Public Licence v1. Skypane Voice only recognizes this speaker and links to the maker's installer. It doesn't change, carry or redistribute the firmware.

## Sources

- Firmware config: [satellite1.yaml](https://github.com/FutureProofHomes/Satellite1-ESPHome/blob/develop/config/satellite1.yaml), [satellite1.base.yaml](https://github.com/FutureProofHomes/Satellite1-ESPHome/blob/develop/config/satellite1.base.yaml), [common/home_assistant.yaml](https://github.com/FutureProofHomes/Satellite1-ESPHome/blob/develop/config/common/home_assistant.yaml), [common/wifi_improv.yaml](https://github.com/FutureProofHomes/Satellite1-ESPHome/blob/develop/config/common/wifi_improv.yaml), [common/voice_assistant.yaml](https://github.com/FutureProofHomes/Satellite1-ESPHome/blob/develop/config/common/voice_assistant.yaml), [satellite1.dashboard.yaml](https://github.com/FutureProofHomes/Satellite1-ESPHome/blob/develop/config/satellite1.dashboard.yaml)
- Releases: [Satellite1-ESPHome](https://github.com/FutureProofHomes/Satellite1-ESPHome/releases), [Satellite1-XMOS](https://github.com/FutureProofHomes/Satellite1-XMOS/releases)
- Update feed: [manifest.json](https://raw.githubusercontent.com/FutureProofHomes/Documentation/refs/heads/main/manifest.json)
- Maker docs: [docs.futureproofhomes.net](https://docs.futureproofhomes.net), [Flash via USB-C](https://github.com/FutureProofHomes/Documentation/blob/main/docs/satellite1-flash-via-usb-c.md), [FAQs](https://github.com/FutureProofHomes/Documentation/blob/main/docs/satellite1-faqs.md), [Smart Speaker](https://github.com/FutureProofHomes/Documentation/blob/main/docs/satellite1-smart-speaker.md), [Introduction](https://github.com/FutureProofHomes/Documentation/blob/main/docs/satellite1-introduction.md)

---

[Back to the Guides index](../README.md)
