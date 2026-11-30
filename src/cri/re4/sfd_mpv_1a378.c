/* P4 twin port: src/cri/re4/sfd_mpv_1a378.c -> src/cri/re4/sfd_mpv_1a378.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_mpv_1a378.c */

typedef unsigned char Uint8;

typedef unsigned int Uint32;

typedef signed int Sint32;

typedef struct SFD_TAG *SFD;

typedef struct {
	void *mpv;
} SFMPV_WORK;

typedef struct {
	Uint8 pad[0x1FC0];
	SFMPV_WORK *mpv_wk;
} SFD_MPV_VIEW;

#define NULL 0
extern Sint32 SFLIB_CheckHn(SFD sfd);
extern Sint32 SFLIB_SetErr(void *sfd, Sint32 code);
extern Sint32 func_00593978(SFD sfd);
extern void func_005793e8(void *mpv, Sint32 p1, Uint32 p2, Uint32 p3, Uint32 p4);

// FUN_0058E6E8
Sint32 SFD_GetNumFrm(SFD sfd, Sint32 *num)
{
	*num = 0;
	if (SFLIB_CheckHn(sfd) != 0) {
		return SFLIB_SetErr(NULL, 0xFF000182);
	}
	*num = func_00593978(sfd);
	return 0;
}

// FUN_0058E758
Sint32 SFD_SetVideoUsrSj(SFD sfd, Sint32 p1, Uint32 p2, Uint32 p3, Uint32 p4)
{
	SFMPV_WORK *wk;

	if (SFLIB_CheckHn(sfd) != 0) {
		return SFLIB_SetErr(NULL, 0xFF000184);
	}
	wk = ((SFD_MPV_VIEW *)sfd)->mpv_wk;
	func_005793e8(wk->mpv, p1, p2, p3, p4);
	return 0;
}
