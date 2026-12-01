#!/bin/bash
cd /mnt/d/01Claude/p4
export P3_WINDOWED=1 LIBGL_ALWAYS_SOFTWARE=1
export P3_DUMP_FRAME=${P3_DUMP_FRAME:-120}
LD=/usr/arm-linux-gnueabihf
[ -e /lib/ld-linux-armhf.so.3 ] && LD=/
timeout -s KILL ${T:-60} qemu-arm -L $LD -E LD_LIBRARY_PATH=/usr/lib/arm-linux-gnueabihf:/usr/arm-linux-gnueabihf/lib $QARGS ./p3feshandheld/build/p3fes "$@" 2>&1 | head -${N:-120}
