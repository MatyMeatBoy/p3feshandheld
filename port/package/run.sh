#!/bin/sh
# P3FES Handheld RC1 (tentative). Put the disc image next to this script:
#   P3FES.iso  (USA SLUS-21621, or the Spanish-patched TraduSquare v1.1b image)
cd "$(dirname "$0")"
ISO=$(ls *.iso 2>/dev/null | head -n 1)
[ -n "$ISO" ] || { echo "No .iso found" > p3fes.log; exit 1; }
./p3fes --iso "$ISO" > p3fes.log 2>&1
