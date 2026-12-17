#!/bin/sh
set -eu
cd "$(dirname "$0")"
dest=${1:-../packs}
mkdir -p "$dest/HD" "$dest/UHD" "$dest/bin"
cp Materials/*_?.png Wayfinding/Signs_?.png "$dest/HD/"
test "$(find "$dest/HD" -name '*.png' | wc -l)" -eq 37
for program in surfaces bodies signs; do
    g++ -O3 -std=c++17 -DRM_ULTRA=1 -fopenmp -Wall -Wextra "$program.cpp" -o "$dest/bin/$program" $(pkg-config --cflags --libs libpng cairo)
    OMP_NUM_THREADS=${OMP_NUM_THREADS:-6} "$dest/bin/$program" "$dest/UHD" "$dest/UHD"
done
test "$(find "$dest/UHD" -name '*.png' | wc -l)" -eq 37
