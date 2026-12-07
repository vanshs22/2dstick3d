#!/bin/bash
# Copy the working Remotion kit (default /tmp/rk/animated-shorts-kit/code) INTO the repo at experimental/mromi_style/kit/.
# Assets (public/models, public/pbr), node_modules, builds and renders are not copied: kit/setup.sh re-fetches them.
K=${1:-/tmp/rk/animated-shorts-kit/code}; D="$(cd "$(dirname "$0")" && pwd)/kit"
mkdir -p "$D"
rm -rf "$D"; mkdir -p "$D"
tar -C "$K" --exclude=./node_modules --exclude=./out --exclude=./build --exclude=./public/models --exclude=./public/pbr \
  --exclude='*.silent.mp4' --exclude='s[0-9]*.wav' --exclude='s[0-9]*_48.wav' -cf - . | tar -C "$D" -xf -
du -sh "$D"
