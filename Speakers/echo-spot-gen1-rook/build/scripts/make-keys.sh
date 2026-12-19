#!/bin/bash
# Make our release keys ONCE, in a one-off offline container running as uid/gid 1999
# (see tools/rombuild/README.md). /keys is never mounted in the networked build container.
# Keys have no password (unattended signing); they are protected by owner 1999:1999,
# folder 0750, files 0640, and must be backed up by Albert (encrypted). Losing them = wiping
# every device again.
set -euo pipefail
umask 027
cd /keys

if ls ./*.pk8 >/dev/null 2>&1; then
  echo "ERROR: /keys already has keys; refusing to overwrite"; exit 1
fi

SUBJECT='/C=US/ST=Colorado/L=Denver/O=SkyPane/OU=SkyPane ROM/CN=SkyPane ROM'
MAKE_KEY=/src/development/tools/make_key
test -x "$MAKE_KEY" || { echo "ERROR: $MAKE_KEY not found; sync first"; exit 1; }

for k in releasekey platform shared media networkstack; do
  # make_key asks for a password; an empty line twice = no password.
  printf '\n\n' | "$MAKE_KEY" "$k" "$SUBJECT" || true
  test -f "$k.pk8" && test -f "$k.x509.pem" || { echo "ERROR: $k not made"; exit 1; }
done
# 18.1 signs some apps with "testkey": point it at releasekey.
ln -sf releasekey.pk8 testkey.pk8
ln -sf releasekey.x509.pem testkey.x509.pem

chmod 640 ./*.pk8 ./*.x509.pem
ls -l /keys
for k in releasekey platform; do
  echo "$k: $(openssl x509 -in "$k.x509.pem" -noout -fingerprint -sha256)"
done
