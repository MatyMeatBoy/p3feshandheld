#!/bin/bash
cd /mnt/d/01Claude/p4
timeout ${T:-60} qemu-arm $QARGS ./p3feshandheld/build/p3fes "$@" 2>&1 | head -${N:-80}
