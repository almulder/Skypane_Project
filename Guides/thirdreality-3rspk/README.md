# ThirdReality Voice & Music Assistant Dev Edition with Skypane Voice

This guide covers the ThirdReality Voice & Music Assistant Dev Edition (model `3RSPK`) with Skypane Voice, a self-hosted voice assistant that runs in one Docker container. The speaker's stock firmware already speaks the ESPHome native API, so you do not need to flash anything: you set up its Wi-Fi over Bluetooth, then add it to Voice without encryption. It also covers reflashing, updates, reset and the security settings you should change.

[Back to the Guides index](../README.md)

> **Status: should work, not yet tested on a real unit.** Skypane Voice 1.0 or newer lists this speaker. Its stock firmware speaks the ESPHome native API, so you do not need to flash anything. Three things are still missing or unproven:
>
> 1. **No encryption, ever.** The firmware has no Noise encryption, so Voice can never give it a private key. You add it with **Allow without encryption**.
> 2. **Wi-Fi setup needs Bluetooth (Improv via BLE).** Voice has no Bluetooth path. You set up Wi-Fi with the Home Assistant companion app or (unconfirmed) another Improv BLE tool.
> 3. **Not yet tested end to end.** Nobody has yet run a real unit against Voice. Treat it as a beta speaker and report what you find.

## What it is

The Voice & Music Assistant Dev Edition (model name `3RSPK`) is a smart speaker from ThirdReality. It runs Linux on an Amlogic A113X chip. Its voice app, `linux-voice-assistant-cpp`, is a C++ program that copies the ESPHome native API. It is not ESPHome firmware, and you do not build it with ESPHome YAML.

What Voice sees when it connects:

| Item | Value |
|---|---|
| API port | `6053` (TCP) |
| Project name | `ThirdReality.Linux Voice Assistant (C++)` |
| Manufacturer / model | `ThirdReality` / `Linux Voice Assistant` |
| Encryption | None (plain-text API, no password) |
| Device name | `3RSPK-XXXXXXXXXXXX` |
| mDNS | `_esphomelib._tcp`, with `board=aarch64` and `platform=ThirdReality` |
| Reported ESPHome version | `2025.9.0` (a fixed string, not a real ESPHome version) |
| API version | 1.10 on released firmware v1.2.6; 1.15 on the unreleased development branch |

Source code: <https://github.com/thirdreality/voice-music-assistant> (Apache-2.0). The C++ app is on the **`linux-voice-assistant`** branch (the default branch), under `buildroot/package/thirdreality/linux-voice-assistant-cpp`. The `master` branch does not have it. There is no separate `linux-voice-assistant-cpp` repository.

## Where to buy

ThirdReality sells it in its own shop: <https://thirdreality.com/product/voice-music-assistant-dev-edition/>

Price, stock and shipping regions: (unconfirmed). Check the shop page.

## What you need

- The speaker and its power supply.
- A **2.4 GHz** Wi-Fi network. The speaker does not join 5 GHz networks.
- A phone with Bluetooth and the **Home Assistant companion app**, for Wi-Fi setup (see below). You do not need to keep Home Assistant after setup.
- Skypane Voice **1.0 or newer**, on the same network as the speaker.
- Only if you want to reflash: a Windows PC, a USB-C **data** cable (not a charge-only cable), and the Amlogic USB Burning Tool.

## Installing firmware

**You normally skip this.** The speaker ships with working firmware. Reflash only if the speaker will not start or you want a clean image.

1. Download the latest image from ThirdReality's releases page: <https://github.com/thirdreality/voice-music-assistant/releases>. At the time of writing that is **v1.2.6** (2026-12-08): `trspk_1.02.06.img` (full image) and `trspk_1.02.06.swu` (update package).
2. Download `tools/Aml_Burn_Tool.zip` from the ThirdReality repository's `master` branch, which is where its README links it. Unzip it.
3. Run `Setup_Aml_Burn_Tool_V3.1.0.exe` to install the USB drivers.
4. Open `v2/Aml_Burn_Tool.exe`, load the `.img` file and click **Start**.
5. With the speaker powered off, connect it to the PC with the USB-C data cable (or a debug board), then power it on. The tool writes the image.
6. When the tool shows that it is done, unplug the speaker and power it on normally.

If you would rather build your own image, the repository builds with `./go --docker trspk <version>`. Voice does not need a custom build.

## Wi-Fi setup

The speaker sets up Wi-Fi with **Improv via Bluetooth (BLE)**. It is ready for setup when its light **blinks yellow**.

With the Home Assistant companion app:

1. Open the app on your phone, with Bluetooth on, near the speaker.
2. Go to **Settings > Devices & services**. Under **Discovered**, find **`3RSPK-XXXXX Improv via BLE`**.
3. Choose your **2.4 GHz** network and enter its password.
4. The speaker says "Your device is ready to connect to Home Assistant." It is now on Wi-Fi and listening on port 6053.
5. **Do not add the ESPHome device to Home Assistant** if Home Assistant offers it next (`3RSPK-XXXXXXXXXXXX ESPHome`). Press **Ignore**, or just close the app. A speaker can only talk to one controller well at a time.

Without Home Assistant: any Improv-over-BLE tool (for example a Web Bluetooth Improv page) may work, but this is **(unconfirmed)**.

Find the speaker's IP address in your router's client list. It shows up as `3RSPK-...`. We call it `<SPEAKER_IP>` below. A DHCP reservation for it in your router is a good idea.

## Reset, and removing it from Home Assistant first

If the speaker was used with Home Assistant before:

1. In Home Assistant, go to **Settings > Devices & services > ESPHome**, open the `3RSPK-...` device and **delete** it. Otherwise Home Assistant keeps connecting to the speaker and fights with Voice.
2. Then add it in Voice (next section). You do not need a factory reset only to move it.

Factory reset (clears Wi-Fi too): **press and hold the Home button for 15 seconds**, and let go after the prompt sound. The light blinks yellow again, and you do Wi-Fi setup again.

If the speaker was already added in Voice and stops connecting after a reset, remove it on the **Speakers** page (**Remove**) and add it again. Voice's **Set up again** button is only for speakers with encryption, so it does not apply to this one.

## Adding it in Voice

1. In Voice, open the **Speakers** page.
2. Press **Find new speakers**. The speaker should appear as `3RSPK-...`, marked **not encrypted**. Press **Add without encryption** next to it. If it does not show up, type `<SPEAKER_IP>` in the **Speaker's address** box instead (port 6053 is the default) and press **Add speaker**.
3. Voice shows **Is this your speaker?** with what answered at that address. Check that it is the ThirdReality speaker.
4. Voice explains that this speaker's firmware has no encryption. Make sure **Allow without encryption for this speaker** is ticked (**Add without encryption** ticks it for you; if you typed the address, tick it yourself). **Yes, add it** stays grayed out until it is ticked.
5. Press **Yes, add it**.
6. Say the wake word and ask something simple to test it.

What "without encryption" means: traffic between Voice and the speaker is not encrypted, and anything on your network could pretend to be this speaker. You decide what it may do on the **Safety** and **Devices** pages in Voice. Keep it on a network you trust.

Leave the speaker's **Speech Processing** option on its default (the API pipeline, so Voice does the speech). The speaker's own "3R Speaker" local speech mode is built for Home Assistant and has not been tested with Voice.

## Updates

Voice **cannot update this speaker's firmware**. There is no ESPHome update manifest.

The speaker updates itself through ThirdReality's cloud:

- It checks `ota.cloud.3reality.com` once a day (around 02:00 local time) and also when a controller connects. It sends its model, version and MAC address.
- It downloads the update, checks its MD5 and installs it with `swupdate`.
- The firmware shows this as an update entity named **Firmware Update**. Whether Voice can start that update from its side is **(unconfirmed)**.

To update by hand, flash the newest `.img` from the releases page (see "Installing firmware"). Release `.swu` files are update packages for the speaker's own updater.

Released v1.2.6 and the newer development branch differ (API version and audio features). After an update, check that the speaker still answers in Voice. If it does not, see Troubleshooting.

## Troubleshooting

| Problem | What to try |
|---|---|
| Not found by **Find new speakers** | Type `<SPEAKER_IP>` by hand. Check that Voice and the speaker are on the same network and that port 6053 is not blocked. |
| Voice says it cannot connect | Make sure Home Assistant no longer has the speaker (delete it there). Power-cycle the speaker. |
| Voice asks for a key or encryption | This speaker has none. Tick **Allow without encryption for this speaker**. It can never be keyed. |
| Speaker will not join Wi-Fi | Use a 2.4 GHz network. Hold Home for 15 seconds to reset, then set up Wi-Fi again. |
| Wrong time or time zone on the speaker | The speaker asks the controller for the time after it connects, and again at 1, 5 and 15 minutes, then every hour. If it keeps drifting, your Voice version may not answer that request yet. Report it. |
| Wake word works but no answer, or audio is broken | Audio handling is not yet tested with Voice. The development branch sends extra audio formats (multi-channel, wake-word audio) that v1.2.6 does not. Note your firmware version and report it. |
| Speaker will not start at all | Reflash the latest `.img` with the Amlogic USB Burning Tool. |

## Security warning

Dev Edition images are open by design:

- **SSH as root** with a default password that ThirdReality publishes in its [repository README](https://github.com/thirdreality/voice-music-assistant#readme).
- **ADB over TCP port 5555 on all network interfaces, with no authentication.**

Anyone on your network can get full control of the speaker. To turn ADB over the network off, set `ADB_TCP_PORT=` (empty) in `/etc/default/adbd` on the speaker and reboot it. Change the root password too. Put the speaker on a network you trust, or on its own VLAN.

## Known limits

- **No encryption, no password.** The API is plain text only. Voice must not try to send it a key: the speaker would silently ignore it and Voice would wait until it times out.
- **Wi-Fi setup needs Bluetooth**, normally the Home Assistant companion app. A non-HA Improv tool is (unconfirmed).
- **Firmware updates come from ThirdReality's cloud**, not from Voice. Whether Voice can start them is (unconfirmed).
- **Two firmware versions in the wild:**
  - Released **v1.2.6**: API 1.10, features Voice Assistant, API Audio, Timers, Announce and Start Conversation.
  - **Development branch** (not yet released): API 1.15, adds Multi-Channel Audio and Wake-Word Audio, and only sends Start Conversation if that option is on.
  - When the development-branch changes will ship in a release: (unconfirmed).
- **Not tested on a real unit with Voice.** Connection, audio, timers and announcements come from reading the source code only.
- Microphone and echo-cancellation quality in real use: (unconfirmed). ThirdReality says it uses ALSA echo cancellation with a hardware loopback and WebRTC noise suppression.
- Licenses: the repository is Apache-2.0. The firmware image may also include GPL-3.0-or-later parts (eSpeak-NG, sanoTTS runtime) (unconfirmed).

## Sources

- <https://github.com/thirdreality/voice-music-assistant> (README, releases)
- <https://github.com/thirdreality/voice-music-assistant/tree/linux-voice-assistant/buildroot/package/thirdreality/linux-voice-assistant-cpp> (C++ app, development branch)
- <https://github.com/thirdreality/voice-music-assistant/tree/v1.2.6/buildroot/package/thirdreality/linux-voice-assistant-cpp> (C++ app, released v1.2.6)
- <https://github.com/thirdreality/voice-music-assistant/releases>
- <https://thirdreality.com/product/voice-music-assistant-dev-edition/>
