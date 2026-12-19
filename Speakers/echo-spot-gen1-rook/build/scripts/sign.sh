#!/bin/bash
# Sign the last build.sh output with our keys and make the flashable zip.
# Runs ONLY in a one-off container with --network none (see README.md), the only place /keys is mounted.
# Output in /out: signed zip + .sha256, the zip's updater-script, the pinned manifest.
set -eo pipefail
DEVICE="${1:-rook}"
STAMP="$(date +%Y%m%d)"
cd /src

exec 9>/src/.rombuild.lock
flock -n 9 || { echo "ERROR: another sync/build/sign is running"; exit 1; }

test -r /keys/releasekey.pk8 || { echo "ERROR: cannot read /keys (group 1999?)"; exit 1; }

# The signing tools chmod/utime the key files they add to the zip (common.ZipWrite), which fails on the
# read-only /keys mount. Sign from a copy in /tmp, which is a RAM tmpfs that disappears with this container.
KEYS=/tmp/keys
( umask 077 && mkdir -p "$KEYS" && cp -rP /keys/. "$KEYS"/ )

set +e
source build/envsetup.sh
lunch "lineage_${DEVICE}-userdebug"
set -e
[ "$TARGET_PRODUCT" = "lineage_${DEVICE}" ] || { echo "ERROR: lunch failed"; exit 1; }

TF="$(cat "$OUT/skypane-last-target-files.txt")"
test -f "$TF" || { echo "ERROR: no target files; run build.sh first"; exit 1; }

WORK="$OUT/skypane"
mkdir -p "$WORK"
rm -f "$WORK"/signed-target_files-*.zip "$WORK"/*.zip   # keep only this run's (disk space)
SIGNED_TF="$WORK/signed-target_files-${DEVICE}-${STAMP}.zip"
ZIP_NAME="lineage-18.1-${STAMP}-SKYPANE-${DEVICE}-signed.zip"
ZIP="$WORK/$ZIP_NAME"

echo ">> signing $TF"
sign_target_files_apks -o -d "$KEYS" "$TF" "$SIGNED_TF"

# framework-res must carry our platform cert (META/apkcerts.txt is not rewritten, so check the APK).
unzip -p "$SIGNED_TF" SYSTEM/framework/framework-res.apk > "$WORK/framework-res.apk"
WANT="$(openssl x509 -in "$KEYS/platform.x509.pem" -outform DER | sha256sum | cut -d' ' -f1)"
apksigner verify --print-certs "$WORK/framework-res.apk" | tee "$WORK/framework-res.certs.txt"
grep -qi "certificate SHA-256 digest: ${WANT}" "$WORK/framework-res.certs.txt" \
  || { echo "ERROR: framework-res.apk is not signed with our platform key"; exit 1; }
rm -f "$WORK/framework-res.apk"
echo ">> framework-res signed with our platform key ($WANT)"

echo ">> making the OTA zip"
ota_from_target_files -k "$KEYS/releasekey" --block --backup=true "$SIGNED_TF" "$ZIP"

# --- publish to /out (no key material: only the zip, its hash, the script and the manifest) ---
cp "$ZIP" "/out/$ZIP_NAME"
( cd /out && sha256sum "$ZIP_NAME" > "$ZIP_NAME.sha256" )
unzip -p "/out/$ZIP_NAME" META-INF/com/google/android/updater-script > "/out/${ZIP_NAME%.zip}.updater-script.txt"
PINNED="$(ls -t /out/pinned-sync-*.xml | head -n1)"
cp "$PINNED" "/out/${DEVICE}-pinned-${STAMP}.xml"

echo ">> done"
ls -l /out
cat "/out/$ZIP_NAME.sha256"
