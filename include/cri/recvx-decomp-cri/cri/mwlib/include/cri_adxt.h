#ifndef _ADXT_H_INCLUDED
#define _ADXT_H_INCLUDED

#include "cri_xpt.h"
#include "sj.h"

#ifndef ADXSTM_DEFINED
#define ADXSTM_DEFINED

typedef void *ADXSTM;
#endif

#ifndef ADXSJD_DEFINED
#define ADXSJD_DEFINED

typedef void *ADXSJD;
#endif

#ifndef ADXRNA_DEFINED
#define ADXRNA_DEFINED

typedef void *ADXRNA;
#endif

#define ADXT_MAX_DATASIZE (0x40000000)
#define ADXT_STAT_PLAYING (3)
#define ADXT_STAT_DECEND (4)
#define ADXT_STAT_PLAYEND (5)
#define ADXT_MAX_NCH (2)

typedef struct _adx_talk
{
    Sint8 used;
    Sint8 stat;
    Sint8 pmode;
    Sint8 maxnch;
    ADXSJD sjd;
    ADXSTM stm;
    ADXRNA rna;
    SJ sjf;
    SJ sji;
    SJ sjo[ADXT_MAX_NCH];
    Sint8 *ibuf;
    Sint32 ibuflen;
    Sint32 ibufxlen;
    Sint16 *obuf;
    Sint32 obufsize;
    Sint32 obufdist;
    Sint32 svrfreq;
    Sint16 maxsct;
    Sint16 minsct;
    Sint16 outvol;
    Sint16 outpan[ADXT_MAX_NCH];
    Sint32 maxdecsmpl;
    Sint32 lpcnt;
    Sint32 lp_skiplen;
    Sint32 trp;
    Sint32 wpos;
    Sint32 mofst;
    Sint16 ercode;
    Sint32 edecpos;
    Sint16 edeccnt;
    Sint16 eshrtcnt;
    Sint8 lpflg;
    Sint8 autorcvr;
    Sint8 fltmode;
    Sint8 execflag;
    Sint8 pstwait_flag;
    Sint8 pstready_flag;
    Sint8 pause_flag;
    void *amp;
    SJ ampsji[ADXT_MAX_NCH];
    SJ ampsjo[ADXT_MAX_NCH];
    Sint32 time_ofst;
    Sint32 lesct;
    Sint32 trpnsmpl;
    void *lsc;
    Sint8 lnkflg;
    Sint8 rsv;
    Sint16 rsv2;
    Uint32 tvofst;
    Uint32 svcnt;
} ADX_TALK;

typedef ADX_TALK *ADXT;
void ADXT_Init(void);
void ADXT_Finish(void);
void ADXT_DestroyAll(void);
void ADXT_CloseAllHandles(void);
ADXT ADXT_Create(Sint32 maxnch, void *work, Sint32 worksize);
void ADXT_Destroy(ADXT adxt);
void ADXT_StartAfs(ADXT adxt, Sint32 patid, Sint32 fid);
void ADXT_StartFname(ADXT adxt, Char8 *fname);
void ADXT_StartSj(ADXT adxt, SJ sj);
void ADXT_StartMem(ADXT adxt, void *adxdat);
void ADXT_StartMem2(ADXT adxt, void *adxdat, Sint32 datlen);
void ADXT_StartMemIdx(ADXT adxt, void *acx, Sint32 no);
void ADXT_Stop(ADXT adxt);
Sint32 ADXT_GetStat(ADXT adxt);
void ADXT_GetTime(ADXT adxt, Sint32 *ncount, Sint32 *tscale);
Sint32 ADXT_GetTimeReal(ADXT adxt);
Sint32 ADXT_GetNumSmpl(ADXT adxt);
Sint32 ADXT_GetSfreq(ADXT adxt);
Sint32 ADXT_GetNumChan(ADXT adxt);
Sint32 ADXT_GetHdrLen(ADXT adxt);
Sint32 ADXT_GetFmtBps(ADXT adxt);
void ADXT_SetOutPan(ADXT adxt, Sint32 ch, Sint32 pan);
Sint32 ADXT_GetOutPan(ADXT adxt, Sint32 ch);
void ADXT_SetOutVol(ADXT adxt, Sint32 vol);
Sint32 ADXT_GetOutVol(ADXT adxt);
void ADXT_SetSvrFreq(ADXT adxt, Sint32 freq);
void ADXT_SetReloadTime(ADXT adxt, float time, Sint32 nch, Sint32 sfreq);
void ADXT_SetReloadSct(ADXT adxt, Sint32 minsct);
Sint32 ADXT_GetNumSctIbuf(ADXT adxt);
Sint32 ADXT_GetNumSmplObuf(ADXT adxt, Sint32 chno);
float ADXT_GetIbufRemainTime(ADXT adxt);
Sint32 ADXT_IsIbufSafety(ADXT adxt);
void ADXT_SetAutoRcvr(ADXT adxt, Sint32 rmode);
Sint32 ADXT_IsCompleted(ADXT adxt);
void ADXT_ExecServer(void);
void ADXT_ExecFsSvr(void);
Sint32 ADXT_GetErrCode(ADXT adxt);
void ADXT_ClearErrCode(ADXT adxt);
Sint32 ADXT_GetLpCnt(ADXT adxt);
void ADXT_SetLpFlg(ADXT adxt, Sint32 flg);
SJ ADXT_GetInputSj(ADXT adxt);
void ADXT_SetWaitPlayStart(ADXT adxt, Sint32 flg);
Sint32 ADXT_IsReadyPlayStart(ADXT adxt);
void ADXT_EntryErrFunc(void(*func)(void *obj, Sint8 *msg), void *obj);
Sint32 ADXT_DiscardSmpl(ADXT adxt, Sint32 nsmpl);
void ADXT_SetNumRetry(Sint32 num);
void ADXT_EntryFltFunc(ADXT adxt, void(*f)(void *obj, Sint32 ch, void *data, Sint32 dtlen), void *obj);
Sint32 ADXT_GetDecNumSmpl(ADXT adxt);
void ADXT_SetLnkSw(ADXT adxt, Sint32 sw);
Sint32 ADXT_GetLnkSw(ADXT adxt);
void ADXT_SetTimeOfst(ADXT adxt, Sint32 ofst);
void ADXT_VsyncProc(void);
void ADXT_SetTimeMode(Sint32 mode);
Sint32 ADXT_IsHeader(Sint8 *adr, Sint32 siz, Sint32 *hdrsiz);
Sint32 ADXT_IsEndcode(Sint8 *adr, Sint32 siz, Sint32 *endsiz);
Sint32 ADXT_InsertSilence(ADXT adxt, Sint32 nch, Sint32 nsmpl);
void ADXT_SetOutputMono(Sint32 flag);
#endif
