#!/bin/bash
# Sync LineageOS 18.1 + amazon-oss trees into /src and apply upstream patches.
# Run inside the container: docker exec -d skypane-rombuild bash -c '/scripts/sync.sh > /out/sync.log 2>&1; echo "EXIT=$?" >> /out/sync.log'
# Safe to run again: it undoes the patches before re-syncing.
set -euo pipefail
cd /src

exec 9>/src/.rombuild.lock
flock -n 9 || { echo "ERROR: another sync/build/sign is running"; exit 1; }

renice -n 10 -p $$ >/dev/null

JOBS="${SYNC_JOBS:-4}"
LM_BRANCH=lineage-18.1
STAMP="$(date +%Y%m%d-%H%M)"

if [ ! -d .repo ]; then
  repo init -u https://github.com/LineageOS/android.git -b lineage-18.1 --depth=1 --git-lfs
else
  # patches/apply.sh is not safe twice: undo it before syncing again.
  # (Not upstream's patches/reset.sh: it breaks on repo's detached checkouts.)
  echo ">> undoing applied patches"
  repo forall -c 'git am --abort >/dev/null 2>&1; git reset -q --hard m/lineage-18.1' || true
fi

# Local manifests: amazon-oss common + mt8163 (rook, cronos, checkers, crown) + our driver project.
# amazon_mt8168.xml (onyx, quartz) is left out: rook's trees don't need it.
mkdir -p .repo/local_manifests
for f in amazon_common.xml amazon_mt8163.xml; do
  curl -fsSL "https://raw.githubusercontent.com/amazon-oss/local_manifests/${LM_BRANCH}/${f}" \
    -o ".repo/local_manifests/${f}"
done
cp /scripts/skypane.xml .repo/local_manifests/skypane.xml

repo sync -c --no-clone-bundle --no-tags --optimized-fetch --prune --force-sync -j"${JOBS}"

# Pin before patching: after apply.sh the hashes are local git-am commits nobody else has.
# The patches project's hash is in here, so the patches can be replayed.
repo manifest -r -o "/out/pinned-sync-${STAMP}.xml"

echo ">> applying amazon-oss patches"
./patches/apply.sh

# The Wi-Fi driver must be in the tree (see skypane.xml).
test -f kernel/amazon/bcmdhd/Android.mk || { echo "ERROR: kernel/amazon/bcmdhd missing"; exit 1; }
echo ">> sync done; kernel/amazon/bcmdhd present; pinned manifest /out/pinned-sync-${STAMP}.xml"
