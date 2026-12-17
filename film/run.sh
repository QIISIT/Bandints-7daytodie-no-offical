#!/bin/sh
set -eu
cd "$(dirname "$0")/../textures"
exec sh bg.sh --python "../film/$1.py"
