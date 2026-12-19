#!/bin/bash
# Our own source fixes, applied on top of the synced tree. Safe to run again: each fix
# checks for its marker first. sync.sh resets every project, so build.sh runs this
# before each build.
set -euo pipefail
cd /src

# --- 1. Wi-Fi HAL crash on rook (found 2026-12-14) ---
# The amzn-bcmdhd driver sends GOOGLE_DEBUG_RING_EVENT data whose entry header claims
# more bytes than the attribute holds. SetLogHandler::handleEvent passed that size on,
# and the HAL's ring-buffer callback copied past the end of the buffer: SIGSEGV in
# android.hardware.wifi@1.0-service-lazy every few seconds to minutes; after a few
# crashes Android turns Wi-Fi off. Fix: check the sizes before using them.
python3 - hardware/broadcom/wlan/bcmdhd/wifi_hal/wifi_logger.cpp <<'PY'
import re, sys
path = sys.argv[1]
src = open(path, encoding="utf-8", newline="").read()
MARK = "SkyPane: ring data size check"
if MARK in src:
    print(">> wifi_logger.cpp: already patched")
    sys.exit(0)

# a) The ring status copy: never read more than the attribute holds.
old_status = re.compile(
    r"memcpy\(&status, it\.get_data\(\), sizeof\(status\)\);")
if len(old_status.findall(src)) != 1:
    sys.exit("ERROR: wifi_logger.cpp: ring status memcpy not found exactly once")
src = old_status.sub(
    "memcpy(&status, it.get_data(),\n"
    "                            (size_t)it.get_len() < sizeof(status) ?\n"
    "                            (size_t)it.get_len() : sizeof(status));",
    src)

# b) The ring data callback: only pass bytes that are really there.
old_cb = re.compile(
    r"if \(mHandler\.on_ring_buffer_data\) \{\s*"
    r"/\* Skip msg header\. Retrieved log \*/\s*"
    r"char \*pBuff;\s*"
    r"wifi_ring_buffer_entry \*buffer_entry =\s*"
    r"\(wifi_ring_buffer_entry \*\) buffer;\s*"
    r"pBuff = \(char \*\) \(buffer_entry \+ 1\);\s*"
    r"\(\*mHandler\.on_ring_buffer_data\)\(\(char \*\)status\.name, pBuff,\s*"
    r"buffer_entry->entry_size, &status\);\s*"
    r"\}")
if len(old_cb.findall(src)) != 1:
    sys.exit("ERROR: wifi_logger.cpp: ring data callback not found exactly once")
new_cb = (
    "/* " + MARK + ": the driver's entry header can claim more bytes than\n"
    "             * the attribute holds; reading that far crashed the Wi-Fi HAL. */\n"
    "            status.name[sizeof(status.name) - 1] = '\\0';\n"
    "            if (mHandler.on_ring_buffer_data && buffer != NULL &&\n"
    "                    buffer_size >= (int)sizeof(wifi_ring_buffer_entry)) {\n"
    "                /* Skip msg header. Retrieved log */\n"
    "                wifi_ring_buffer_entry *buffer_entry =\n"
    "                            (wifi_ring_buffer_entry *) buffer;\n"
    "                char *pBuff = (char *) (buffer_entry + 1);\n"
    "                int avail = buffer_size - (int)sizeof(wifi_ring_buffer_entry);\n"
    "                int entry_size = buffer_entry->entry_size;\n"
    "                if (entry_size > avail) {\n"
    "                    entry_size = avail;\n"
    "                }\n"
    "                (*mHandler.on_ring_buffer_data)((char *)status.name, pBuff,\n"
    "                    entry_size, &status);\n"
    "            }")
src = old_cb.sub(lambda m: new_cb, src)
open(path, "w", encoding="utf-8", newline="").write(src)
print(">> wifi_logger.cpp: patched (ring data size check)")
PY

grep -q "SkyPane: ring data size check" hardware/broadcom/wlan/bcmdhd/wifi_hal/wifi_logger.cpp \
  || { echo "ERROR: wifi_logger.cpp patch missing"; exit 1; }

# --- 2. rook mute button (added 2026-12-14) ---
# The Spot's mute button is on the mtk-kpd keypad (keys 114 VOLUME_DOWN, 116 POWER,
# 138 HELP; volume up is a separate "keys" device). Our layout maps 116 to F12, which
# Satellite's MuteKeyService turns into a mic mute. Stock rook ships no mtk-kpd.kl, so
# without this the button acts as Power. Satellite's accessibility setting is not part
# of the ROM: Voice/adb still turns it on.
mkdir -p device/amazon/rook/skypane
install -m 644 /scripts/files/rook/mtk-kpd.kl device/amazon/rook/skypane/mtk-kpd.kl
if ! grep -q "SkyPane: mute key layout" device/amazon/rook/device.mk; then
  printf '%s\n' '' \
    '# SkyPane: mute key layout (mute button -> F12 for Satellite; see tools/rombuild)' \
    'PRODUCT_COPY_FILES += \' \
    '    device/amazon/rook/skypane/mtk-kpd.kl:$(TARGET_COPY_OUT_VENDOR)/usr/keylayout/mtk-kpd.kl' \
    >> device/amazon/rook/device.mk
  echo ">> rook device.mk: mute key layout added"
else
  echo ">> rook device.mk: mute key layout already there"
fi
echo ">> skypane patches done"
