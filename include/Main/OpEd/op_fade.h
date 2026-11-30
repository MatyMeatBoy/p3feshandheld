#ifndef OP_FADE_H
#define OP_FADE_H

#include "Utils.h"
#include "rw/rwplcore.h"
#include "Main/Battle/Result/brp_param.h"

typedef enum
{
    OPFADE_STATE_START,
    OPFADE_STATE_IN,
    OPFADE_STATE_OUT
} OpFadeState;

// 276 bytes
typedef struct OpFadeWork
{
    u32 flags;                // 0x00
    s32 state;                // 0x04. See enum 'OpFadeState'
    u32 duration;             // 0x08
    u32 timer;                // 0x0c
    RwIm2DVertex vertices[4]; // 0x10
    RwRGBA color;             // 0x110
} OpFadeWork;

/* The opening fade's work: op_wait.c's init stores it, op_fade.c's functions work on it. */
extern OpFadeWork* gOpFadeWork;             // 007ce3bc

// 0x4510 bytes. Scene-fade work blob allocated by func_00275440.
typedef struct OpFadeSceneWork
{
    u8 reserved00[0x210]; // 0x0000
    u8 block210[0x50];    // 0x0210
    u8 block260[0x620];   // 0x0260
    u8 block880[0x10];    // 0x0880
    BrpParamWork brpParam; // 0x0890. Battle-result parameter panel work (func_00276d10 initialises it)
    u32 visible;          // 0x4500
    u32 streamHandle;     // 0x4504
    u32 messageTask;      // 0x4508
    u32 reserved450c;     // 0x450c
} OpFadeSceneWork;

typedef char OpFadeSceneWork_size_must_be_0x4510[
    sizeof(OpFadeSceneWork) == 0x4510 ? 1 : -1];

void opFadeStart(u32 duration);
void opFadeSetColor(const RwRGBA* color);
void opFadeIn();
void opFadeOut();

#endif