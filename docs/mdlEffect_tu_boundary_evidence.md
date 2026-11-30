# mdlEffect.c: call prototypes that differ between address ranges

`src/Graphics/Model/mdlEffect.c` is one merged unit. Where retail call sites in one address range need a different argument or
result conversion than the callee's defining range, no single prototype reproduces both; the functions below are therefore left
`NONMATCHING` with the plausible body. Addresses are retail functions.

All other former typed aliases (`FUN_xxx_u32`, `_i`, `_ptr`, ...) were collapsed into one prototype: either the existing definition's
prototype (retyped to the call sites' widths where the definition tolerated it), or `include/Graphics/Model/mdlEffectCallees.h`.
Differences that only needed an explicit conversion at the call site (for example `(int)` on an `s16` argument passed to
`FUN_00282d40`) are written as that cast and do not appear here.

## ParticleSetTextureById (defined at 0x326db0)
- `void @(int, u16)` : 0x326510 (explicit narrowing of the id to the halfword parameter), definition 0x326db0.
- word argument, no narrowing : 0x332470 (loads the id with `lw` and passes it unchanged).

The definition masks its parameter as a halfword, so widening the prototype changes the definition's bytes; keeping `u16`
makes the 0x332470 call narrow. `FUN_00332470` is `NONMATCHING` (nd 5).

## btlEplUnitIsSelected (defined at 0x352c70)
- `s8 @(BtlEplUnit *, BtlEplSelect *)` : 0x352f70, 0x3542a0, 0x356c70 keep the sign extension of the s8 result.
- `int @(...)`, result used without extension : 0x3569e0.

The definition needs the `s8` result (an `int` return changes its bytes), so the 0x3569e0 caller cannot drop the extension.
`FUN_003569e0` is `NONMATCHING` (nd 145 from the two extension instructions per call).
