#ifndef EETYPES_H
#define EETYPES_H

#ifndef _SYS_TYPES_H
typedef unsigned char u_char;
typedef unsigned short u_short;
typedef unsigned int u_int;
typedef unsigned long u_long;
#endif

typedef int long128 __attribute__((mode(TI)));
#ifdef P3_PORT
typedef struct { unsigned int w[4]; } __attribute__((aligned(16))) u_long128;
#else
typedef unsigned int u_long128 __attribute__((mode(TI)));
#endif

#ifndef FALSE
#define FALSE 0
#endif

#ifndef TRUE
#define TRUE (!FALSE)
#endif

#ifndef NULL
#define NULL 0
#endif

#endif