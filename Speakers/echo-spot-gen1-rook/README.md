# Echo Spot (rook): LineageOS 18.1, Skypane build

A LineageOS 18.1 (Android 11) build for the **Amazon Echo Spot, 1st gen (codename rook)**, made by Skypane to
run Skypane Satellite with Skypane Voice. It's built from the same sources as the rook v0.3 release
(LineageOS 18.1 + the amazon-oss device trees), at newer commits, with two Skypane changes.

**Download:** the [Releases](https://github.com/almulder/Skypane_Project/releases) page, tag
`echo-spot-rook-20261214`. Check the zip's sha256 against the release notes before you flash it.

## What's different from v0.3

- **Each Spot gets its own Wi-Fi and Bluetooth MAC** (from the device's factory data). On v0.3 every Spot
  shares `00:90:4c:1a:09:00`, so only one Spot can be on your Wi-Fi at a time.
- **Wi-Fi no longer turns itself off.** A crash in the Wi-Fi HAL (the driver's packet log sends records
  without the header the HAL expects) made Android switch Wi-Fi off after a few crashes. Fixed in
  `build/scripts/skypane-patches.sh`.
- **The mute button** is mapped for Skypane Satellite's mute service instead of acting as a second power button
  (`build/scripts/files/rook/mtk-kpd.kl`).
- Newer upstream commits: camera, wake on touch and other fixes made since v0.3.
- Signed with Skypane's own release keys (`release-keys`), not the test keys.

## Before you start

- **Your Spot must already be unlocked, with TWRP recovery.** This zip doesn't unlock anything. If your Spot
  still runs Amazon's software, follow the rook maintainer's unlock and TWRP guide first (most people install
  v0.3 that way).
- You need `adb` on a PC, a micro-USB cable (the port on the back) and the Spot's barrel charger plugged in.
- **Coming from v0.3 or any other build: the first install wipes the Spot** (Format Data), because our signing
  keys differ. Later Skypane builds install over the top and keep your data.
- Flashing any ROM can go wrong. TWRP keeps working whatever happens to the system (this zip writes only
  `system` and `boot`, never the bootloader or recovery), so keep a TWRP backup or the v0.3 zip as a way back.

## Install

1. Check the zip (PowerShell): `Get-FileHash .\lineage-18.1-20261214-SKYPANE-rook-signed.zip -Algorithm SHA256`
   must match the sha256 in the release notes.
2. Boot TWRP: `adb reboot recovery`.
3. In TWRP, make a backup (**Backup** > Boot, System, Data) and copy it to your PC
   (`adb pull /data/media/0/TWRP`), because the next step erases it.
4. First install only: **Wipe > Format Data** > type `yes`, then **Wipe > Advanced Wipe** > tick System and
   Cache > swipe.
5. **Advanced > ADB Sideload** > swipe (or run `adb shell twrp sideload`), then on the PC:
   `adb sideload .\lineage-18.1-20261214-SKYPANE-rook-signed.zip`.
   The PC may stop at 47% or say "Total xfer: 1.00x": both are normal. TWRP should end without red errors.
6. **Reboot > System.** The first boot takes a few minutes.
7. Set up Wi-Fi (no accounts needed), turn on **Developer options** (tap Build number 7 times), then
   **USB debugging** and **Rooted debugging**.
8. Add the Spot in Skypane Voice (Speakers > **Echo Show or Echo Spot (LineageOS)**): Voice installs Satellite
   and sets it up. If the mute button does nothing afterwards, turn on Satellite's mute service:
   `adb shell settings put secure enabled_accessibility_services com.skypane.satellite/com.example.ava.accessibility.MuteKeyService`
   then `adb shell settings put secure accessibility_enabled 1`.

**Updating from an earlier Skypane build:** steps 2, 5 and 6 only (no wipe).

## How it's built

`build/` has everything that makes this zip except the signing keys:

- `pinned/rook-pinned-20261212.xml`: the exact commit of every source repository (repo manifest).
- `scripts/skypane.xml`: adds the amazon-oss Wi-Fi driver (`amzn-bcmdhd`), missing from the upstream manifests.
- `scripts/sync.sh`, `build.sh`, `sign.sh`, `build-module.sh`: sync, build and sign, run inside the container
  from `Dockerfile`.
- `scripts/skypane-patches.sh`: the Wi-Fi HAL fix, applied by `build.sh`.
- `scripts/make-keys.sh`: how the release keys were made (the keys themselves are never published).

## Sources and licenses

LineageOS and AOSP (Apache 2.0 and others), the Linux kernel and the `amzn-bcmdhd` Wi-Fi driver (GPLv2):
the source of everything in the zip is at the commits listed in `build/pinned/rook-pinned-20261212.xml`
(github.com/LineageOS and github.com/amazon-oss). The device also needs Amazon's proprietary vendor files, which
come from the amazon-oss `android_vendor_amazon_*` repositories at the listed commits, as in the v0.3 build;
they're Amazon's, not covered by these licenses. Skypane's own scripts and patches here are MIT.

This build is not made or supported by Amazon, LineageOS or the rook maintainer.
