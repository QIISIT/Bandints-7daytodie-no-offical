#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p ../docs/images
for theme in dark light; do
  if [ "$theme" = dark ];then ink="#f3e7ce";red="#fc5c42";else ink="#24201c";red="#c52a13";fi
  sed -e "s/INK/$ink/g;s/RED/$red/g" logo.svg.in > ../docs/images/logo-$theme.svg
done
