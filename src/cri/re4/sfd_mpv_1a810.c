/* P4 twin port: src/cri/re4/sfd_mpv_1a810.c -> src/cri/re4/sfd_mpv_1a810.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfd_mpv_1a810.c */

typedef unsigned char Uint8;

typedef signed int Sint32;

typedef struct SFD_TAG *SFD;

typedef struct {
	void *mpv;
	Uint8 pad04[0x74 - 0x04];
	Sint32 picstat;
	Sint32 dlmmask;
} SFMPV_WORK;

typedef struct {
	Uint8 pad[0x1FC0];
	SFMPV_WORK *mpv_wk;
} SFD_MPV_VIEW;

typedef struct {
	Uint8 *data;
	Sint32 len;
} SJCK;

#define NULL 0
extern Sint32 SFSET_GetCond(SFD sfd, Sint32 id);
extern Sint32 MPV_DecodePicAtr(void *mpv, SJCK *ck, Sint32 *used);

// FUN_0058EB80
void sfmpv_DecUsrHdr(SFD sfd)
{
	SFMPV_WORK *wk = ((SFD_MPV_VIEW *)sfd)->mpv_wk;
	void *mpv = wk->mpv;
	SJCK ck;
	Sint32 used;

	ck.data = (Uint8 *)SFSET_GetCond(sfd, 0x5D);
	ck.len = SFSET_GetCond(sfd, 0x5E);
	if (ck.data == NULL || ck.len == 0) {
		return;
	}
	if (wk->dlmmask != 0xC0) {
		return;
	}
	if (MPV_DecodePicAtr(mpv, &ck, &used) != 0) {
		return;
	}
	wk->picstat = 2;
	wk->dlmmask = 0xC8;
}
