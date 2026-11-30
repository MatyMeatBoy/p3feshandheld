#ifndef _CRI_ADXF_H_INCLUDED
#define _CRI_ADXF_H_INCLUDED

#include "cri_xpt.h"
#include "sj.h"

#define ADXF_FNAME_MAX (256)
#define ADXF_PART_MAX (256)
#define ADXF_OBJ_MAX (16)
#define ADXF_STAT_STOP (1)
#define ADXF_STAT_READING (2)
#define ADXF_ERR_OK (0)
#define ADXF_ERR_PRM (-3)
#define ADXF_CMD_HSTRY_MAX (256)
#define ADXF_CMD_NUM_MAX (16)

#ifndef ADXSTM_DEFINED
#define ADXSTM_DEFINED

typedef void *ADXSTM;
#endif

typedef struct _adx_fs
{
    Sint8 used;
    Sint8 stat;
    Sint8 sjflag;
    Sint8 stopnw_flg;
    ADXSTM stm;
    SJ sj;
    Sint32 fnsct;
    Sint32 fsize;
    Sint32 skpos;
    Sint32 rdstpos;
    Sint32 rqsct;
    Sint32 rdsct;
    Sint8 *buf;
    Sint32 bsize;
    Sint32 rqrdsct;
    Sint32 ofst;
    Sint8 fname[ADXF_FNAME_MAX];
    void *dir;
} ADX_FS;

typedef ADX_FS *ADXF;

typedef struct _adxf_ptinfo
{
    struct _adxf_ptinfo *next;
    Sint32 size;
    Sint32 nfile;
    Uint16 nentry;
    Sint8 type;
    Sint8 rev;
    Sint8 fname[ADXF_FNAME_MAX];
    void *curdir;
    Sint32 top;
} ADXF_PTINFO;

typedef struct _adxf_cmd_hstry
{
    Uint8 cmdid;
    Uint8 fg;
    Uint16 ncall;
    Sint32 prm[3];
} ADXF_CMD_HSTRY;

void ADXF_Init(void);
void ADXF_Finish(void);
Sint32 ADXF_LoadPartitionNw(Sint32 ptid, Char8 *fname, void *dir, void *ptinfo);
void ADXF_StopPtLd(void);
Sint32 ADXF_GetPtStat(Sint32 ptid);
Sint32 ADXF_GetPtinfoSize(Sint32 ptid);
ADXF ADXF_Open(Char8 *fname, void *atr);
ADXF ADXF_OpenAfs(Sint32 ptid, Sint32 flid);
void ADXF_Close(ADXF adxf);
void ADXF_CloseAll(void);
Sint32 ADXF_ReadNw(ADXF adxf, Sint32 nsct, void *buf);
Sint32 ADXF_Stop(ADXF adxf);
void ADXF_ExecServer(void);
Sint32 ADXF_Seek(ADXF adxf, Sint32 pos, Sint32 type);
Sint32 ADXF_Tell(ADXF adxf);
Sint32 ADXF_GetFsizeSct(ADXF adxf);
Sint32 ADXF_GetFsizeByte(ADXF adxf);
Sint32 ADXF_GetNumReqSct(ADXF adxf, Sint32 *seekpos);
Sint32 ADXF_GetNumReadSct(ADXF adxf);
Sint32 ADXF_GetStat(ADXF adxf);
Sint32 ADXF_GetFnameRange(Sint32 ptid, Sint32 flid, Char8 *fname, Sint32 *ofst, Sint32 *fnsct);
Sint32 ADXF_GetFnameRangeEx(Sint32 ptid, Sint32 flid, Char8 *fname, void **dir, Sint32 *ofst, Sint32 *fnsct);
void ADXF_SetReqRdSct(ADXF adxf, Sint32 nsct);

#endif
