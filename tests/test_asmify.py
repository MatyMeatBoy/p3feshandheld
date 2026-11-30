"""Asm-only markers, guarded C, and declaration liveness."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import asmify
import elfstrip
import verify


class AsmifyTests(unittest.TestCase):
    def transform(self, src, siblings=(), headers=(), retain=()):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'f.c'
            path.write_bytes(src.encode('latin-1'))
            text, rows, pruned = asmify.transform(path, 'Module/f', list(siblings), list(headers),
                                                   set(retain), set())
            path.write_bytes(text.encode('latin-1'))
            markers = verify.scan_markers(path, follow_parts=False)
            return text, rows, pruned, markers

    def test_raw_guard_collapses_and_clean_gets_guarded(self):
        src = '''#include "type.h"
// FUN_00100100 NONMATCHING
#ifdef NON_MATCHING
int raw(int param_1) { return param_1; }
#else
int raw(int param_1);
INCLUDE_ASM("Module/f", raw);
#endif
// FUN_00100200 NONMATCHING
int clean(void)
{
    // Residual: retail folds the tail call; MWCC emits jal.
    return raw(1);
}
// FUN_00100210
int matched(void) { return 3; }
'''
        text, rows, _, markers = self.transform(src)
        self.assertEqual([r['kind'] for r in rows], ['RAW', 'CLEAN'])
        self.assertIn('int raw(int param_1);\n// FUN_00100100 NONMATCHING\n'
                      'INCLUDE_ASM("Module/f", raw);', text)
        self.assertIn('#ifdef NON_MATCHING\nint clean(void)', text)
        self.assertEqual([m['name'] for m in markers], ['raw', 'clean', 'matched'])
        self.assertEqual([m.get('asm_only', False) for m in markers], [True, False, False])
        again, _, _, _ = self.transform(text)
        self.assertEqual(text, again)

    def test_statement_aware_liveness_and_dependent_alias_pruning(self):
        src = '''typedef struct Trash { int m; } Trash;
extern Trash *dead,
    *alsoDead;
extern int keepData;
extern int Alias(Trash *buffer);
#pragma alias Alias Original
#define RAW_MACRO(value) \\
    (keepData + Alias(value))
extern int Unknown;
extern int Earlier; extern int Later;
// FUN_00100100 NONMATCHING
int raw(int param_1)
{
    return RAW_MACRO(dead) + param_1 + Earlier;
}
// FUN_00100200
int matched(void) { return keepData + Later; }
'''
        text, _, pruned, _ = self.transform(src)
        for name in ['Trash', 'alsoDead', 'RAW_MACRO', '#pragma alias', 'Earlier']:
            self.assertNotIn(name, text)
        for name in ['keepData', 'Unknown', 'int Later;']:
            self.assertIn(name, text)
        self.assertNotIn('int raw(', text)
        self.assertEqual(dict(pruned), {'typedef': 1, 'declaration': 3, 'alias': 1, 'macro': 1})

    def test_synthesized_prototype_keeps_its_type_dependency(self):
        src = '''typedef struct Context { int state; } Context;
// FUN_00100100 NONMATCHING
int raw(Context *param_1) { return param_1->state; }
// FUN_00100200
int matched(void) { return raw(NULL); }
'''
        text, _, _, _ = self.transform(src)
        self.assertIn('typedef struct Context', text)
        self.assertIn('int raw(Context *param_1);', text)

    def test_external_reference_keeps_multi_declaration(self):
        src = '''extern int first, second;
// FUN_00100100 NONMATCHING
int raw(void) { return first; }
'''
        text, _, _, _ = self.transform(src, siblings=['int caller(void) { return raw() + second; }'])
        self.assertIn('extern int first, second;', text)
        self.assertIn('int raw(void);', text)

    def test_asm_macro_is_defined_before_first_use_even_with_a_late_include(self):
        src = '''// FUN_00100100 NONMATCHING
int raw(void) { return 0; }
#include "late_part.h"
'''
        text, _, _, _ = self.transform(src)
        self.assertLess(text.index('#include "include_asm.h"'), text.index('INCLUDE_ASM('))
        self.assertIn('#include "late_part.h"', text)

    def test_preserves_mixed_newlines_and_latin1_comments(self):
        src = '/* caf\xe9 */\r\n// FUN_00100100 NONMATCHING\nint raw(void) { return 0; }\r\n'
        text, _, _, _ = self.transform(src)
        self.assertIn('/* caf\xe9 */\r\n// FUN_00100100 NONMATCHING\nINCLUDE_ASM', text)

    def test_retained_raw_body_gets_guarded(self):
        src = '// FUN_00100100 NONMATCHING\nint raw(void) { return 0; }\n'
        text, rows, _, markers = self.transform(src, retain=[0x100100])
        self.assertTrue(rows[0]['retained'])
        self.assertIn('#ifdef NON_MATCHING\nint raw(void)', text)
        self.assertFalse(markers[0].get('asm_only'))

    def test_comments_and_strings_do_not_count_as_raw(self):
        flags = asmify.classifier('')('''\nint real(void) {
    // Residual: delay slot order, 2 differing instructions (not using goto).
    print("param_1");
    return 0;
}''')
        self.assertEqual(flags, [])

    def test_legacy_residual_is_retained_and_normalized(self):
        src = '''/* Remaining differences are register colouring and the stack layout. */
// FUN_00100100 NONMATCHING
int meaningful(int size)
{
    return size * 3;
}
'''
        text, rows, _, _ = self.transform(src)
        self.assertEqual(rows[0]['kind'], 'CLEAN')
        self.assertIn('    // Residual: Remaining differences are register colouring', text)
        self.assertEqual(self.transform(text)[0], text)

    def test_block_residual_is_normalized_in_place(self):
        src = '''// FUN_00100100 NONMATCHING
int meaningful(int size)
{
    /* Residual: register colouring differs
     * (nd 4). */
    return size * 3;
}
'''
        text, rows, _, _ = self.transform(src)
        self.assertEqual(rows[0]['kind'], 'CLEAN')
        self.assertNotIn('/* Residual:', text)
        self.assertIn('    // Residual: register colouring differs (nd 4).', text)

    def test_macro_view_is_raw_even_with_residual(self):
        classify = asmify.classifier('#define FIELD(off) (*(int *)(work + (off)))\n'
                                     '#define MODE() FIELD(0x18)\n')
        flags = classify('''int f(void) {
    // Residual: delay slot order.
    return MODE();
}''')
        self.assertEqual(flags, ['raw_offset'])

    def test_address_arithmetic_with_record_stride_and_raw_word_views(self):
        flags = asmify.classifier('')('''int f(Task *task, int row) {
    // Residual: instruction order.
    u32 *work = task->workData;
    *(u32 *)(work->drawBuffer + row * 0x2a8 + 0x994) = 0;
    return work[0x22];
}''')
        self.assertEqual(flags, ['flat_cursor', 'raw_offset'])
        self.assertEqual(asmify.raw_layout('return *(u32 *)(work->member);'), set())
        self.assertEqual(asmify.raw_layout('return (*(void * (**)(int))&DAT_007C0000)(0);'),
                         {'typed_alias'})

    def test_macro_between_marker_and_definition_is_preserved_or_pruned(self):
        src = '''// FUN_00100100 NONMATCHING
 #define ALIAS_NAME 5
int raw(int param_1) { return ALIAS_NAME + param_1; }
 #undef ALIAS_NAME
'''
        text, rows, _, markers = self.transform(src)
        self.assertEqual(rows[0]['kind'], 'RAW')
        self.assertNotIn('ALIAS_NAME', text)
        self.assertTrue(markers[0]['asm_only'])

    def test_scoped_and_guarded_macros_are_pruned_as_whole_directives(self):
        src = '''#ifndef DEAD
#define DEAD 8
#endif
#define SCOPED 9
// FUN_00100100 NONMATCHING
int raw(void) { return DEAD + SCOPED; }
#undef SCOPED
// FUN_00100200
int caller(void) { return 1; }
'''
        text, _, pruned, _ = self.transform(src)
        self.assertNotIn('DEAD', text)
        self.assertNotIn('SCOPED', text)
        self.assertEqual(pruned['macro'], 2)
        self.assertEqual(pruned['undef'], 1)

    def test_token_paste_keeps_only_possible_generated_names(self):
        src = '''extern int gNeeded;
extern int unused;
#define MAKE(name) g##name
// FUN_00100100 NONMATCHING
int raw(void) { return gNeeded + unused; }
// FUN_00100200
int caller(void) { return MAKE(Needed); }
'''
        text, _, _, _ = self.transform(src)
        self.assertIn('extern int gNeeded;', text)
        self.assertNotIn('extern int unused;', text)

    def test_enumerator_keeps_typedef(self):
        src = '''typedef enum Mode { MODE_A = 1, MODE_B = 2 } Mode;
// FUN_00100100 NONMATCHING
int raw(Mode param_1) { return param_1; }
// FUN_00100200
int caller(void) { return MODE_A; }
'''
        text, _, _, _ = self.transform(src)
        self.assertIn('typedef enum Mode', text)

    def test_alias_views_and_gotos_are_raw_even_with_residual(self):
        classify = asmify.classifier('#pragma alias RawHarmless Real\n')
        flags = classify('''int f(int x) {
    // Residual: switch instruction order.
    if (x) goto label;
label: return RawHarmless();
}''')
        self.assertEqual(flags, ['goto', 'typed_alias'])

    def test_vendor_and_active_lanes_are_excluded(self):
        self.assertTrue(asmify.skipped('src/Event/Fcl/_fclShop.c', set()))
        self.assertTrue(asmify.skipped('src/rw/world.c', set()))
        self.assertTrue(asmify.skipped('src/Event/active.c', {'src/Event/active.c'}))
        self.assertFalse(asmify.skipped('src/Event/comuEvent.c', set()))

    def test_skip_list_expands_units_and_parts(self):
        root = asmify.REPO
        owner = root / 'src/Camp/h_camp.c'
        part = root / 'src/Camp/_h_camp_comu.c'
        with mock.patch.object(asmify.su, 'unit_of', return_value=owner), \
                mock.patch.object(asmify.su, 'unit_files', return_value=[owner, part]):
            self.assertEqual(asmify.expand_units({'src/Camp/_h_camp_comu.c'}),
                             {'src/Camp/h_camp.c', 'src/Camp/_h_camp_comu.c'})

    def test_asm_only_status_does_not_consult_missing_object_function(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / 'f.c'
            src.write_text('// FUN_00100000 NONMATCHING\nINCLUDE_ASM("f", untouched);\n')
            with mock.patch.object(verify, 'REPO', root), \
                    mock.patch.object(verify.TC, 'compile_unit', return_value=(True, '')), \
                    mock.patch.object(verify, 'ObjectFile') as obj:
                rows = verify.verify_file(src, {}, None, [0x100000, 0x100010], root)
                self.assertEqual(rows[0]['status'], 'NONMATCHING')
                self.assertNotIn('normalized_diff', rows[0])
                obj.return_value.function.assert_not_called()

    def test_asm_only_requires_nonmatching_tag(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / 'f.c'
            src.write_text('// FUN_00100000\nINCLUDE_ASM("f", untouched);\n')
            with self.assertRaises(verify.MarkerError):
                verify.scan_markers(src, follow_parts=False)

    def test_window_defines_original_undefined_reference(self):
        sym = dict(sname='raw', shndx=0, info=0x10)
        obj = mock.Mock(symbols=[sym], sections=[dict(link=1), dict(data=b'\0'), dict(data=b'\0')],
                        symtab_idx=0, e_shstrndx=2)
        shndx = elfstrip._add_function(obj, 'raw', b'\0' * 16, 16)
        self.assertEqual(obj.symbols, [sym])
        self.assertEqual((sym['shndx'], sym['size'], sym['info']), (shndx, 16, 0x12))


if __name__ == '__main__':
    unittest.main()
