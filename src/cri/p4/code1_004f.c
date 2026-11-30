/* P4 twin port: src/promoted/code1_004f.c -> src/cri/p4/code1_004f.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/p4/code1_004f.c */
#include "include_asm.h"
#include "type.h"
extern void cvFsExecServer(void);
extern void func_00595b30(void);

typedef void (*Code1Callback)(void *);

typedef struct {
    Code1Callback callback;
    void *arg;
} Code1CallbackRec;

extern Code1CallbackRec DAT_00997038[];
extern Code1CallbackRec DAT_00997040[];
extern Code1CallbackRec DAT_0099a0c0[];
extern void func_0056dde0(void);
extern void SFHDS_Init(void);

// FUN_005414E0
void func_005414e0(void) {
    Code1CallbackRec *rec;
    rec = DAT_00997038;
    if (rec->callback != NULL) {
        rec->callback(rec->arg);
    }
}

// FUN_00541510
void func_00541510(void) {
    Code1CallbackRec *rec;
    rec = DAT_00997040;
    if (rec->callback != NULL) {
        rec->callback(rec->arg);
    }
}

// FUN_005656C0
void func_005656c0(void) {
    Code1CallbackRec *rec;
    rec = DAT_0099a0c0;
    if (rec->callback != NULL) {
        rec->callback(rec->arg);
    }
}

// FUN_00565888
void func_00565888(void) {
    cvFsExecServer();
    func_0056dde0();
}

// FUN_0058C0B8
void func_0058c0b8(void) {
    func_00595b30();
    SFHDS_Init();
}
