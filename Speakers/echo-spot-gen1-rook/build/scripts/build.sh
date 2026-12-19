#!/bin/bash
# Build LineageOS 18.1 target files for one device (default rook) and check the Wi-Fi driver.
# No keys here: signing is sign.sh, in a separate offline container.
# Run inside the container: docker exec -d skypane-rombuild bash -c '/scripts/build.sh rook > /out/build-rook.log 2>&1; echo "EXIT=$?" >> /out/build-rook.log'
set -eo pipefail
DEVICE="${1:-rook}"
JOBS="${BUILD_JOBS:-22}"
cd /src

# One sync/build/sign at a time on this tree.
exec 9>/src/.rombuild.lock
flock -n 9 || { echo "ERROR: another sync/build/sign is running"; exit 1; }

# Lower priority for this script and everything it starts (Plex and the rest come first).
renice -n 10 -p $$ >/dev/null

test -f kernel/amazon/bcmdhd/Android.mk || { echo "ERROR: kernel/amazon/bcmdhd missing (run sync.sh)"; exit 1; }

# Our own source fixes (sync.sh resets the projects, so apply them every build).
/scripts/skypane-patches.sh

ccache -M 50G >/dev/null

# envsetup.sh and lunch can return non-zero harmlessly; check the result instead.
set +e
source build/envsetup.sh
lunch "lineage_${DEVICE}-userdebug"
set -e
[ "$TARGET_PRODUCT" = "lineage_${DEVICE}" ] || { echo "ERROR: lunch failed"; exit 1; }

echo ">> building target-files-package otatools with -j${JOBS}"
m -j"${JOBS}" target-files-package otatools

TF="$(ls -t "$OUT"/obj/PACKAGING/target_files_intermediates/*-target_files-*.zip | head -n1)"

# --- Wi-Fi driver must be in the build (18.1 skips a missing package silently) ---
# rook has no vendor partition: vendor is system/vendor (SYSTEM/vendor in target files).
if [ "$DEVICE" = rook ]; then
  KO="$(find "$OUT/system/vendor/lib/modules" "$OUT/vendor/lib/modules" -name amzn-bcmdhd.ko -size +0 2>/dev/null | head -n1 || true)"
  test -n "$KO" || { echo "ERROR: amzn-bcmdhd.ko missing or empty in \$OUT; Wi-Fi would be dead"; exit 1; }
  # List once into a variable: "unzip | grep -q" can die of SIGPIPE under pipefail.
  TF_LIST="$(unzip -Z1 "$TF")"
  grep -qE '^(SYSTEM/vendor|VENDOR)/lib/modules/amzn-bcmdhd\.ko$' <<<"$TF_LIST" \
    || { echo "ERROR: amzn-bcmdhd.ko not in target files"; exit 1; }
  echo ">> driver OK: $KO"
  grep -qE '^(SYSTEM/vendor|VENDOR)/usr/keylayout/mtk-kpd\.kl$' <<<"$TF_LIST" \
    || { echo "ERROR: mtk-kpd.kl (mute key layout) not in target files"; exit 1; }
  echo ">> mute key layout OK"
fi

# Hand the target files to sign.sh.
echo "$TF" > "$OUT/skypane-last-target-files.txt"
echo ">> build done: $TF"
echo ">> next: sign.sh in the offline signing container"
