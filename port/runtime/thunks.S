@ ARM <-> interpreter call thunks (A32, hard-float AAPCS).
    .syntax unified
    .arm
    .text

@ uint64_t p3_native_call(void (*fn)(void), const uint32_t ints[8], const float floats[8], float *fret)
@ Calls fn with r0-r3 = ints[0..3], stack = ints[4..7], s0-s7 = floats[0..7]; stores s0 to *fret.
    .global p3_native_call
    .type p3_native_call, %function
p3_native_call:
    push    {r4-r8, lr}
    mov     r4, r0
    mov     r5, r1
    mov     r7, r3
    vldmia  r2, {s0-s7}
    sub     sp, sp, #16
    ldr     r0, [r5, #16]
    str     r0, [sp]
    ldr     r0, [r5, #20]
    str     r0, [sp, #4]
    ldr     r0, [r5, #24]
    str     r0, [sp, #8]
    ldr     r0, [r5, #28]
    str     r0, [sp, #12]
    ldm     r5, {r0-r3}
    blx     r4
    add     sp, sp, #16
    vstr    s0, [r7]
    pop     {r4-r8, pc}
    .size p3_native_call, .-p3_native_call

@ Entry used by generated stubs: ip = retail address of the function to interpret.
@ Collects r0-r3, the four stack words above the caller's sp and s0-s7, calls
@ p3_mips_call(ee, ints, floats) and returns v0/v1 in r0/r1 and f0 in s0.
    .global p3_interp_entry
    .type p3_interp_entry, %function
p3_interp_entry:
    push    {r4, lr}
    sub     sp, sp, #64
    stm     sp, {r0-r3}
    ldr     r0, [sp, #72]
    str     r0, [sp, #16]
    ldr     r0, [sp, #76]
    str     r0, [sp, #20]
    ldr     r0, [sp, #80]
    str     r0, [sp, #24]
    ldr     r0, [sp, #84]
    str     r0, [sp, #28]
    add     r2, sp, #32
    vstmia  r2, {s0-s7}
    mov     r0, ip
    mov     r1, sp
    bl      p3_mips_call
    movw    r3, #:lower16:p3_mips_f0
    movt    r3, #:upper16:p3_mips_f0
    vldr    s0, [r3]
    add     sp, sp, #64
    pop     {r4, pc}
    .size p3_interp_entry, .-p3_interp_entry
