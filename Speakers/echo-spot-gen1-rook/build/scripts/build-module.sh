#!/bin/bash
# Build one module (for a quick on-device test) with our patches applied.
# Run inside the container: docker exec -d skypane-rombuild bash -c '/scripts/build-module.sh libwifi-hal > /out/build-module.log 2>&1; echo "EXIT=$?" >> /out/build-module.log'
set -eo pipefail
MODULE="${1:?module name}"
DEVICE="${2:-rook}"
JOBS="${BUILD_JOBS:-22}"
cd /src

exec 9>/src/.rombuild.lock
flock -n 9 || { echo "ERROR: another sync/build/sign is running"; exit 1; }
renice -n 10 -p $$ >/dev/null

/scripts/skypane-patches.sh

set +e
source build/envsetup.sh
lunch "lineage_${DEVICE}-userdebug"
set -e
[ "$TARGET_PRODUCT" = "lineage_${DEVICE}" ] || { echo "ERROR: lunch failed"; exit 1; }

echo ">> building ${MODULE} with -j${JOBS}"
m -j"${JOBS}" "${MODULE}"
find "$OUT" -name "${MODULE}.so" -newer /src/.rombuild.lock -printf '%TY-%Tm-%Td %TH:%TM %s %p\n' 2>/dev/null || true
echo ">> module build done"
