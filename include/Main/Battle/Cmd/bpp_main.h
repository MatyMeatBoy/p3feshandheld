#ifndef BPP_MAIN_H
#define BPP_MAIN_H

#include "Utils.h"

void bppMain0020ed50(u32* work);
void bppMain0020ed70(void);
void bppMain0020edc0(void);
void bppMain0020edf0(void);
void bppMain0020f260(void);
void bppMain0020f3b0(void);
void bppMain0020f570(void);
void bppMain0020f680(void);
u8* bppMain0020f720(u16 pcId);
void bppMain0020f7d0(u16 pcId);
void bppMain0020f8b0(u16 pcId);
void bppMain0020f9a0(s16 pcId);
void bppMain0020fa80(u16 pcId);
void bppMain0020fb60(u16 pcId);
void bppMain0020fc40(void);
void bppMain0020fc90(void);
void bppMain0020fce0(void);
void bppMain0020fd30(void);
void bppMain0020fd80(void);
void bppMain0020fdd0(void);

/* bpp_main's work: sfl_res.c's init stores it, bpp_main.c's functions work on it */
extern u32* gBppMainWork;                // 007ce2f4

#endif
