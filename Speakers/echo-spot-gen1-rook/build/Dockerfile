# skypane-rombuild: LineageOS 18.1 build host for Amazon Echo devices (rook first).
# Plan: docs/plans/rom-rook-build.md
#
# Ubuntu 20.04 is LineageOS 18.1's tested host. No JDK: 18.1 ships its own prebuilt.
# Nothing is written into the container layer at run time: /src, /ccache, /tmp,
# /home/build, /out and /keys are bind mounts on the Unraid cache pool.

FROM ubuntu:20.04

ENV DEBIAN_FRONTEND=noninteractive \
    LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    TZ=America/Denver

# LineageOS wiki package list for 18.1, plus what the plan adds
# (kmod, cpio, ca-certificates, gnupg, python-is-python3) and openssl/unzip for signing.
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      bc bison build-essential ca-certificates ccache cpio curl flex \
      g++-multilib gcc-multilib git git-lfs gnupg gperf imagemagick kmod \
      lib32ncurses5-dev lib32readline-dev lib32z1-dev libelf-dev liblz4-tool \
      libncurses5 libncurses5-dev libsdl1.2-dev libssl-dev libxml2 libxml2-utils \
      lzop openssl pngcrush procps python3 python-is-python3 rsync schedtool \
      squashfs-tools tzdata unzip xsltproc zip zlib1g-dev \
 && rm -rf /var/lib/apt/lists/*

# Google's repo launcher.
RUN curl -fsSL https://storage.googleapis.com/git-repo-downloads/repo -o /usr/local/bin/repo \
 && chmod 755 /usr/local/bin/repo

# Build user matches Unraid's nobody:users (99:100), so files on the share are owned normally.
# The git identity is system-wide because HOME is a bind mount (repo and git am need one).
RUN useradd -u 99 -g 100 -M -d /home/build -s /bin/bash build \
 && git config --system user.name "SkyPane ROM build" \
 && git config --system user.email "rombuild@localhost" \
 && git config --system color.ui false \
 && git config --system advice.detachedHead false

ENV HOME=/home/build \
    USE_CCACHE=1 \
    CCACHE_EXEC=/usr/bin/ccache \
    CCACHE_DIR=/ccache \
    TMPDIR=/tmp

USER 99:100
WORKDIR /src
CMD ["sleep", "infinity"]
