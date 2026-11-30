/* P4 twin port: src/cri/re4/sfh_main.c -> src/cri/re4/sfh_main.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/sfh_main.c */
#include "cri_xpt.h"
#include "sfh.h"
#define SFH_STAT_INVALID (-1)
#define SFH_STAT_FREE 0
#define SFH_STAT_CREATED 1
#define SFH_HDR_ELEM_OFS 0x180
#define SFH_HDR_ELEM_NUM 26
#define SFH_ELEM_SIZE 0x40
#define SFH_STM_AUD 0xC0
#define SFH_STM_VID 0xE0
#define SFH_STM_PRV 0xBD
#define SFH_VER_107 107
#define SFH_VER_110 110
#define SFH_VER_210 210

typedef struct SFH_OBJ {
	Sint32 stat;
	Uint8 *hdr;
	Sint32 size;
	Sint32 ver;
} SFH_OBJ;

typedef struct {
	Uint8 pad0[0x18];
	Uint8 id;
	Uint8 codec;
	Uint8 aud_layer;    /* video: bitrate (Sint16, big endian) */
	Uint8 aud_chnum;
	Uint8 aud_smphz[4]; /* video: picsz[3], picrate */
	Uint8 ftr_flag;
	Uint8 ftr_coltype;
	Uint8 ftr_pictype;
	Uint8 ftr_fixflg;
	Uint8 ftr_expand;
	Uint8 ftr_gopn;
	Uint8 ftr_gopm;
	Uint8 ftr_fxtype;
	Uint8 pad28[0x18];
} SFH_ELEM;

#define SFH_ELEM_PICRATE(e) ((e)->aud_smphz[3])

typedef struct {
	Sint32 num;
	Sint32 used;
	SFH_OBJ *hn;
} SFH_OBJINF;

extern Sint32 getPicRate(Uint32 code);

// FUN_0059E670
Sint32 getPicRate(Uint32 code)
{
	switch (code) {
	case 1:
		return 23976;
	case 2:
		return 24000;
	case 3:
		return 25000;
	case 4:
		return 29970;
	case 5:
		return 30000;
	case 6:
		return 50000;
	case 7:
		return 59940;
	case 8:
		return 60000;
	default:
		return 0;
	}
}


extern Bool sfh_IsVerOk(SFH sfh);

extern Bool sfh_IsAnlyOk(SFH sfh);

extern SFH_ELEM *sfh_SearchElem(Uint8 *hdr, Uint32 id);

extern SFH_ELEM *sfh_GetElem(SFH sfh, Uint32 id);

// FUN_0059DE68
SFH_ELEM *sfh_GetElem(SFH sfh, Uint32 id)
{
	Uint8 *hdr = sfh->hdr;

	if (!sfh_IsAnlyOk(sfh)) {
		return NULL;
	}
	return sfh_SearchElem(hdr, id);
}

extern Uint32 sfh_GetStmType(Uint32 id);

// FUN_0059E6E0
Bool sfh_IsEffFtrAud(Uint32 id, SFH_ELEM *elem)
{
	Uint32 flg;

	if (sfh_GetStmType(id) != SFH_STM_AUD) {
		return FALSE;
	}
	flg = elem->ftr_flag;
	if (flg > 1) {
		return FALSE;
	} else if (flg == 0) {
		return FALSE;
	}
	return TRUE;
}

extern Bool sfh_IsEffFtrVid(Uint32 id, SFH_ELEM *elem);

// FUN_0059E720
Bool sfh_IsEffFtrVid(Uint32 id, SFH_ELEM *elem)
{
	Uint32 flg;

	if (sfh_GetStmType(id) != SFH_STM_VID) {
		return FALSE;
	}
	flg = elem->ftr_flag;
	if (flg > 1) {
		return FALSE;
	} else if (flg == 0) {
		return FALSE;
	}
	return TRUE;
}

// FUN_0059E5E0
Bool SFH_AnlyFtrFxType(SFH sfh, Uint8 id, Sint32 *val)
{
	SFH_ELEM *elem;

	*val = -1;
	elem = sfh_GetElem(sfh, id);
	if (elem == NULL) {
		return FALSE;
	}
	if (!sfh_IsEffFtrVid(id, elem)) {
		return FALSE;
	}
	if (sfh->ver < SFH_VER_210) {
		return FALSE;
	}
	*val = elem->ftr_fxtype;
	return TRUE;
}

// FUN_0059E558
Bool SFH_AnlyFtrGopM(SFH sfh, Uint8 id, Sint32 *val)
{
	SFH_ELEM *elem;

	*val = -1;
	elem = sfh_GetElem(sfh, id);
	if (elem == NULL) {
		return FALSE;
	}
	if (!sfh_IsEffFtrVid(id, elem)) {
		return FALSE;
	}
	*val = elem->ftr_gopm;
	if (*val > 0x3F) {
		*val = -1;
	}
	return TRUE;
}

// FUN_0059E4D0
Bool SFH_AnlyFtrGopN(SFH sfh, Uint8 id, Sint32 *val)
{
	SFH_ELEM *elem;

	*val = -1;
	elem = sfh_GetElem(sfh, id);
	if (elem == NULL) {
		return FALSE;
	}
	if (!sfh_IsEffFtrVid(id, elem)) {
		return FALSE;
	}
	*val = elem->ftr_gopn;
	if (*val > 0x3F) {
		*val = -1;
	}
	return TRUE;
}

// FUN_0059E460
Bool SFH_AnlyFtrExpand(SFH sfh, Uint8 id, Sint32 *val)
{
	SFH_ELEM *elem;

	*val = 0;
	elem = sfh_GetElem(sfh, id);
	if (elem == NULL) {
		return FALSE;
	}
	if (!sfh_IsEffFtrVid(id, elem)) {
		return FALSE;
	}
	*val = elem->ftr_expand;
	return TRUE;
}

// FUN_0059E3E8
Bool SFH_AnlyFtrShcFixFlg(SFH sfh, Uint8 id, Sint32 *val)
{
	SFH_ELEM *elem;

	*val = 0;
	elem = sfh_GetElem(sfh, id);
	if (elem == NULL) {
		return FALSE;
	}
	if (!sfh_IsEffFtrVid(id, elem)) {
		return FALSE;
	}
	*val = (elem->ftr_fixflg & 0x10) >> 4;
	return TRUE;
}

// FUN_0059E378
Bool SFH_AnlyFtrFixFlg(SFH sfh, Uint8 id, Sint32 *val)
{
	SFH_ELEM *elem;

	*val = 0;
	elem = sfh_GetElem(sfh, id);
	if (elem == NULL) {
		return FALSE;
	}
	if (!sfh_IsEffFtrVid(id, elem)) {
		return FALSE;
	}
	*val = elem->ftr_fixflg & 1;
	return TRUE;
}

// FUN_0059E308
Bool SFH_AnlyFtrPicType(SFH sfh, Uint8 id, Sint32 *val)
{
	SFH_ELEM *elem;

	*val = -1;
	elem = sfh_GetElem(sfh, id);
	if (elem == NULL) {
		return FALSE;
	}
	if (!sfh_IsEffFtrVid(id, elem)) {
		return FALSE;
	}
	*val = elem->ftr_pictype;
	return TRUE;
}

// FUN_0059E298
Bool SFH_AnlyFtrColType(SFH sfh, Uint8 id, Sint32 *val)
{
	SFH_ELEM *elem;

	*val = -1;
	elem = sfh_GetElem(sfh, id);
	if (elem == NULL) {
		return FALSE;
	}
	if (!sfh_IsEffFtrVid(id, elem)) {
		return FALSE;
	}
	*val = elem->ftr_coltype;
	return TRUE;
}

// FUN_0059E228
Bool SFH_AnlyElemPicRate(SFH sfh, Uint8 id, Sint32 *val)
{
	SFH_ELEM *elem;

	*val = 0;
	elem = sfh_GetElem(sfh, id);
	if (elem == NULL) {
		return FALSE;
	}
	if (sfh_GetStmType(id) != SFH_STM_VID) {
		return FALSE;
	}
	*val = getPicRate(SFH_ELEM_PICRATE(elem));
	return TRUE;
}

// FUN_0059E090
Bool SFH_AnlyElemCodecVid(SFH sfh, Uint8 id, Sint32 *val)
{
	SFH_ELEM *elem;

	*val = -1;
	elem = sfh_GetElem(sfh, id);
	if (elem == NULL) {
		return FALSE;
	}
	if (sfh_GetStmType(id) != SFH_STM_VID) {
		return FALSE;
	}
	*val = elem->codec;
	return TRUE;
}

// FUN_0059DFB0
Bool SFH_AnlyElemChNum(SFH sfh, Uint8 id, Sint32 *val)
{
	SFH_ELEM *elem;

	*val = 0;
	elem = sfh_GetElem(sfh, id);
	if (elem == NULL) {
		return FALSE;
	}
	if (sfh_GetStmType(id) != SFH_STM_AUD) {
		return FALSE;
	}
	*val = elem->aud_chnum;
	return TRUE;
}

// FUN_0059DF30
Bool SFH_AnlyElemLayer(SFH sfh, Uint8 id, Sint32 *val)
{
	SFH_ELEM *elem;

	*val = 0;
	elem = sfh_GetElem(sfh, id);
	if (elem == NULL) {
		return FALSE;
	}
	if (sfh_GetStmType(id) != SFH_STM_AUD) {
		return FALSE;
	}
	if (elem->codec != 1) {
		return FALSE;
	}
	*val = elem->aud_layer;
	return TRUE;
}

// FUN_0059DEC0
Bool SFH_AnlyElemCodecAud(SFH sfh, Uint8 id, Sint32 *val)
{
	SFH_ELEM *elem;

	*val = -1;
	elem = sfh_GetElem(sfh, id);
	if (elem == NULL) {
		return FALSE;
	}
	if (sfh_GetStmType(id) != SFH_STM_AUD) {
		return FALSE;
	}
	*val = elem->codec;
	return TRUE;
}

// FUN_0059D410
Bool SFH_IsEffFtrInf(SFH sfh, Uint8 id, Sint32 *flag)
{
	SFH_ELEM *elem;
	Sint32 ver = sfh->ver; /* a local copy: the inlined sfh_IsVerOk reloads sfh->ver */
	Uint32 sid;

	if (ver < SFH_VER_110) {
		return FALSE;
	}
	sid = id; /* one zero-extension (r0) shared by the switch, the search and the type check */
	switch (sfh_GetStmType(sid)) {
	case SFH_STM_AUD:
		elem = sfh_GetElem(sfh, sid);
		if (elem == NULL) {
			return FALSE;
		}
		*flag = sfh_IsEffFtrAud(sid, elem);
		break;
	case SFH_STM_VID:
		elem = sfh_GetElem(sfh, sid);
		if (elem == NULL) {
			return FALSE;
		}
		*flag = sfh_IsEffFtrVid(sid, elem);
		break;
	default:
		return FALSE;
	}
	return TRUE;
}

// FUN_0059D3A0
Bool SFH_IsExistStmId(SFH sfh, Uint8 id, Sint32 *flag)
{
	Uint8 *hdr;

	*flag = 0;
	hdr = sfh->hdr;
	if (!sfh_IsAnlyOk(sfh)) {
		return FALSE;
	}
	if (sfh_SearchElem(hdr, id) != NULL) {
		*flag = 1;
	} else {
		*flag = 0;
	}
	return TRUE;
}
