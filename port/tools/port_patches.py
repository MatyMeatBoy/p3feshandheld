"""Source fixes the port needs where MWCC accepted inconsistent C that clang rejects.

Each entry is (path, old, new); every occurrence of `old` is replaced and a missing one fails, so a decomp update that
moves the code fails loudly instead of silently skipping the fix. Applied to the mirror only.
"""
PATCHES = [
    # The host program owns main(); the runtime calls the game's after loading the image.
    ("src/Main/main.c", "int main(int argc, char* argv[])", "int p3_game_main(int argc, char* argv[])"),
    # Prototype in the header is global, the definition static: one function, external linkage.
    ("src/Battle/btlOrder.c",
     "static u32 btlOrderRemoveAction(BtlAction** actions, u32 arrSize, BtlAction* action)",
     "u32 btlOrderRemoveAction(BtlAction** actions, u32 arrSize, BtlAction* action)"),
    ("src/Event/Fcl/fclCombineEffect.c",
     '#include "temporary.h"\n',
     '#include "temporary.h"\n#include "Kernel/Kwln/kwlnTask.h"\n#include "nmSequence.h"\n'),
    # A tag first named inside a prototype has prototype scope; declare it at file scope first.
    ("src/Graphics/Model/mdlEffect.c",
     "void FUN_00322fd0(int param_1,u32 param_2,struct MdlEffectFrameResult *param_3);",
     "struct MdlEffectFrameResult;\nvoid FUN_00322fd0(int param_1,u32 param_2,struct MdlEffectFrameResult *param_3);"),
    ("src/Main/Battle/Cmd/bpp_main.c", "    u8* bppMain0020f720();\n", ""),
    ("src/Main/g_data.c", "    extern void datSetFatigueCounter(s16, s16);\n", ""),
    # FUN_00385b90 ignores its argument (include/Event/mt_evtMenu.h).
    ("src/Event/mt_evtMain.c", "    FUN_00385b90(work);\n    datClearFlag(0x1419);", "    FUN_00385b90();\n    datClearFlag(0x1419);"),
    # Unprototyped call: retail leaves `mode` in $a0 (nothing reloads it before the jal).
    ("src/Main/Battle/Panel/bp_root.c", "    work->flags |= 0x4000;\n    bpRes0021bb00();", "    work->flags |= 0x4000;\n    bpRes0021bb00(mode);"),
    ("src/Kernel/Kwln/kwln.c", "extern const void D_00678798[];", "extern const char D_00678798[];"),
    ("src/Kernel/Kwln/kwln.c", "extern const void D_006787A8[];", "extern const char D_006787A8[];"),
    ("src/Kernel/Kwln/kwln.c", "extern const void D_006787B8[];", "extern const char D_006787B8[];"),
    ("src/Kernel/Kwln/kwln.c", "extern const void D_005E5150[];", "extern const char D_005E5150[];"),
    ("src/Kernel/Kwln/kwln.c", "extern const void D_006418E0[];", "extern const char D_006418E0[];"),
    ("src/Kernel/Kwln/kwln.c", "extern const void D_00644330[];", "extern const char D_00644330[];"),
]
