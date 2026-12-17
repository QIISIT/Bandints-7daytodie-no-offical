#!/bin/sh
set -eu
cd "$(dirname "$0")"
g++ -O3 -std=c++17 -fopenmp -Wall -Wextra signs.cpp -o signs $(pkg-config --cflags --libs libpng cairo)
OMP_NUM_THREADS=${OMP_NUM_THREADS:-8} ./signs "${1:-Wayfinding}" "${2:-../build/2-RedMile/Forts}"
