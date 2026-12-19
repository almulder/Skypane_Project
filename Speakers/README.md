# Speakers

Firmware for ESP32 voice speakers used with Skypane Voice. Each speaker has its own folder with its factory
file; a GitHub workflow builds it and publishes the USB installer and update feed on GitHub Pages:

| Speaker | Factory file | Install page and update feed |
|---|---|---|
| Seeed reSpeaker XVF3800 | [`respeaker-xvf3800/skypane-xvf3800.yaml`](respeaker-xvf3800/skypane-xvf3800.yaml) | https://almulder.github.io/Skypane_Project/speakers/respeaker-xvf3800/ |

The reSpeaker firmware is formatBCE's [Respeaker-ESPHome-integration](https://github.com/formatBCE/Respeaker-ESPHome-integration)
(GPLv3 / MIT), built at its release tags with Skypane's factory file. Each release lists the exact sources.
