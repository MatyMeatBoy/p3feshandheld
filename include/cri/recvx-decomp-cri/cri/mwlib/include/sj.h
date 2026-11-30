#ifndef _SJ_H_INCLUDED
#define _SJ_H_INCLUDED

#include "cri_xpt.h"

typedef struct _UUID
{
    Uint32 Data1;
    Uint16 Data2;
    Uint16 Data3;
    Uint8 Data4[8];
} UUID;

typedef struct
{
    Sint8 *data;
    Sint32 len;
} SJCK;

typedef struct
{
    struct _sj_vtbl *vtbl;
} SJ_OBJ;

typedef SJ_OBJ *SJ;

typedef struct _sj_vtbl
{
    void(*QueryInterface)();
    void(*AddRef)();
    void(*Release)();
    void(*Destroy)(SJ sj);
    UUID *(*GetUuid)(SJ sj);
    void(*Reset)(SJ sj);
    void(*GetChunk)(SJ sj, Sint32 id, Sint32 nbyte, SJCK *ck);
    void(*UngetChunk)(SJ sj, Sint32 id, SJCK *ck);
    void(*PutChunk)(SJ sj, Sint32 id, SJCK *ck);
    Sint32(*GetNumData)(SJ sj, Sint32 id);
    Sint32(*IsGetChunk)(SJ sj, Sint32 id, Sint32 nbyte, Sint32 *rbyte);
    void(*EntryErrFunc)(SJ sj, void(*func)(void *obj, Sint32 ecode), void *obj);
} SJ_IF;

typedef SJ_IF *SJIF;

#define SJ_Destroy(sj) (*(sj)->vtbl->Destroy)(sj)

void SJRBF_Init(void);
void SJRBF_Finish(void);
SJ SJRBF_Create(Sint8 *buf, Sint32 bsize, Sint32 xsize);
void SJMEM_Init(void);
void SJMEM_Finish(void);
SJ SJMEM_Create(Sint8 *data, Sint32 bsize);
void SJUNI_Init(void);
void SJUNI_Finish(void);
SJ SJUNI_Create(Sint32 mode, Sint8 *work, Sint32 wksize);
Sint32 SJUNI_GetNumChunk(SJ sj, Sint32 id);
Sint32 SJUNI_GetNumChainPool(SJ sj);
#endif
