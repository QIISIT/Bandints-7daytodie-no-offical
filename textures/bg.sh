#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd -P)"
mkdir -p "$root/../bhome" "$root/../bhome/cache" "$root/../bhome/config"
export HOME="$root/../bhome" XDG_CACHE_HOME="$root/../bhome/cache" XDG_CONFIG_HOME="$root/../bhome/config" BLENDER_USER_CONFIG="$root/../bhome/config"
export ALSOFT_DRIVERS=null SDL_AUDIODRIVER=dummy PYTHONDONTWRITEBYTECODE=1
blender -noaudio --background --factory-startup --disable-autoexec --python-exit-code 3 "$@"
