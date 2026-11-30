/* P4 twin port: src/cri/re4/adx_bau_callbacks.c -> src/cri/re4/adx_bau_callbacks.c. Bodies are P4's matched C retargeted to P3
 * addresses by tools/port_p4.py; each marker is a P3 retail address.
 * Check with: python tools/verify.py src/cri/re4/adx_bau_callbacks.c */

extern unsigned int D_007838d0[];
extern unsigned int D_00790a1c[];
extern unsigned int D_007973a4[];
extern unsigned int D_007b28e4[];
extern unsigned int D_007b2e14[];
extern unsigned int D_007838d4[];
extern unsigned int D_00790a20[];
extern unsigned int D_007973a8[];
extern unsigned int D_007b28e8[];
extern unsigned int D_007b2e18[];

// FUN_005374B0
unsigned int func_005374b0(unsigned int value)
{
    void (*callback)(unsigned int, unsigned int) =
        (void (*)(unsigned int, unsigned int))D_007838d0[0];
    if (callback != 0)
        callback(D_007838d4[0], value);
    return 0;
}

// FUN_005433F8
unsigned int func_005433f8(unsigned int value)
{
    void (*callback)(unsigned int, unsigned int) =
        (void (*)(unsigned int, unsigned int))D_00790a1c[0];
    if (callback != 0)
        callback(D_00790a20[0], value);
    return 0;
}

// FUN_0054DE18
unsigned int func_0054de18(unsigned int value)
{
    void (*callback)(unsigned int, unsigned int) =
        (void (*)(unsigned int, unsigned int))D_007973a4[0];
    if (callback != 0)
        callback(D_007973a8[0], value);
    return 0;
}

// FUN_0056CE10
unsigned int func_0056ce10(unsigned int value)
{
    void (*callback)(unsigned int, unsigned int) =
        (void (*)(unsigned int, unsigned int))D_007b28e4[0];
    if (callback != 0)
        callback(D_007b28e8[0], value);
    return 0;
}

// FUN_0057BCD8
unsigned int func_0057bcd8(unsigned int value)
{
    void (*callback)(unsigned int, unsigned int) =
        (void (*)(unsigned int, unsigned int))D_007b2e14[0];
    if (callback != 0)
        callback(D_007b2e18[0], value);
    return 0;
}
