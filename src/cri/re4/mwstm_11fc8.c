/* P4 twin port: src/cri/re4/mwstm_11fc8.c -> src/cri/re4/mwstm_11fc8.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mwstm_11fc8.c */
#include "adx_stm.h"
extern Sint32 cvFs_set_read_limit_wrapper(ADXSTM stm, Sint32 nsct);
extern Sint32 func_00546410(ADXSTM stm);
extern Sint32 func_00547068(ADXSTM stm);

// FUN_00586338
Sint32 func_00586338(ADXSTM stm, Sint32 nsct, Sint32 origin)
{
	if (origin == 0) {
		cvFs_set_read_limit_wrapper(stm, nsct);
	} else if (origin == 1) {
		cvFs_set_read_limit_wrapper(stm, func_00546410(stm) + nsct);
	} else if (origin == 2) {
		Sint32 size = func_00547068(stm);
		cvFs_set_read_limit_wrapper(stm, (size + 2047) / 2048 + nsct);
	}
	return 0;
}
