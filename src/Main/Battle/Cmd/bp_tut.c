#include "Kernel/Kwln/kwlnTask.h"
#include "Kosaka/k_assert.h"
#include "Main/Battle/Cmd/bp_res.h"
#include "g_flags.h"
#include "Main/Battle/Cmd/bp_tut.h"




/* Recovered battle-misc support prelude */
typedef int (*code)(...);
void func_002510d0(void);
void func_002518b0(s32 mode);
u32 FUN_002519d0(void);
void FUN_00251a20(void);
extern const char sBpTutSourceFile[];

typedef struct BpTutWork
{
    u32 flags;
    u32 phase;
    s32 type;
    u32 step;
    KwlnTask* task;
} BpTutWork;

s32 FUN_0021c8b0(s32 param_1);
u32 func_001114b0(KwlnTask* task);
void func_00111500(KwlnTask* task);
void func_00111530(KwlnTask* task);
void nmMesWindowOpenCurrent(s32 handle);
void nmMesWindowSetCurrentFlag(s32 param_1);
u32 nmMesWindowCloseCurrent(s32 param_1);
void FUN_003c77a0(void);
void func_003c7990(s32 param_1);



/* Recovered battle-misc support prelude */
typedef int (*code)(...);
void bpTutaUpdate(void);
void bpTutaStart(void);
u32 bpTutaIsActive(void);
void bpTutaClose(void);

typedef struct BpTutaWork
{
    u32 flags;
    u32 phase;
    u32 step;
} BpTutaWork;

static BpTutaWork* sBpTutaWork;




/* Recovered battle-misc harvest: 0x00251060-0x00251A20 */
// FUN_00251060


void FUN_00251060(void)



{

  if (gBpTutWork == (u32 *)0x0) {

    K_Assert(sBpTutSourceFile, 0x39);

  }

  if ((~*gBpTutWork & 1) == 0) {

    K_Assert(sBpTutSourceFile, 0x49);

  }

  gBpTutWork = (u32 *)0x0;

  return;

}

// FUN_002510D0
void func_002510d0(void)
{
    BpTutWork* work;
    u32 result;
    u32 value2;
    s16 flags[4];
    u32 value;

    if (gBpTutWork == NULL) {
        K_Assert(sBpTutSourceFile, 0x39);
    }

    work = (BpTutWork*)gBpTutWork;
    if ((~work->flags & 1) == 0) {
        switch (work->phase) {
        case 0:
            if ((FUN_0021c860() == 0) &&
                (func_001114b0(work->task) != 0)) {
                nmMesWindowOpenCurrent(FUN_0021c8b0(0));
                func_00111530(work->task);
                switch (work->type) {
                case 0:
                    FUN_003c7430(0);
                    break;
                case 1:
                    FUN_003c7430(5);
                    break;
                case 2:
                    FUN_003c7430(0xb);
                    break;
                case 3:
                    FUN_003c7430(0x10);
                    break;
                }
                switch (work->type) {
                case 0:
                    FUN_003c74e0(1);
                    break;
                case 1:
                    FUN_003c74e0(6);
                    break;
                case 2:
                    FUN_003c74e0(0xc);
                    break;
                case 3:
                    FUN_003c74e0(0x11);
                    break;
                }
                nmMesWindowSetCurrentFlag(0);
                work->step = 0;
                work->phase = 1;
            }
            break;

        case 1:
            switch (work->step) {
            case 0:
                func_003c7990(1);
                if (nmMesWindowCurrentOpenState() == 0) {
                    switch (nmMesWindowCurrentAnimFlag()) {
                    case 0:
                        nmMesWindowCloseCurrent(1);
                        switch (work->type) {
                        case 0:
                        case 2:
                        case 3:
                            switch (work->type) {
                            case 0:
                                FUN_003c7430(2);
                                break;
                            case 2:
                                FUN_003c7430(0xd);
                                break;
                            case 3:
                                FUN_003c7430(0x12);
                                break;
                            }
                            switch (work->type) {
                            case 0:
                                FUN_003c74e0(3);
                                break;
                            case 2:
                                FUN_003c74e0(0xe);
                                break;
                            case 3:
                                FUN_003c74e0(0x13);
                                break;
                            }
                            nmMesWindowSetCurrentFlag(0);
                            work->step = 1;
                            break;
                        case 1:
                            FUN_003c7430(7);
                            work->step = 3;
                            break;
                        }
                        break;

                    case 1:
                        nmMesWindowCloseCurrent(1);
                        switch (work->type) {
                        case 0:
                            FUN_003c7430(4);
                            break;
                        case 1:
                            FUN_003c7430(10);
                            break;
                        case 2:
                            FUN_003c7430(0xf);
                            break;
                        case 3:
                            FUN_003c7430(0x14);
                            break;
                        }
                        work->step = 2;
                        break;
                    }
                }
                break;

            case 1:
                func_003c7990(1);
                if (nmMesWindowCurrentOpenState() == 0) {
                    switch (nmMesWindowCurrentAnimFlag()) {
                    case 1:
                        nmMesWindowCloseCurrent(1);
                        switch (work->type) {
                        case 0:
                        case 2:
                        case 3:
                            switch (work->type) {
                            case 0:
                                FUN_003c7430(2);
                                break;
                            case 2:
                                FUN_003c7430(0xd);
                                break;
                            case 3:
                                FUN_003c7430(0x12);
                                break;
                            }
                            switch (work->type) {
                            case 0:
                                FUN_003c74e0(3);
                                break;
                            case 2:
                                FUN_003c74e0(0xe);
                                break;
                            case 3:
                                FUN_003c74e0(0x13);
                                break;
                            }
                            nmMesWindowSetCurrentFlag(0);
                            work->step = 1;
                            break;
                        case 1:
                            FUN_003c7430(7);
                            work->step = 3;
                            break;
                        }
                        break;

                    case 0:
                        nmMesWindowCloseCurrent(1);
                        switch (work->type) {
                        case 0:
                            FUN_003c7430(4);
                            break;
                        case 1:
                            FUN_003c7430(10);
                            break;
                        case 2:
                            FUN_003c7430(0xf);
                            break;
                        case 3:
                            FUN_003c7430(0x14);
                            break;
                        }
                        work->step = 2;
                        break;
                    }
                }
                break;


            case 2:
                func_003c7990(1);
                if (nmMesWindowCurrentOpenState() == 0) {
                    nmMesWindowCloseCurrent(1);
                    func_00111500(work->task);
                    work->step = 7;
                }
                break;

            case 3:
                func_003c7990(1);
                if (nmMesWindowCurrentOpenState() == 0) {
                    nmMesWindowCloseCurrent(1);
                    func_00111500(work->task);
                    FUN_003c77a0();
                    work->step = 4;
                }
                break;

            case 4:
                result = kwlnTaskExists(work->task);
                if (result == 0) {
                    func_003c94e0(FUN_0021c8b0(1));
                    func_003c9790(0);
                    work->step = 5;
                }
                break;

            case 5:
                func_003c7990(1);
                if (nmMesWindowCurrentOpenState() == 0) {
                    nmMesWindowCloseCurrent(1);
                    FUN_003c77a0();
                    nmMesWindowOpenCurrent(FUN_0021c8b0(0));
                    FUN_003c7430(8);
                    FUN_003c74e0(9);
                    nmMesWindowSetCurrentFlag(0);
                    flags[0] = 4;
                    flags[1] = 4;
                    flags[2] = 2;
                    flags[3] = 0;
                    work->task = (KwlnTask*)func_00110f80(0, *(s64*)flags);
                    work->step = 6;
                }
                break;

            case 6:
                if (func_001114b0(work->task) != 0) {
                    func_00111530(work->task);
                    work->step = 1;
                }
                break;

            case 7:
                if (kwlnTaskExists(work->task) == 0) {
                    FUN_00251a20();
                    work->flags &= ~1;
                }
                break;
            }
            break;
        }
    }
}

// FUN_002518B0


void func_002518b0(s32 mode)
{
    BpTutWork* work;
    s16 flags[4];

    if (gBpTutWork == NULL) {
        K_Assert(sBpTutSourceFile, 0x39);
    }
    work = (BpTutWork*)gBpTutWork;
    switch (mode) {
    case 0:
        datSetFlag(0x1307, 1);
        break;
    case 1:
        datSetFlag(0x1308, 1);
        break;
    case 2:
        datSetFlag(0x1309, 1);
        break;
    case 3:
        datSetFlag(0x130a, 1);
        break;
    }
    func_0021c7f0();
    flags[0] = 4;
    flags[1] = 4;
    flags[2] = 2;
    flags[3] = 0;
    work->task = (KwlnTask*)func_00110f80(0, *(s64*)flags);
    work->phase = 0;
    work->flags |= 1;
    work->type = mode;
}

// FUN_002519D0


u32 FUN_002519d0(void)



{

  if (gBpTutWork == (u32 *)0x0) {
    K_Assert(sBpTutSourceFile,0x39);

  }

  return *gBpTutWork & 1;

}

// FUN_00251A20


void FUN_00251a20(void)



{

  if (gBpTutWork == 0) {
    K_Assert(sBpTutSourceFile,0x39);

  }

  FUN_003c77a0();

  bpRes0021c930();

  return;

}




// FUN_00251a70
void bpTutaInit(BpTutaWork* work)
{
    work->flags = 0;
    sBpTutaWork = work;
}

/* Recovered battle-misc harvest: 0x00251A80-0x00251ED0 */
