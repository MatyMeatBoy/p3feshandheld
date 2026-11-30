/* P4 twin port: src/cri/libadxe/sjr_clt.c -> src/cri/libadxe/sjr_clt.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/sjr_clt.c */
#include "../../../cri/mwlib/ee/lib/libadxe/sjr_clt.h"
#include "../../../cri/mwlib/ee/lib/libadxe/dtx.h"
extern Sint32 sjrmt_init_cnt;
static Sint32 sjrmt_sbuf[64] __attribute__((aligned(64)));
static Sint32 sjrmt_rbuf[64] __attribute__((aligned(64)));

// FUN_00563F38
SJ SJRBF_CreateRmt(Sint8 *buf, Sint32 bsize, Sint32 xsize)
{
    sjrmt_sbuf[0] = (Sint32)buf;
    sjrmt_sbuf[1] = bsize;
    sjrmt_sbuf[2] = xsize;
    
    DTX_CallUrpc(SJRMT_RBF_CREATE, sjrmt_sbuf, 3, sjrmt_rbuf, 1);
    
    return (SJ)sjrmt_rbuf[0];
}

// FUN_00563F90
SJ SJMEM_CreateRmt(Sint8 *data, Sint32 dtsize)
{
    sjrmt_sbuf[0] = (Sint32)data;
    sjrmt_sbuf[1] = dtsize;
    
    DTX_CallUrpc(SJRMT_MEM_CREATE, sjrmt_sbuf, 2, sjrmt_rbuf, 1);
    
    return (SJ)sjrmt_rbuf[0];
}

// FUN_00563FE0
SJ SJUNI_CreateRmt(Sint32 mode, Sint8 *wk, Sint32 wksize)
{
    sjrmt_sbuf[0] = mode;
    sjrmt_sbuf[1] = (Sint32)wk;
    sjrmt_sbuf[2] = wksize;
    
    DTX_CallUrpc(SJRMT_UNI_CREATE, sjrmt_sbuf, 3, sjrmt_rbuf, 1);
    
    return (SJ)sjrmt_rbuf[0];
}

// FUN_00564038
void SJRMT_Destroy(SJ sj)
{
    sjrmt_sbuf[0] = (Sint32)sj;
    
    DTX_CallUrpc(SJRMT_DESTROY, sjrmt_sbuf, 1, NULL, 0);
}

// FUN_005640D8
void SJRMT_Reset(SJ sj)
{
    sjrmt_sbuf[0] = (Sint32)sj;
    
    DTX_CallUrpc(SJRMT_RESET, sjrmt_sbuf, 1, NULL, 0);
}

// FUN_00564108
void SJRMT_GetChunk(SJ sj, Sint32 id, Sint32 nbyte, SJCK *ck)
{
    sjrmt_sbuf[0] = (Sint32)sj;
    sjrmt_sbuf[1] = id;
    sjrmt_sbuf[2] = nbyte;
    
    DTX_CallUrpc(SJRMT_GET_CHUNK, sjrmt_sbuf, 3, sjrmt_rbuf, 2);
    
    ck->data = (void*)sjrmt_rbuf[0];
    
    ck->len = sjrmt_rbuf[1];
}

// FUN_00564218
Sint32 SJRMT_GetNumData(SJ sj, Sint32 id)
{
    sjrmt_sbuf[0] = (Sint32)sj;
    sjrmt_sbuf[1] = id;
    
    DTX_CallUrpc(SJRMT_GET_NUM_DATA, sjrmt_sbuf, 2, sjrmt_rbuf, 1);
    
    return sjrmt_rbuf[0];
}

// FUN_00564268
Sint32 SJRMT_IsGetChunk(SJ sj, Sint32 id, Sint32 nbyte, Sint32 *rbyte)
{
    sjrmt_sbuf[0] = (Sint32)sj;
    sjrmt_sbuf[1] = id;
    sjrmt_sbuf[2] = nbyte;
    
    DTX_CallUrpc(SJRMT_IS_GET_CHUNK, sjrmt_sbuf, 3, sjrmt_rbuf, 1);
    
    *rbyte = sjrmt_rbuf[1];

    return sjrmt_rbuf[0];
}

extern void func_0056ce68(void);

// FUN_00564320
void func_00564320(void) 
{
    if (--sjrmt_init_cnt == 0) 
    {
        DTX_Finish();
    }
}

// FUN_0056D740
void func_0056d740(void) 
{
    if (--sjrmt_init_cnt == 0) 
    {
        func_0056ce68();
    }
}
