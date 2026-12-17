#!/bin/sh
set -eu
cd "$(dirname "$0")"
g++ -O3 -std=c++17 -fopenmp -Wall -Wextra bodies.cpp -o bodies $(pkg-config --cflags --libs libpng cairo)
OMP_NUM_THREADS=${OMP_NUM_THREADS:-8} ./bodies "${1:-Materials}" "${2:-../build/2-RedMile/Gear}"
