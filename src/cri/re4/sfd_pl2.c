/* P4 twin port: src/cri/re4/sfd_pl2.c -> src/cri/re4/sfd_pl2.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_pl2.c */
#include "cri_xpt.h"
#include "sfd.h"

// FUN_005959E0
Sint32 SFD_SetSpeed(SFD sfd, Sint32 speed)
{
	if (SFLIB_CheckHn(sfd) != 0) {
		return SFLIB_SetErr(NULL, 0xFF000144);
	}
	SFTIM_SetSpeed(sfd, speed);
	SFAOAP_SetSpeed(sfd, speed);
	return 0;
}

extern Sint32 SFPL2_Pause(SFD sfd, Sint32 sw);

// FUN_005957D8
Sint32 SFD_Pause(SFD sfd, Sint32 sw)
{
	Sint32 psw;
	Sint32 mode;
	Sint32 ret;

	if (SFLIB_CheckHn(sfd) != 0) {
		return SFLIB_SetErr(NULL, 0xFF000142);
	}
	psw = sfd->pause_sw;
	if (sw == 0) {
		if (psw == 0) {
			return 0;
		}
		mode = 0;
	} else {
		if (psw == 0) {
			mode = 1;
		} else {
			mode = 2;
		}
	}
	sfd->pause_sw = sw;
	ret = SFPL2_Pause(sfd, mode);
	sfd->chg_flg = 1;
	return ret;
}
