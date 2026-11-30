#ifndef P3FES_RTFS_ABI_H
#define P3FES_RTFS_ABI_H

#include "rw/rwplcore.h"

typedef struct RtFileSystem RtFileSystem;

/* RtFSManagerOpen, Register and SetDefaultFileSystem, respectively.
 * See the public signatures in rw/ps2/rtfsyst.h. */
RwBool FUN_004bfbb0(RwInt32 maxFileSystems);
RwBool FUN_004bfc80(RtFileSystem* fileSystem);
void FUN_004c0230(RtFileSystem* fileSystem);
RtFileSystem* FUN_004c0fd0(s32 maxOpenFiles, u8* buffer, s32 bufferSize,
                           char* device, char* name);

/* SDK file writer; see rw/ps2/rtfsyst.h for vendor units. */
u32 RwFwrite(const void* data, u32 size, u32 count, void* file);

#endif
