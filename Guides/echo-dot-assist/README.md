# Converted Amazon Echo (echo-dot-assist) with Skypane Voice

This guide covers Amazon Echo devices converted with [echo-dot-assist](https://github.com/Gamer92000/echo-dot-assist) by Gamer92000. The conversion replaces Fire OS with a small program called **hassmic**, which looks like an ESPHome voice speaker to Skypane Voice, a self-hosted voice assistant that runs in one Docker container. It explains which Echos are supported, where the install steps live, and how to add the converted Echo to Voice with its own private key.

[Back to the Guides index](../README.md)

> **Status: should work, but not yet tested with Voice.** You need Skypane Voice
> **1.0 or newer**. Nobody has yet run a converted Echo end to end with Voice.
> That means the private key setup, the voice pipeline, and reply playback are
> all untested on real hardware. Please report what you find. Three things to
> know before you start:
>
> - The default port is **26053**, not the usual 6053, so you type
>   `<SPEAKER_IP>:26053` when you add it. **Find new speakers** also checks
>   port 26053.
> - Voice always adds it with its own private key, never without encryption.
>   The Echo sets its clock only from a link made with its own private key.
>   Without a key, timers and the "Next timer" time are wrong.
> - Giving the Echo a fixed IP address in your router is still a good idea.

## What it is

- A C program (hassmic) that runs on a rooted Echo and speaks the ESPHome native
  API. It is not ESPHome YAML firmware, and you do not need a Skypane build of it.
- Port **26053** for the ESPHome API. The Echo's own firewall only lets in TCP
  16384-32767, so this port can't be changed to 6053.
- Port **28931** for the Echo's own settings page (`http://<SPEAKER_IP>:28931/`).
- Port 16700 for a Wyoming server. Voice does not use this.
- It reports itself as ESPHome API 1.19, version "2026.11.2", with
  `platform=hassmic`.
- In Voice it shows up as:
  - a name like `echo-dot-3-xxxxxx` (the model plus the end of the MAC)
  - a friendly name like "Echo Dot 3 xxxxxx"
  - a model like "Echo Dot 3 (donut)", made by "Amazon"
- **Encryption:** the Echo starts without a key, and Voice gives it one. While it
  has no key, anyone on your network can connect to it. Once it has a key, only
  that key works. There is no time limit to set the key.
- License: MIT. Nothing from Amazon is included. The unlock and root tools are by
  R0rt1z2.
- The project calls its own code "vibecoded, unaudited". Each model was tested
  on only one unit. Use it at your own risk.

### Which Echos

| Echo | Codename | Project name | Status |
|---|---|---|---|
| Echo Dot 3rd gen (2018, D9N29T) | donut | `hassmic.echo-dot-3` | Works |
| Echo Dot 2nd gen | biscuit | `hassmic.echo-dot-2` | Works |
| Echo 2nd gen | radar | `hassmic.echo-2` | Works |
| Echo Show 5 1st gen | checkers | `hassmic.echo-show-5` | Works |
| Echo Show 8 1st gen | crown | `hassmic.echo-show-8` | Works |
| Echo Show 5 2nd gen | cronos | `hassmic.echo-show-5-2nd-gen` | Works |
| Echo Show 8 2nd gen | athena | `hassmic.echo-show-8-2nd-gen` | Works |
| Echo Input | cupcake | `hassmic.echo-input` | Works. It has no speaker, so replies play through its audio jack or a Bluetooth speaker. |
| Echo Dot 5th gen | cannoli | `hassmic.echo-dot-5` | Manual install only |
| Echo Dot 4th gen | brownie | `hassmic.echo-dot-4` | Manual install only. Voice not tried. |
| Echo 4th gen | laser | `hassmic.echo-4` | Manual install only |
| Echo Spot 1st gen | rook | none | Not usable yet. In progress (project issue #69). For the LineageOS route, see [Echo Spot (rook)](../echo-spot-gen1-rook/README.md). |
| Echo Dot 3 C78MP8, or Dot 3 with clock 36EBT3 | | | Not supported |

Echo Show 5 and Show 8 can run **either** hassmic **or** LineageOS with the
Skypane Satellite app (see the guides for the
[Show 5 1st gen](../echo-show5-gen1-checkers/README.md),
[Show 5 2nd gen](../echo-show5-gen2-cronos/README.md) and
[Show 8 1st gen](../echo-show8-gen1-crown/README.md)). You can't run both, so pick one for each device. The
Satellite route also gives you the screen as a panel.

## Where to buy

You can't buy this ready-made. It is DIY firmware for an Echo you already own or
buy used. Check the exact model number before you buy. For example, a Dot 3 must
be D9N29T, not C78MP8. On a Dot 3 (donut), Fire OS must also be version 6574.1.

## What you need

- A supported Echo on the exact Fire OS version that its model page in the
  project names.
- A **Linux PC**, either installed or booted from a live USB. A virtual machine
  or WSL will not work. Windows with Git Bash only works for an Echo that is
  already unlocked (see the project's `docs/WINDOWS.md`).
- A USB cable:
  - **Micro-USB, no soldering:** all four Shows, the Dot 2, and the Echo Input.
  - **Wires on test pads:** Dot 3.
  - **USB soldered to the amplifier board:** Echo 2.
  - **Unlock over a serial port:** Echo Show 8 2nd gen.
  - **Soldering to test pads:** Dot 4, Dot 5, and Echo 4.
- A 2.4/5 GHz Wi-Fi network that is WPA2 or open. Enterprise Wi-Fi and captive
  portal networks do not work.
- Skypane Voice 1.0 or newer.

**Warning:** the install wipes the Echo and can brick it.

## Installing the firmware

Follow the project's own README and setup. Voice does not install hassmic and
only links to the project. Skypane does not host the unlock tools or link to their downloads. They
come from R0rt1z2, who asks that they never be run from an installer or a
script, so do that part by hand.

1. On the Linux PC, clone `https://github.com/Gamer92000/echo-dot-assist`.
2. Run `scripts/setup.sh`. It guides you through the install.
3. When it asks, unlock the bootloader and root the Echo by hand. Use
   R0rt1z2's XDA thread for your model (amonet, kamakiri, or kaeru, plus TWRP).
   The threads we know of (thread pages only, not files):
   [Echo Show 5 1st gen](https://xdaforums.com/t/unlock-root-twrp-unbrick-amazon-echo-show-5-1st-gen-2019-checkers.4762900/),
   [Echo Show 5 2nd gen](https://xdaforums.com/t/unlock-root-twrp-unbrick-amazon-echo-show-5-2nd-gen-2021-cronos.4772596/),
   [Echo Show 8 1st gen](https://xdaforums.com/t/unlock-root-twrp-unbrick-amazon-echo-show-8-1st-gen-2019-crown.4766687/).
   For other models, search XDA for the model's codename from the table above.
4. The script then installs the signed hassmic build from the project's GitHub
   releases and joins Wi-Fi.

The Dot 4, Dot 5, and Echo 4 have no guided setup. They use
`firebreak unlock --device <codename> --overlay` from gamer-firebreak, plus
soldering. Follow the project's notes for those models.

## Wi-Fi

- `setup.sh` asks for your Wi-Fi name and WPA2 password.
- You can also set up Wi-Fi from a phone with the Home Assistant app over
  Bluetooth (Improv). See the project's "Setting up from a phone" wiki page.
- Keep only one Wi-Fi profile on the Echo.
- Give the Echo a fixed IP address in your router. If the address changes,
  Voice looks for the Echo at its new address by its MAC address, but a fixed
  address is more reliable.

## Reset, and removing it from Home Assistant first

An Echo can only have one key. If Home Assistant already added it, Home
Assistant set the key, and Voice can't get in.

- **Remove it from Home Assistant first** (Settings > Devices & services >
  ESPHome > the Echo > Delete). Deleting it sends an empty key, and the Echo
  goes back to having no key.
- If that doesn't work, use a **factory reset**. It keeps hassmic installed but
  forgets the key and settings. There are three ways:
  - **Hold the action button for 10 seconds.** The ring warns you at 5 seconds.
    **Never hold it past 20 seconds**, because Amazon's own reset starts at 21
    seconds. Echo Shows have no action button, so use one of the other two ways.
  - Press the **Factory reset** button entity, if some app shows it.
  - Open `http://<SPEAKER_IP>:28931/` and go to **System → When something is
    wrong → Factory reset**.
- **To clear only the key:** run `adb shell rm /data/local/hassmic/state/api_key`,
  then reboot the Echo.

If you reset an Echo that is already added in Voice, it no longer takes its old
key. When its row on the **Speakers** page shows **different speaker**, press
**Set up again**. Voice removes the old entry (its old key is deleted) and adds
the Echo at the same address with a new key. The name and room stay; its
settings and permissions start fresh. If Set up again doesn't work, remove it
on the Speakers page and add it again.

Don't add the Echo to both Home Assistant and Voice. Only one of them can hold
the key.

## Adding it in Voice

1. Open the **Speakers** page. Under **Add a speaker** > **Converted Echos**,
   the tile **Echo converted with echo-dot-assist** has a **Guide ↗** link to
   this page.
2. Do one of these:
   - Type the address as `<SPEAKER_IP>:26053`. Use a plain IPv4 address,
     because a port other than 6053 needs one.
   - Or put the IP in the address box and `26053` in Advanced > Port.
   - Or press **Find new speakers**. Voice checks port 26053 on your network
     and lists an Echo that is waiting for its key. Press **Add** on it. If it
     doesn't show up (for example, it is on another network or VLAN), type the
     address.
3. Press **Test (optional)**. It should say it found the Echo and that it's
   ready for Voice to give it a private key.
4. Press **Add speaker**. When Voice shows **Is this your speaker?**, check the
   model (for example "Echo Dot 3 (donut)") and press **Yes, add it**.
5. Voice never adds this Echo without encryption. Without a key, the clock
   never gets set, so timers are wrong and online updates fail.

Voice gives the Echo its own private key over a protected link. From then on,
only Voice can connect to it.

## Updates

- Voice can't update hassmic. The Echo updates itself from the project's GitHub
  releases.
- Updates are **Off** by default. To turn them on, open
  `http://<SPEAKER_IP>:28931/` and pick **Release** or **Beta**.
- The Echo needs to reach github.com for updates. It also needs a correct clock,
  which it only gets once it has a key (see above).
- Updates are signed. You can also push one from a PC with
  `scripts/ota-push.sh`, which uses TCP port 28929.

## Troubleshooting

- **Can't connect, or the connection is refused:**
  - Check that you typed `:26053`.
  - Check that the PC running Voice is on the same local network. The Echo's
    firewall only allows LAN traffic.
- **"Plaintext connection refused" or a key error:** something else already gave
  the Echo a key, usually Home Assistant. Remove it there or reset it (see
  above), then add it again in Voice.
- **The row shows "different speaker" after a reset or reinstall:** press
  **Set up again** on the Speakers page (see the reset section above).
- **Timers show the wrong time, or updates fail with a certificate error:** the
  Echo's clock isn't set. Make sure it was added with a key and its row shows
  **online**. It is unconfirmed whether Voice answers the Echo's time
  request.
- **It hears you but no reply plays:** the Echo downloads the reply over HTTP.
  It must be able to reach and resolve the address Voice sends. Check your
  network and DNS. This is not yet tested with Voice.
- **The Echo dropped off after a router restart:** its IP changed. Voice looks
  for it at the new address by its MAC address after a couple of minutes. If it
  doesn't come back, give it a fixed IP address in your router.
- **Echo Input is silent:** it has no speaker. Plug in a speaker through the
  audio jack or pair a Bluetooth speaker.
- For anything else, check the Echo's settings page at
  `http://<SPEAKER_IP>:28931/` and the project's wiki.

## Known limits

- Not yet tested end to end with Skypane Voice on a real Echo.
- The port is 26053, not 6053. Use a fixed IP address to be safe.
- The install is manual. You need a Linux PC, and some models need the case
  opened and soldering. It can brick the device.
- Echo Spot 1st gen is not usable yet. Echo Dot 4, Dot 5, and Echo 4 are
  manual-install only. Voice was never tried on the Dot 4.
- On Echo Show 5/8, hassmic replaces the screen experience. Use the
  LineageOS + Skypane Satellite route if you want the panel (see the guides
  linked in the model table above).
- The project is new and changes fast. Model statuses may change, so check its
  README.
- Each model was tested on one unit only. The code is unaudited.

## Credits

- [echo-dot-assist](https://github.com/Gamer92000/echo-dot-assist) by Gamer92000
  (MIT).
- Bootloader unlock and root tools by R0rt1z2 (see the XDA thread for your model).

---

[Back to the Guides index](../README.md)
