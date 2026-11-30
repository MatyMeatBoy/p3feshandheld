/* P4 twin port: src/cri/re4/sfd_mpv_1ac48.c -> src/cri/re4/sfd_mpv_1ac48.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_mpv_1ac48.c */
#include "cri_xpt.h"

typedef struct SFD_TAG *SFD;

extern Sint32 func_0058f058(SFD sfd, Sint32 *out0, Sint32 *out1, Sint32 *out2);
extern Sint32 func_0058f808(SFD sfd, Sint32 p1, Sint32 p2, Sint32 p3, Sint32 *out);
extern void sfmpv_UpdateFlowCnt(SFD sfd);

// FUN_0058EFD8
Sint32 func_0058efd8(SFD sfd)
{
    Sint32 v0, v1, v2, rest;
    Sint32 ret;

    for (;;) {
        ret = func_0058f058(sfd, &v0, &v1, &v2);
        if (ret == 0) {
            ret = func_0058f808(sfd, v0, v1, v2, &rest);
            if (ret == 0 && rest != 0) {
                continue;
            }
        }
        break;
    }
    sfmpv_UpdateFlowCnt(sfd);
    return ret;
}
