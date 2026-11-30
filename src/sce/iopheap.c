#include "mw_harvest_compat.h"
#include "include_asm.h"
#include "sce/sifdev.h"
#include "sce/sifrpc.h"

/* auto-extern (generated) */
u32 func_0050b710(u32 param_1);
extern int FUN_00507230(u32, u32, u32, u32, u32, u32, u32, u32);
extern int DAT_0077f558;
extern u32 DAT_00969d40;
extern u32 DAT_00969d80;
extern u32 DAT_00969d84;
extern u32 DAT_00969d88;
#pragma alias DAT_0077f558_abs DAT_0077f558
#pragma alias DAT_00969d40_abs DAT_00969d40
#pragma alias DAT_00969d80_abs DAT_00969d80
#pragma alias DAT_00969d84_abs DAT_00969d84
#pragma alias DAT_00969d88_abs DAT_00969d88
extern u8 DAT_0077f558_abs[];
extern u8 DAT_00969d40_abs[];
extern u8 DAT_00969d80_abs[];
extern u8 DAT_00969d84_abs[];
extern u8 DAT_00969d88_abs[];

typedef union SifIopHeapValue
{
    int result;
    int size;
    void* address;
} SifIopHeapValue_t;

typedef struct SifIopHeapLoadRequest
{
    void* address;
    char path[252];
} SifIopHeapLoadRequest_t;

static SifRpcClientData_t sIopHeapClient;

static int sif_copy_path(char* destination, const char* source, int capacity)
{
    int length;

    length = 0;
    if (source != 0)
    {
        while (length + 1 < capacity && source[length] != '\0')
        {
            destination[length] = source[length];
            length++;
        }
    }
    destination[length] = '\0';
    return length;
}
// FUN_0050B598 NONMATCHING
#ifdef NON_MATCHING
int sceSifInitIopHeap(void)
{
    int result;

    sceSifInitRpc(0);
    do
    {
        result = sceSifBindRpc(&sIopHeapClient, 0x80000003, 0);
    }
    while (result >= 0 && sIopHeapClient.server == 0);
    return result < 0 ? -1 : 0;
}
#else
int sceSifInitIopHeap(void);
INCLUDE_ASM("sce/iopheap", sceSifInitIopHeap);
#endif
// FUN_0050b620 NONMATCHING
#ifdef NON_MATCHING
u32 FUN_0050b620(u32 param_1)
{
    int result;

    if (*(int*)DAT_0077f558_abs >= 0)
    {
        *(u32*)DAT_00969d80_abs = param_1;
        result = FUN_00507230(0x969d00, 1, 0, 0x969d80, 4, 0x969d40, 4, 0);
        if (result >= 0)
        {
            return *(u32*)DAT_00969d40_abs;
        }
    }
    return 0;
}
#else
u32 FUN_0050b620(u32 param_1);
INCLUDE_ASM("sce/iopheap", FUN_0050b620);
#endif
// FUN_0050B690 NONMATCHING
#ifdef NON_MATCHING
u32 func_0050b690(u32 param_1,u32 param_2,u32 param_3)
{
  u32 uVar1;
  int lVar2;
  
  uVar1 = 0;
  if (-1 < DAT_0077f558) {
    DAT_00969d80 = param_2;
    DAT_00969d84 = param_1;
    DAT_00969d88 = param_3;
    lVar2 = FUN_00507230(0x969d00,4,0,0x969d80,0xc,0x969d40,4,0);
    uVar1 = DAT_00969d40;
    if (lVar2 < 0) {
      uVar1 = 0;
    }
  }
  return uVar1;
}
#else
u32 func_0050b690(u32 param_1,u32 param_2,u32 param_3);
INCLUDE_ASM("sce/iopheap", func_0050b690);
#endif
// FUN_0050B710 NONMATCHING
#ifdef NON_MATCHING
u32 func_0050b710(param_1)
u32 param_1;
{
    u32 result;
    long call_result;

    if (DAT_0077f558 < 0)
    {
        result = 0;
    }
    else
    {
        DAT_00969d80 = param_1;
        call_result = FUN_00507230(0x969d00, 2, 0, 0x969d80, 4, 0x969d40, 4, 0);
        result = DAT_00969d40;
        if (call_result < 0)
        {
            result = 0xffffffff;
        }
    }
    return result;
}
#else
u32 func_0050b710();
INCLUDE_ASM("sce/iopheap", func_0050b710);
#endif
#pragma push
#pragma schedule on
// FUN_0050B788
int FUN_0050b788(void* address)
{
  return func_0050b710((u32)address);
}
#pragma pop
// FUN_0050B7A8 NONMATCHING
#ifdef NON_MATCHING
int sceSifLoadIopHeap(const char* path, void* address)
{
    SifIopHeapLoadRequest_t request;
    int request_size;

    if (sceSifInitIopHeap() < 0)
    {
        return -1;
    }
    request.address = address;
    request_size = sif_copy_path(request.path, path, sizeof(request.path));
    if (sceSifCallRpc(&sIopHeapClient, 3, 0, &request, request_size + 5, &request, 4, 0, 0) < 0)
    {
        return -1;
    }
    return *(int*)&request;
}
#else
int sceSifLoadIopHeap(const char* path, void* address);
INCLUDE_ASM("sce/iopheap", sceSifLoadIopHeap);
#endif

// FUN_0050B898 NONMATCHING
#ifdef NON_MATCHING
u32 FUN_0050b898(void)
{
  u32 uVar1;
  int lVar2;
  
  if (DAT_0077f558 < 0) {
    uVar1 = 0;
  }
  else {
    lVar2 = FUN_00507230(0x969d00,5,0,0,0,0x969d40,4,0);
    uVar1 = DAT_00969d40;
    if (lVar2 < 0) {
      uVar1 = 0xffffffff;
    }
  }
  return uVar1;
}
#else
u32 FUN_0050b898(void);
INCLUDE_ASM("sce/iopheap", FUN_0050b898);
#endif
// FUN_0050B908 NONMATCHING
#ifdef NON_MATCHING
u32 FUN_0050b908(void)

{
  u32 uVar1;
  int lVar2;
  
  if (DAT_0077f558 < 0) {
    uVar1 = 0;
  }
  else {
    lVar2 = FUN_00507230(0x969d00,6,0,0,0,0x969d40,4,0);
    uVar1 = DAT_00969d40;
    if (lVar2 < 0) {
      uVar1 = 0xffffffff;
    }
  }
  return uVar1;
}
#else
u32 FUN_0050b908(void);
INCLUDE_ASM("sce/iopheap", FUN_0050b908);
#endif
// FUN_0050B978 NONMATCHING
#ifdef NON_MATCHING
u32 FUN_0050b978(void)

{
  u32 uVar1;
  int lVar2;
  
  if (DAT_0077f558 < 0) {
    uVar1 = 0;
  }
  else {
    lVar2 = FUN_00507230(0x969d00,7,0,0,0,0x969d40,4,0);
    uVar1 = DAT_00969d40;
    if (lVar2 < 0) {
      uVar1 = 0xffffffff;
    }
  }
  return uVar1;
}
#else
u32 FUN_0050b978(void);
INCLUDE_ASM("sce/iopheap", FUN_0050b978);
#endif
// FUN_0050B9E8 NONMATCHING
#ifdef NON_MATCHING
u32 FUN_0050b9e8(u32 param_1)

{
  u32 uVar1;
  int lVar2;

  if (*(int*)DAT_0077f558_abs < 0) {
    uVar1 = 0;
  }
  else {
    *(u32*)DAT_00969d80_abs = param_1;
    lVar2 = FUN_00507230(0x969d00,8,0,0x969d80,4,0x969d40,4,0);
    uVar1 = *(u32*)DAT_00969d40_abs;
    if (lVar2 < 0) {
      uVar1 = 0xffffffff;
    }
  }
  return uVar1;
}
#else
u32 FUN_0050b9e8(u32 param_1);
INCLUDE_ASM("sce/iopheap", FUN_0050b9e8);
#endif
// FUN_0050BA68 NONMATCHING
#ifdef NON_MATCHING
u32 FUN_0050ba68(u32 param_1)

{
  u32 uVar1;
  int lVar2;

  if (*(int*)DAT_0077f558_abs < 0) {
    uVar1 = 0;
  }
  else {
    *(u32*)DAT_00969d80_abs = param_1;
    lVar2 = FUN_00507230(0x969d00,9,0,0x969d80,4,0x969d40,4,0);
    uVar1 = *(u32*)DAT_00969d40_abs;
    if (lVar2 < 0) {
      uVar1 = 0xffffffff;
    }
  }
  return uVar1;
}
#else
u32 FUN_0050ba68(u32 param_1);
INCLUDE_ASM("sce/iopheap", FUN_0050ba68);
#endif
