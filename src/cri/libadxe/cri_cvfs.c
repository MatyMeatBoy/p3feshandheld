/* P4 twin port: src/cri/libadxe/cri_cvfs.c -> src/cri/libadxe/cri_cvfs.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/cri_cvfs.c */
#include "../../../cri/mwlib/ee/lib/libadxe/cri_cvfs.h"
extern CVF_FS_ERRFN cvfs_errfn;
extern void *cvfs_errobj;
static CVF_FS_TBL cvfs_tbl[32];
static Sint8 cvfs_defdev[9];

extern void cvFsError(const Sint8 *msg);

// FUN_00555C78
CVFS_IF getDevice(const Sint8 *devname) 
{
    Uint32 len;
	Uint32 lp;
    
    len = strlen((const char*)devname);

    for (lp = 0; lp < 32; lp++)
    {
        if (strncmp((char*)devname, (char*)&cvfs_tbl[lp].dname, len) == 0)
        {
            return cvfs_tbl[lp].vtbl;
        }
    }

    return NULL;
}

extern void toUpperStr(Sint8 *src);

// FUN_00555D10
void toUpperStr(Sint8 *src)
{
    Uint32 len;
    Uint32 lp;

    len = strlen((const char*)src);

    for (lp = 0; lp < (len + 1); lp++)
    {
        if ((src[lp] >= 'a') && (src[lp] <= 'z')) 
        {
            src[lp] -= 'a' - 'A';
        }
    }
}

// FUN_00555D70
void cvFsDelDev(Sint8 *devname)
{
    Uint32 len;
	Uint32 lp;
    
    if (devname == NULL)
    {
        cvFsError((const Sint8*)"cvFsDelDev #1:illegal device name");
        return;
    }
    
    len = strlen((const char*)devname);

    for (lp = 0; lp < 32; lp++) 
    {
        if (strncmp((const char*)devname, (const char*)cvfs_tbl[lp].dname, len) == 0) 
        {
            cvfs_tbl[lp].dname[0] = '\0';
            return;
        }
    }
}

extern Sint32 isExistDev(const Sint8 *devname, Sint32 len);

// FUN_00555E48
void cvFsSetDefDev(Sint8 *devname)
{
    Uint32 len;

    if (devname == NULL) 
    {
        cvFsError((const Sint8*)"cvFsSetDefDev #1:illegal device name");
        return;
    }

    len = strlen((const char*)devname);

    if (len == 0) 
    {
        cvfs_defdev[0] = '\0';
        return;
    }
    
    toUpperStr(devname);

    if (isExistDev(devname, len) == 1)
    {
        memcpy(cvfs_defdev, devname, len + 1);
        return;
    }
    
    cvFsError((const Sint8*)"cvFsSetDefDev #2:unknown device name");
}

// FUN_00555F10
Sint32 isExistDev(const Sint8 *devname, Sint32 len)
{
    Sint32 lp;

    for (lp = 0; lp < 32; lp++) 
    {
        if (strncmp((const char*)devname, (const char*)cvfs_tbl[lp].dname, len) == 0)
        {
            return 1;
        }
    }

    return 0;
}

// FUN_00556330
void getDefDev(Sint8 *dev)
{
    Sint32 len;

    len = strlen((const char*)cvfs_defdev);

    if (cvfs_defdev[0] == '\0') 
    {
        dev[0] = '\0';
    }
    else
    {
        memcpy(dev, cvfs_defdev, len + 1);
    }
}

// FUN_00557110
Sint8* cvFsGetDevName(CVFS cvfs)
{
    Sint32 lp;

    if (cvfs == NULL) 
    {
        cvFsError((const Sint8*)"cvFsGetDevName #1:vtbl error");
        
        return NULL;
    }
    
    for (lp = 0; lp < 32; lp++) 
    {
        if (cvfs_tbl[lp].vtbl == cvfs->vtbl) 
        {
            break;
        } 
    } 
    
    return cvfs_tbl[lp].dname;
}

// FUN_00557198
void func_00557198(CVF_FS_ERRFN errfn, void *obj)
{
    if (errfn == NULL)
    {
        cvfs_errfn = NULL;
        cvfs_errobj = NULL;
    }
    else 
    {
        cvfs_errfn = errfn;
        cvfs_errobj = obj;
    }
}

// FUN_0055DBC0
void func_0055dbc0(CVF_FS_ERRFN errfn, void *obj)
{
    if (errfn == NULL)
    {
        cvfs_errfn = NULL;
        cvfs_errobj = NULL;
    }
    else 
    {
        cvfs_errfn = errfn;
        cvfs_errobj = obj;
    }
}
