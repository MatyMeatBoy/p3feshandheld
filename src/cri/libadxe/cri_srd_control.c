/* P4 twin port: src/cri/libadxe/cri_srd_control.c -> src/cri/libadxe/cri_srd_control.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/cri_srd_control.c */
#include "type.h"
extern void func_00558988(s32); /* SRD_SetHistory */
extern s32 func_00510148(s32);
extern s8 DAT_007a08b0[]; /* srd_obj */
extern s8 DAT_007a08b1; /* srd_obj.devtype */
extern s8 DAT_007a08b2; /* srd_obj.stat */
extern void func_00564978(void), func_00564990(void);
extern s32 func_00558c20(s32, s32, s32 *);

typedef struct {
    s8 used, devtype, stat, pad;
    u8 rest[0x2c];
    s32 fd; /* +0x30 */
} SRD;

// FUN_00558758
void FUN_00558758(void) { DAT_007a08b2 = 9; }

extern s32 SRD_GetReadStatusDvd(void);

// FUN_00558768
s32 SRD_GetReadStatusDvd(void) {
    s32 status;
    func_00558988(0x2300);
    status = func_00510148(1);
    func_00558988(0x2301);
    return status;
}

extern s32 func_005587a8(void);

// FUN_005587A8
s32 func_005587a8(void) {
    s32 done;
    SRD *srd = (SRD *)DAT_007a08b0;
    if (srd->stat == 2) {
        func_00564978();
        func_00558988(0x2400);
        if (func_00558c20(srd->fd, 1, &done) < 0) {
            func_00558988(0x2401);
        } else {
            func_00558988(0x2402);
            if (done) {
                func_00564990();
                return 1;
            }
        }
        func_00564990();
    }
    return 0;
}

// FUN_00558848
s32 func_00558848(void) {
    s8 devtype = DAT_007a08b1;
    if (devtype == 1) return SRD_GetReadStatusDvd() * 2;
    if (devtype == 2) return func_005587a8();
    return 0;
}
