#ifndef H_SFD_ASYNC_H
#define H_SFD_ASYNC_H

#include "type.h"

struct HSfdAsyncEntry;
typedef struct RwStream RwStream;

/* Queues an async load. Retail callers pass 12 arguments: eight in registers and four in stack slots; the
 * source file name and the line number are the last two (the callee reads neither). */
struct HSfdAsyncEntry* func_0010c1a0(s32 kind, const char* name, const char* path,
                                     s32 requestFlags, void* source, void* buffer,
                                     s32 byteCount, const char* cacheName,
                                     void* result2, void* result3,
                                     const char* file, s32 line);
void* func_0010c3a0(struct HSfdAsyncEntry* entry, u32* wasReady, RwStream** sourceStream);

#endif
