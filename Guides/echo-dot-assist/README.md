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
| Echo Dot 5th gen | cannoli | `hassmic.echo-dot-5` | Manual install. The project also has a guided setup, not yet run on a real Dot 5 when we checked. |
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
be D9N29T, not C78MP8. You don't need to look for one Fire OS version: for most
models the setup writes the version it needs.

## What you need

- A supported Echo that you have never updated. Don't set it up with the Alexa app, and keep it off Wi-Fi: the
  older its Fire OS, the likelier the unlock works.
- Amazon's Fire OS file for your model, saved in `~/Downloads` on the Linux PC. The setup asks for exactly this
  file, checks it, and puts it on the Echo when needed. Don't rename another version. The Dot 4, Dot 5 and
  Echo 4 are not in this table, because their tool downloads the file itself.

  | Model | File | Page to download it from |
  |---|---|---|
  | donut | `update-kindle-donut_puffin-NS65741_user_8138_0013222529668.bin` | [FTVDB](https://ftvdb.com/echo/firmware/com.amazon.donut.android.os/f7cd5f3b6d6bfa59e5ba6a6779285c34-13222529668-fire-os-6574-1-ns65741-8138-2026-08-31/) |
  | biscuit | `update-kindle-biscuit_puffin-NS65741_user_8146_0013222531716.bin` | [FTVDB](https://ftvdb.com/echo/firmware/com.amazon.biscuit.android.os/8ca06ee4ef2806c974d2944b7fadd543-13222531716-fire-os-6574-1-ns65741-8146-2026-09-17/) |
  | radar | `update-kindle-radar_puffin-NS6572_user_6436_0012718777476.bin` | [FTVDB](https://ftvdb.com/echo/firmware/com.amazon.radar.android.os/17af64ecc5b8f0303daf4e2a37c75b1a-12718777476-fire-os-6-5-7-2-ns6572-6436-2026-03-21/) |
  | checkers | `update-kindle-checkers-NS65741_user_8149_0013222532484.bin` | [FTVDB](https://ftvdb.com/echo/firmware/com.amazon.checkers.android.os/2a4c5a8f3af7da963955229bd1431411-13222532484-fire-os-6574-1-ns65741-8149-2026-09-28/) |
  | crown | `update-kindle-crown-NS6570_user_6074_0012383140484.bin` | [FTVDB](https://ftvdb.com/echo/firmware/com.amazon.crown.android.os/90ad1be88b4e7ed9ddb0ef58c8d6200a-12383140484-fire-os-6-5-7-0-ns6570-6074-2025-08-23/) |
  | cronos | `update-kindle-cronos-NS65741_user_8149_0013222532484.bin` | [FTVDB](https://ftvdb.com/echo/firmware/com.amazon.cronos.android.os/c204364d8a65c6da5d60024c6334fe1e-13222532484-fire-os-6574-1-ns65741-8149-2026-09-28/) |
  | athena | `update-kindle-athena-PS75741_user_7080_0036274153604.bin` | [FTVDB](https://ftvdb.com/echo/firmware/com.amazon.athena.android.os/84ffb126664e1a3569404ba61d580e05-36274153604-fire-os-7574-1-ps75741-7080-2026-09-29/) |
  | cupcake | `update-kindle-cupcake-NS6575_user_8338_0013323244164.bin` | [FTVDB](https://ftvdb.com/echo/firmware/com.amazon.cupcake.android.os/675ff746519090e1cbd2366a92132d55-13323244164-fire-os-6-5-7-5-ns6575-8338-2026-10-14/) |

  On the Show 8 2nd gen (athena) the setup does not change the Fire OS version. Builds 7077, 7080 and 7082 are
  fine; on others it warns and asks first.
- A **Linux PC**, either installed or booted from a live USB. A virtual machine
  or WSL will not work. Windows with Git Bash only works for an Echo that is
  already unlocked (see the project's `docs/WINDOWS.md`).
- A USB cable:
  - **Micro-USB, no soldering:** all four Shows, the Dot 2, and the Echo Input.
  - **Wires on test pads:** Dot 3.
  - **USB soldered to the amplifier board:** Echo 2.
  - **Unlock over a serial port:** Echo Show 8 2nd gen.
  - **Soldering to test pads:** Dot 4, Dot 5, and Echo 4.

  Wires for the models that need opening. Never connect the cable's red wire (5 V); insulate its end. The Echo
  runs on its own power adapter. Use a cable with a USB-A plug on the PC side.

  | Echo | Ground (black) | D- (white) | D+ (green) |
  |---|---|---|---|
  | Dot 3 (donut) | TM3, or any metal shield | TM4 | TM5 |
  | Echo 2 (radar), amplifier board | TP13, or any metal shield | TP14 | TP15 |
  | Dot 4 (brownie) | TM92, or a metal shield | TM49 | TM48 |
  | Dot 5 (cannoli), 3x3 pad block, FLEX SIDE at the top | center pad, or the metal shield | the pad straight below the center | the corner pad to the left of D- |
  | Echo 4 (laser) | TM6, or a metal shield | TM2 | TM1 |

  **Dot 4: the pad TM91 next to these carries 12 V. Put tape over it before you solder.** On the Dot 4, Dot 5 and
  Echo 4, leave the wires on after the install: they are the only way back in if the Echo stops starting.

- A 2.4/5 GHz Wi-Fi network that is WPA2 or open. Enterprise Wi-Fi and captive
  portal networks do not work.
- Skypane Voice 1.0 or newer.

**Warning:** the install wipes the Echo and can brick it.

## Installing the firmware

Follow the project's own README and setup. Voice does not install hassmic and
only links to the project. Skypane does not host the unlock tools or link to their downloads. They
come from R0rt1z2, who asks that they never be run from an installer or a
script, so do that part by hand.

These steps are for every model except the Dot 4, Dot 5 and Echo 4, which have their own steps below.

1. On the Linux PC, install the tools (Ubuntu or Debian):
   `sudo apt install git curl adb fastboot python3 make unzip e2fsprogs`. Keep about 7 GB of disk free for an Echo
   Show, or 1 GB for the others. Then:
   ```sh
   git clone https://github.com/Gamer92000/echo-dot-assist
   cd echo-dot-assist
   ```
2. Run `scripts/setup.sh <codename>`, for example `scripts/setup.sh donut` (codenames are in the table above). It
   says what it will do and asks you to type `yes`, because it wipes the Echo. You can stop it with Ctrl+C; run
   the same command again to go on where it stopped. When it offers GitHub's ready-made build, take it: then
   nothing has to be compiled.
3. When it asks, unlock the bootloader and root the Echo by hand. Use
   R0rt1z2's XDA thread for your model (amonet, kamakiri, or kaeru, plus TWRP).
   The threads (thread pages only, not files):
   [Echo Show 5 1st gen](https://xdaforums.com/t/unlock-root-twrp-unbrick-amazon-echo-show-5-1st-gen-2019-checkers.4762900/),
   [Echo Show 5 2nd gen](https://xdaforums.com/t/unlock-root-twrp-unbrick-amazon-echo-show-5-2nd-gen-2021-cronos.4772596/),
   [Echo Show 8 1st gen](https://xdaforums.com/t/unlock-root-twrp-unbrick-amazon-echo-show-8-1st-gen-2019-crown.4766687/),
   [Echo Show 8 2nd gen](https://xdaforums.com/t/unlock-root-twrp-unbrick-amazon-echo-show-8-2nd-gen-2021-athena.4804958/),
   [Echo Dot 3rd gen](https://xdaforums.com/t/unlock-root-twrp-unbrick-amazon-echo-dot-3rd-gen-2018-donut.4801400/),
   [Echo Dot 2nd gen](https://xdaforums.com/t/unlock-root-twrp-unbrick-amazon-echo-dot-2nd-gen-2016-biscuit.4761416/),
   [Echo 2nd gen](https://xdaforums.com/t/unlock-root-twrp-unbrick-amazon-echo-2nd-gen-2017-radar.4801290/),
   [Echo Input](https://xdaforums.com/t/unlock-root-twrp-unbrick-amazon-echo-input-2018-cupcake.4797603/).

   Do it in this order:
   - **Unlock, then stop as soon as TWRP is running** (on the Dots and the Echo 2 the ring turns white; the Shows
     show it on screen, where you tap **Keep Read Only** if it asks). Don't install the thread's firmware. Press
     Enter in the setup.
   - On the Dot 2, Dot 3, Echo 2 and Echo Input, the setup now writes the Fire OS file to both halves of the
     storage. Don't switch the active half yourself.
   - When the setup asks for root, install the thread's `boot-root.zip` from TWRP by hand and press Enter. The Echo
     Input uses the `boot-root.zip` from the Dot 3 thread. On the Show 5 (both) and the Show 8 1st gen, skip
     `boot-root.zip`: the setup makes its own.
   - **Never write `lk`, `preloader`, `tee1` or `tee2` yourself.** That can brick the Echo for good.
4. The script then installs the signed hassmic build from the project's GitHub
   releases and joins Wi-Fi.

### Dot 4, Dot 5 and Echo 4

The Dot 4 (brownie), Dot 5 (cannoli) and Echo 4 (laser) go a different way. There is no XDA step. Each was tried on
very few Echos, so expect trouble; we have not tried this. (The Dot 5 also has `scripts/setup.sh cannoli`, which
had not been run on a real Dot when we checked.)

1. Open the Echo with its power unplugged and solder the three wires (see the wire table under
   [What you need](#what-you-need)).
2. Install `adb`, `fastboot`, `git`, Python 3.12 or newer and [uv](https://docs.astral.sh/uv/) on the Linux PC. Keep
   about 4 GB free for an Echo 4.
3. Get the tool. Put your codename in the rules line:
   ```sh
   git clone https://github.com/Gamer92000/gamer-firebreak
   cd gamer-firebreak
   uv sync
   sudo install -m 644 contrib/73-<codename>.rules /etc/udev/rules.d/
   sudo udevadm control --reload-rules && sudo udevadm trigger
   sudo usermod -aG plugdev,dialout "$USER"
   ```
   Log out and back in.
4. From the newest entry on the project's [releases page](https://github.com/Gamer92000/echo-dot-assist/releases) (a
   beta is fine), download `hassmic-<codename>-overlay.zip`. Don't unzip it.
5. Plug the wired USB cable into the PC, leave the Echo's power unplugged, and unplug any phone. Then run, in the
   `gamer-firebreak` folder:
   ```sh
   uv run firebreak unlock --device <codename> --overlay ~/Downloads/hassmic-<codename>-overlay.zip
   ```
6. Type `yes` when it asks. Several times it asks you to disconnect the power: unplug it, wait 5 seconds, press
   Enter, and plug it back in only when it says so. If it says the Echo did not answer, do that again.
   On a Dot 5 with Fire OS older than build 8349 it also asks about a one-way upgrade. That step can't be undone.
7. It downloads Amazon's Fire OS, makes a backup on the PC, and writes the new system. If it stops, run the same
   command again. It is done when it says the Echo is rooted.
8. Never use TWRP's own wipe, format or zip-install menus on these three.

To go back to Amazon's software: `uv run firebreak stock --device <codename>`.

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

## Going back to Amazon's software

We have not tried any of this ourselves.

- **Take hassmic off:** in the `echo-dot-assist` folder, with the Echo on USB, run
  `scripts/install-system.sh --uninstall`. On the Shows this also wipes the Echo; tap **Keep Read Only** if TWRP
  asks.
- **Dot 2, Dot 3, Echo 2 and Echo Input, all of Fire OS again:** this wipes the Echo. Start TWRP
  (`adb reboot recovery`) and write the Fire OS file from [What you need](#what-you-need) twice, once for each half
  of the storage. After each `adb reboot recovery`, wait until TWRP is running before the next line:
  ```sh
  adb shell twrp wipe cache; adb shell twrp wipe data
  adb push <Fire OS file>.bin /sdcard/update.zip
  adb shell twrp install /sdcard/update.zip
  adb reboot recovery
  adb shell twrp install /sdcard/update.zip
  adb reboot
  ```
  The second install must name the other slot (A or B) than the first.
- **Shows:** read what the unlock thread for your model says about going back to stock first, and follow it. On all
  four Shows (Show 5 and Show 8, both generations) Amazon's file also writes the bootloader, and a failed or interrupted
  install can brick the Show for good. If you install it in TWRP, keep the power and USB connected until TWRP says it is
  done. For the Show 5 models, the warnings and steps are in our guides for the
  [Show 5 1st gen](../echo-show5-gen1-checkers/README.md#125-back-to-stock-fire-os) and the
  [Show 5 2nd gen](../echo-show5-gen2-cronos/README.md#125-back-to-stock-fire-os).
- **Dot 4, Dot 5 and Echo 4:** use the `firebreak stock` command
  [above](#dot-4-dot-5-and-echo-4).

Once Amazon's software is back and online, it updates itself, and the unlock may not work again.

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
- Echo Spot 1st gen is not usable yet. Echo Dot 4, Dot 5, and Echo 4 need
  soldering and a separate install (the Dot 5's guided setup had not been run on
  a real Dot when we checked). Voice was never tried on the Dot 4.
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
