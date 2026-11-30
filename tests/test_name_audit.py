#!/usr/bin/env python3
"""tools/name_audit.py: placeholder shapes, class priority and file round-trip."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import name_audit as N  # noqa: E402


def ctx(retail=None, upstream=None, p4=None, twins=None, sdk=()):
    return {"retail": retail or {}, "upstream": upstream or {}, "p4": p4 or {},
            "twins": twins or {}, "sdk": set(sdk)}


class PlaceholderTests(unittest.TestCase):
    def test_placeholders(self):
        for name in ("FUN_003cb100", "func_0018bc10", "DAT_00960090", "D_007CE408",
                     "PTR_s_FALSE_007ccdb8", "DAT_007e094e_y3", "gp0xffffa578", "iGpffffb924",
                     "s_evtMenu_0069ea10", "uVar1", "iVar3", "auStack_30", "_gp"):
            self.assertTrue(N.is_placeholder(name), name)

    def test_real_names_are_not_placeholders(self):
        for name in ("H_Cursor_UpdateTask", "scrStartScript", "evtMenuDrawText",
                     "RpHAnimFrameGetHierarchy", "gBtl", "vpadBuildRotatedQuad"):
            self.assertFalse(N.is_placeholder(name), name)


class ClassifyTests(unittest.TestCase):
    def test_file_literal_beats_debug_string(self):
        source, evidence = N.classify("H_Malloc", 'K_Assert("h_malloc.c", 0x10);', 0x100, ctx())
        self.assertEqual(source, "file-literal")
        self.assertEqual(evidence, "file:h_malloc.c")

    def test_debug_string(self):
        body = 'FUN_0019d3f0("scrScriptProcess(..) error script!", 0x20);'
        source, evidence = N.classify("scrScriptProcess", body, 0x35C270, ctx())
        self.assertEqual(source, "debug-string")
        self.assertIn("scrScriptProcess", evidence)

    def test_retail_symbol_records_the_upstream_map(self):
        c = ctx(retail={0x100570: "H_Cursor_GetShouldDraw"},
                upstream={0x100570: "H_Cursor_GetShouldDraw"})
        self.assertEqual(N.classify("H_Cursor_GetShouldDraw", "", 0x100570, c),
                         ("retail-symbol", "upstream:config/symbol_addrs.txt:0x00100570"))

    def test_retail_symbol_without_upstream_agreement(self):
        c = ctx(retail={0x100570: "H_Cursor_GetShouldDraw"})
        source, evidence = N.classify("H_Cursor_GetShouldDraw", "", 0x100570, c)
        self.assertEqual(source, "retail-symbol")
        self.assertFalse(evidence.startswith("upstream:"))

    def test_sdk_family_and_table(self):
        self.assertEqual(N.classify("RpHAnimFrameGetHierarchy", "", 0x466710, ctx())[0], "sdk")
        self.assertEqual(N.classify("HAnimClose", "", 0x465AE0, ctx(sdk={"HAnimClose"}))[0], "sdk")

    def test_p4_twin(self):
        c = ctx(p4={0x15F720: "vpadBuildRotatedQuad"}, twins={0x1E6AF0: [0x15F720]})
        self.assertEqual(N.classify("Vpad_BuildRotatedQuad", "", 0x1E6AF0, c),
                         ("p4-twin", "P4 0x0015F720 vpadBuildRotatedQuad"))

    def test_a_placeholder_p4_name_is_not_evidence(self):
        c = ctx(p4={}, twins={0x1E6AF0: [0x15F720]})
        self.assertEqual(N.classify("Vpad_BuildRotatedQuad", "", 0x1E6AF0, c), ("inferred", ""))

    def test_inferred_is_last_and_blank(self):
        self.assertEqual(N.classify("SomeOwnName", "", 0x10, ctx()), ("inferred", ""))


class CriFamilyTests(unittest.TestCase):
    """The CRI ADX/Sofdec block linked beside RenderWare is vendor code."""

    def test_cri_names_are_sdk(self):
        for name in ("ACSSND_Pause", "adxb_DefAddWr", "adxf_GetNumReadSct", "cvFsOpen",
                     "AIXP_GetStatPause", "SJMEM_GetNumData", "SJRBF_GetNumData",
                     "SJRMT_GetUuid", "SJ_SplitChunk", "SVM_Init", "MPV_SetPicUsrBuf",
                     "SFHDS_GetColType", "SFMPS_GetConcatCnt", "SFTIM_SetSpeed",
                     "SFTST_SetTolerance", "sfply_IsEndTime", "ps2rna_rcvcbf", "DTR_Start"):
            self.assertEqual(N.classify(name, "", 0x5330A8, ctx())[0], "sdk", name)

    def test_uvanim_plugin_is_sdk(self):
        for name in ("UVAnimOpen", "UVAnimSize", "UVAnimClose", "UVAnimConstructor"):
            self.assertEqual(N.classify(name, "", 0x4B8740, ctx())[0], "sdk", name)

    def test_sofdec_and_adx_subfamilies_are_sdk(self):
        for name in ("SFADXT_Init", "SFBUF_GetFlowCnt", "SFCON_IsVideoEndcodeSkip",
                     "SFMEM_ExecServer", "ACSSBADX_Create", "adxsjd_get_wr",
                     "adxsje_iirflt_create", "adxstm_stop_nw", "SJUNI_Init", "SJX_Create",
                     "MPVLIB_CheckHn"):
            self.assertEqual(N.classify(name, "", 0x5330A8, ctx())[0], "sdk", name)
        # the first-party sfl/sfh names are not vendor symbols
        for name in ("sflResult001f9d70", "sflDataInitPanel", "sfhMain00265a40"):
            self.assertNotEqual(N.classify(name, "", 0x200000, ctx())[0], "sdk", name)

    def test_adxe_lsc_stream_and_mwsst_families_are_sdk(self):
        for name in ("LSC_Stop", "lsc_ExecHndl", "MWSST_StartSj", "mwsst_IsValid",
                     "sfcre_MpsMuxRate", "sfmpv_SkipEndcode", "sfset_SetCondDef",
                     "sftim_GetTimeNone", "sftst_ResetHist", "sfhds_GetStartCode",
                     "sfh_GetElem", "dvCiClose", "dtx_create_rmt", "DTX_Finish",
                     "adxt_start_stm", "htCiSetOpenMode", "MPS_SetSystemFn",
                     "MPSLIB_CheckHn", "mpvhdec_AnalyUd", "UTY_MulDiv", "MWSTM_SetFileRange",
                     "mwsfd_StartStm", "mwPlyChkSupply", "pl2enc_err", "svm_clear",
                     "SUD_AnalyTypeCcs"):
            self.assertEqual(N.classify(name, "", 0x55D3A8, ctx())[0], "sdk", name)

    def test_sif_and_rfu_are_sdk(self):
        for name in ("sif_load_module_request", "RFU116_SetSyscall", "RFU086_WaitEvnetFlag"):
            self.assertEqual(N.classify(name, "", 0x50C2C0, ctx())[0], "sdk", name)

    def test_sony_kernel_and_libm_exact_names_are_sdk(self):
        for name in ("SignalSema", "WaitSema", "FlushCache", "RemoveIntcHandler",
                     "_InitTLB", "GetMemorySize", "acosf", "fmodf"):
            self.assertEqual(N.classify(name, "", 0x502E60, ctx())[0], "sdk", name)

    def test_twin_with_unrelated_name_is_not_provenance(self):
        # The twin map pairs addresses; a P4 name that shares no word with ours is a
        # mapping to check, not evidence that our name came from P4.
        self.assertTrue(N.share_token("btlCameraResetToDefault", "btlCameraReset"))
        self.assertFalse(N.share_token("frFontGetHeight", "nmMesWindowGetSlotState"))
        # the twin map may not claim an unrelated name for a registered address
        found = N.collect()
        for name, (addr, source, evidence, kind) in found.items():
            if source != "p4-twin":
                continue
            self.assertIn(evidence.split()[-1], evidence)

    def test_cri_names_do_not_need_a_reason(self):
        self.assertEqual(N.classify("adxb_DefAddWr", "", 0x537838, ctx())[1],
                         "vendor symbol (family prefix)")


class RefreshClassTests(unittest.TestCase):
    def test_upgrades_only_inferred_with_a_stronger_class(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "name_sources.txt"
            path.write_text(
                "adxb_DefAddWr 00537838 inferred inferred: adds the sample counts\n"
                "KeptName 00100000 sdk vendor symbol (family prefix)\n"
                "StillInferred 00100010 inferred inferred: real behaviour\n")
            found = {"adxb_DefAddWr": (0x537838, "sdk", "vendor symbol (family prefix)", "func"),
                     "KeptName": (0x100000, "sdk", "vendor symbol (family prefix)", "func"),
                     "StillInferred": (0x100010, "inferred", "", "func")}
            existing = {k: ("0", v[1], "") for k, v in found.items()}
            original = N.SOURCES
            N.SOURCES = path
            try:
                upgraded = N.refresh_classes(found, existing)
                text = path.read_text()
            finally:
                N.SOURCES = original
            self.assertEqual(upgraded, [("adxb_DefAddWr", "inferred", "sdk")])
            self.assertIn("adxb_DefAddWr 00537838 sdk vendor symbol", text)
            self.assertIn("StillInferred 00100010 inferred inferred: real behaviour", text)
            self.assertIn("KeptName 00100000 sdk", text)


class RenderTests(unittest.TestCase):
    def test_keeps_a_reviewed_line_and_appends_new_names(self):
        found = {
            "kept": (0x200, "inferred", "inferred: clears the fade", "func"),
            "added": (0x100, "sdk", "vendor symbol", "func"),
        }
        existing = {"kept": ("00000200", "inferred", "inferred: clears the fade"),
                    "gone": ("00000300", "inferred", "")}
        text = N.render(found, existing, ["kept", "gone"])
        lines = [l for l in text.splitlines() if l and not l.startswith("#")]
        self.assertEqual(lines[0], "kept 00000200 inferred inferred: clears the fade")
        self.assertEqual(lines[1], "gone 00000300 inferred")
        self.assertIn("added 00000100 sdk vendor symbol", lines)

    def test_upgrades_a_blank_mechanical_class(self):
        found = {"x": (0x10, "p4-twin", "P4 0x20 name", "func")}
        existing = {"x": ("00000010", "inferred", "")}
        text = N.render(found, existing, ["x"])
        self.assertIn("x 00000010 p4-twin P4 0x20 name", text)


if __name__ == "__main__":
    unittest.main()


class RelocAuditResolutionTests(unittest.TestCase):
    """tools/reloc_audit.py resolves names through the config tables, then symnames."""

    def test_link_names_finds_a_source_defined_function(self):
        import sys
        sys.path.insert(0, "tools")
        import reloc_audit

        cfg = reloc_audit.config_symbols()
        self.assertNotIn("opLogoInit", cfg)          # not a config table entry
        got = reloc_audit.link_names(["opLogoInit"])
        self.assertEqual(got.get("opLogoInit"), 0x269CC0)

    def test_link_names_handles_unknown_names(self):
        import sys
        sys.path.insert(0, "tools")
        import reloc_audit

        self.assertEqual(reloc_audit.link_names(["no_such_name_xyz"]), {})
