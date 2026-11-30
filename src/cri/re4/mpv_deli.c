/* P4 twin port: src/cri/re4/mpv_deli.c -> src/cri/re4/mpv_deli.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/mpv_deli.c */
#include "cri_xpt.h"
#include "mpv.h"

// FUN_00577FC8
Sint32 MPV_CheckDelim(void *ptr)
{
	Uint8 *p = ptr;
	Sint32 code;
	Sint32 ret;

	code = p[0];
	code <<= 8;
	code |= p[1];
	code <<= 8;
	code |= p[2];
	code <<= 8;
	code |= p[3];
	if (code == 0x100) {
		ret = 0x04;
	} else if (code == 0x101) {
		ret = 0x03;
	} else if (code > 0x101 && code <= 0x1AF) {
		ret = 0x01;
	} else if (code == 0x1B2) {
		ret = 0x20;
	} else if (code == 0x1B3) {
		ret = 0x40;
	} else if (code == 0x1B5) {
		ret = 0x10;
	} else if (code == 0x1B7) {
		ret = 0x80;
	} else if (code == 0x1B8) {
		ret = 0x08;
	} else {
		ret = 0;
	}
	return ret;
}
