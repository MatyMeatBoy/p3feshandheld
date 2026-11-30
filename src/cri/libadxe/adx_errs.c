/* P4 twin port: src/cri/libadxe/adx_errs.c -> src/cri/libadxe/adx_errs.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/libadxe/adx_errs.c */
#include "../../../cri/mwlib/ee/lib/libadxe/adx_errs.h"
extern void (*adxerr_func)(void *obj, const Sint8 *msg);
extern void *adxerr_obj;
extern Sint8 adxerr_msg[256] __attribute__((aligned(64)));

// FUN_0053AD70
void func_0053ad70(void)
{
    memset(adxerr_msg, 0, sizeof(adxerr_msg));
    
    adxerr_func = NULL;
    adxerr_obj = NULL;
}

// FUN_0053ADA8
void func_0053ada8(void)
{
    memset(adxerr_msg, 0, sizeof(adxerr_msg));
    
    adxerr_func = NULL;
    adxerr_obj = NULL;
}

// FUN_0053AED0
void ADXERR_ItoA(Sint32 val, Sint8 *str, Sint32 len)
{
    static Sint8 buf[32];
	Sint32 ncol;
	Sint32 i;

    for (i = 0; i < 32; i++) 
    {
        str[i] = val % 10;
        
        val /= 10;

        if (val == 0) 
        {
            str[i] = '\0';
            break;
        }
    }

    ncol = strlen((const char*)&buf);
    
    ncol = (ncol >= (len - 1)) ? len - 1 : ncol;
    
    for (i = 0; i < ncol; i++)
    {
        str[i] = buf[(ncol - i) - 1];
    }
    
    str[i] = '\0';
}
