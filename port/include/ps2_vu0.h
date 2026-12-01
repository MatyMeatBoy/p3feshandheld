/* Software model of the EE state touched by the game's inline assembly (VU0 macro mode, COP1 and
 * the 128-bit GPRs). port/tools/asm2c.py translates each asm statement into calls to these helpers.
 * Registers are global, as on the EE: idioms that leave a value in $vf10 or $2 for a later asm block
 * keep working. Single-threaded, like the game's main loop. */
#ifndef P3_PS2_VU0_H
#define P3_PS2_VU0_H


#include <stdint.h>


typedef union P3Q {
    float f[4];
    uint32_t u[4];
    int32_t s[4];
    uint64_t d[2];
    uint16_t h[8];
    uint8_t b[16];
} P3Q;

extern P3Q p3_vf[32];   /* VU0 floating registers; p3_vf[0] stays (0,0,0,1) */
extern P3Q p3_acc;
extern float p3_q;
extern P3Q p3_gpr[32];  /* EE GPRs, 128 bits; p3_gpr[0] stays zero */
extern P3Q p3_fpr[32];  /* COP1 registers in .f[0] */

#define P3_X 1
#define P3_Y 2
#define P3_Z 4
#define P3_W 8

static inline float p3_bc(const P3Q *t, int bc, int i) { return t->f[bc < 0 ? i : bc]; }

static inline void p3_vstore(P3Q *d, const float r[4], int mask)
{
    if (d == &p3_vf[0])  /* vf0 is read-only; ACC (p3_acc) is a normal target */
        return;
    for (int i = 0; i < 4; ++i)
        if (mask & (1 << i))
            d->f[i] = r[i];
}

/* op: 0 add, 1 sub, 2 mul */
static inline void p3_vbin(P3Q *d, const P3Q *s, const P3Q *t, int mask, int bc, int op)
{
    float r[4];
    for (int i = 0; i < 4; ++i) {
        float a = s->f[i], b = p3_bc(t, bc, i);
        r[i] = op == 0 ? a + b : op == 1 ? a - b : a * b;
    }
    p3_vstore(d, r, mask);
}

/* ACC forms. acc_op: 0 ACC = s*t, 1 ACC += s*t, 2 ACC -= s*t.
 * Writes to d (when not ACC): 1 d = ACC + s*t, 2 d = ACC - s*t. */
static inline void p3_vmac(P3Q *d, const P3Q *s, const P3Q *t, int mask, int bc, int acc_op)
{
    float r[4];
    for (int i = 0; i < 4; ++i) {
        float p = s->f[i] * p3_bc(t, bc, i);
        r[i] = acc_op == 0 ? p : acc_op == 1 ? p3_acc.f[i] + p : p3_acc.f[i] - p;
    }
    if (d == &p3_acc) {
        for (int i = 0; i < 4; ++i)
            if (mask & (1 << i))
                p3_acc.f[i] = r[i];
    } else {
        p3_vstore(d, r, mask);
    }
}

static inline void p3_vmove(P3Q *d, const P3Q *s, int mask)
{
    float r[4];
    __builtin_memcpy(r, s->f, sizeof r);
    if (d == &p3_vf[0])
        return;
    for (int i = 0; i < 4; ++i)
        if (mask & (1 << i))
            d->u[i] = s->u[i];
    (void)r;
}

static inline void p3_vmulq(P3Q *d, const P3Q *s, int mask, int op)
{
    P3Q q = {{p3_q, p3_q, p3_q, p3_q}};
    p3_vbin(d, s, &q, mask, -1, op);
}

static inline void p3_vopmula(const P3Q *s, const P3Q *t)
{
    p3_acc.f[0] = s->f[1] * t->f[2];
    p3_acc.f[1] = s->f[2] * t->f[0];
    p3_acc.f[2] = s->f[0] * t->f[1];
}

static inline void p3_vopmsub(P3Q *d, const P3Q *s, const P3Q *t, int mask)
{
    float r[4] = {
        p3_acc.f[0] - s->f[1] * t->f[2],
        p3_acc.f[1] - s->f[2] * t->f[0],
        p3_acc.f[2] - s->f[0] * t->f[1],
        0.0f,
    };
    p3_vstore(d, r, mask & 7);
}

static inline void p3_vftoi(P3Q *d, const P3Q *s, int mask, int shift)
{
    if (d == &p3_vf[0])
        return;
    for (int i = 0; i < 4; ++i)
        if (mask & (1 << i)) {
            float v = s->f[i] * (float)(1 << shift);
            d->s[i] = v >= 2147483520.0f ? INT32_MAX : v <= -2147483648.0f ? INT32_MIN : (int32_t)v;
        }
}

static inline void p3_vitof(P3Q *d, const P3Q *s, int mask, int shift)
{
    if (d == &p3_vf[0])
        return;
    for (int i = 0; i < 4; ++i)
        if (mask & (1 << i))
            d->f[i] = (float)s->s[i] / (float)(1 << shift);
}

static inline void p3_vsqrt(float t) { p3_q = __builtin_sqrtf(__builtin_fabsf(t)); }
static inline void p3_vrsqrt(float s, float t) { p3_q = s / __builtin_sqrtf(__builtin_fabsf(t)); }
static inline void p3_vdiv(float s, float t) { p3_q = s / t; }

static inline void p3_load(P3Q *d, uintptr_t addr, int bytes, int sign)
{
    P3Q v = {{0}};
    __builtin_memcpy(&v, (const void *)addr, (unsigned)bytes);
    if (bytes == 4 && sign && (v.s[0] < 0))
        v.u[1] = 0xFFFFFFFFu;
    if (d != &p3_gpr[0] || bytes == 16)
        *d = v;
}

static inline void p3_store(const P3Q *s, uintptr_t addr, int bytes) { __builtin_memcpy((void *)addr, s, (unsigned)bytes); }

static inline void p3_ppach(P3Q *d, const P3Q *s, const P3Q *t)
{
    P3Q r;
    for (int i = 0; i < 4; ++i) {
        r.h[i] = t->h[i * 2];
        r.h[i + 4] = s->h[i * 2];
    }
    if (d != &p3_gpr[0]) *d = r;
}

static inline void p3_ppacb(P3Q *d, const P3Q *s, const P3Q *t)
{
    P3Q r;
    for (int i = 0; i < 8; ++i) {
        r.b[i] = t->b[i * 2];
        r.b[i + 8] = s->b[i * 2];
    }
    if (d != &p3_gpr[0]) *d = r;
}

static inline void p3_pextlh(P3Q *d, const P3Q *s, const P3Q *t)
{
    P3Q r;
    for (int i = 0; i < 4; ++i) {
        r.h[i * 2] = t->h[i];
        r.h[i * 2 + 1] = s->h[i];
    }
    if (d != &p3_gpr[0]) *d = r;
}

static inline void p3_pextlb(P3Q *d, const P3Q *s, const P3Q *t)
{
    P3Q r;
    for (int i = 0; i < 8; ++i) {
        r.b[i * 2] = t->b[i];
        r.b[i * 2 + 1] = s->b[i];
    }
    if (d != &p3_gpr[0]) *d = r;
}

static inline void p3_pextuw(P3Q *d, const P3Q *s, const P3Q *t)
{
    P3Q r;
    r.u[0] = t->u[2]; r.u[1] = s->u[2]; r.u[2] = t->u[3]; r.u[3] = s->u[3];
    if (d != &p3_gpr[0]) *d = r;
}

static inline void p3_pcpyld(P3Q *d, const P3Q *s, const P3Q *t)
{
    P3Q r;
    r.d[0] = t->d[0]; r.d[1] = s->d[0];
    if (d != &p3_gpr[0]) *d = r;
}

static inline void p3_pcpyud(P3Q *d, const P3Q *s, const P3Q *t)
{
    P3Q r;
    r.d[0] = s->d[1]; r.d[1] = t->d[1];
    if (d != &p3_gpr[0]) *d = r;
}

static inline void p3_set64(P3Q *d, uint64_t v)
{
    if (d != &p3_gpr[0]) d->d[0] = v;
}

/* Operand binding: any C value <-> one 128-bit register image. */
#define P3_BIND_IN(q, e) do { __auto_type p3_t_ = (e); __builtin_memset(&(q), 0, sizeof(q)); \
    __builtin_memcpy(&(q), &p3_t_, sizeof p3_t_ < 16 ? sizeof p3_t_ : 16); } while (0)
#define P3_BIND_OUT(q, e) __builtin_memcpy(&(e), &(q), sizeof(e) < 16 ? sizeof(e) : 16)

#endif
