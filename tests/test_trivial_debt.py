"""Regression tests for the LOW findings (L1-L7) of
BUGHUNT-FINDINGS-hwnorm1-05.12.2026.md, plus M1 which shares the
duplicationstats parser with L3.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANHW1_DIR = os.path.join(ROOT_DIR, "sanhw1")
for path in (ROOT_DIR, SANHW1_DIR):
    if path not in sys.path:
        sys.path.insert(0, path)

import duplicationstats  # noqa: E402
import hwnorm1  # noqa: E402
import hwnorm1c  # noqa: E402
import norm_prototypes  # noqa: E402
import proberrors  # noqa: E402
import sanhw1  # noqa: E402
import sanhw2  # noqa: E402


class TestHW2ShortLine(unittest.TestCase):
    # L1: HW2 only assigned attributes for 3/4/5-field lines, so a short
    # line crashed later with an unattributed AttributeError on `.hw`.

    def test_valid_3_4_5_field_lines_parse(self):
        for mod in (sanhw1, sanhw2):
            self.assertEqual(mod.HW2("p1:word:l12", 1).hw, "word")
            self.assertEqual(mod.HW2("p1:word:l12:7", 1).hw, "word")
            rec = mod.HW2("p1:word:l12:7:n", 1)
            self.assertEqual((rec.hw, rec.type), ("word", "n"))

    def test_short_line_raises_valueerror_with_line_number(self):
        for mod in (sanhw1, sanhw2):
            with self.assertRaises(ValueError) as cm:
                mod.HW2("p1:wordonly", 7)
            self.assertIn("7", str(cm.exception))

    def test_extracthw_skips_blank_lines_and_reports_bad_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = os.path.join(tmp, "good.txt")
            with open(good, "w", encoding="utf-8") as f:
                f.write("p1:alpha:l1\n\np2:beta:l2:3\n")
            self.assertEqual(sanhw1.extracthw(good), ["alpha", "beta"])

            bad = os.path.join(tmp, "bad.txt")
            with open(bad, "w", encoding="utf-8") as f:
                f.write("p1:alpha:l1\np2:beta\n")
            with self.assertRaises(ValueError) as cm:
                sanhw1.extracthw(bad)
            self.assertIn("line 2", str(cm.exception))


class TestProberrorsRerun(unittest.TestCase):
    # L2: proberrors/anunwords.txt was opened "a" per dictionary and never
    # truncated, so a second run duplicated every row.

    def setUp(self):
        self._cwd = os.getcwd()
        self._tmp = tempfile.mkdtemp()
        os.chdir(self._tmp)
        os.makedirs("conv1")
        os.makedirs("proberrors")
        with open("conv1/SKD_anunwords.txt", "w", encoding="utf-8") as f:
            f.write("skdword:SKD\n")  # matches no exclusion -> written
        with open("conv1/VCP_anunwords.txt", "w", encoding="utf-8") as f:
            f.write("vcpword:VCP\n")

    def tearDown(self):
        os.chdir(self._cwd)
        shutil.rmtree(self._tmp)

    def _read_out(self):
        with open("proberrors/anunwords.txt", encoding="utf-8") as f:
            return f.read()

    def test_truncate_then_append_does_not_duplicate_on_rerun(self):
        proberrors.proberrors("SKD", 1, mode="w")
        proberrors.proberrors("VCP", 1, mode="a")
        self.assertEqual(self._read_out(), "skdword:SKD\nvcpword:VCP\n")
        # A full re-run truncates first: identical output, no doubling.
        proberrors.proberrors("SKD", 1, mode="w")
        proberrors.proberrors("VCP", 1, mode="a")
        self.assertEqual(self._read_out(), "skdword:SKD\nvcpword:VCP\n")


class TestDuplicationStats(unittest.TestCase):
    # M1/L3: the parser read the dictionary code as the headword (every
    # count silently 0) and divided per-dictionary counts by the
    # whole-corpus entry count.

    def test_counts_and_per_dict_denominator(self):
        with tempfile.TemporaryDirectory() as tmp:
            input_path = os.path.join(tmp, "in.txt")
            output_path = os.path.join(tmp, "out.txt")
            with open(input_path, "w", encoding="utf-8") as f:
                f.write("skd:akarkkaSa:akarkkaSa:n:\n")   # rkk in SKD
                f.write("skd:plain:plain:n:\n")          # SKD, no match
                f.write("wil:akarkkaSa:akarkkaSa:n:\n")   # rkk in WIL
            duplicationstats._write_pattern_stats(["rkk"], input_path, output_path)
            with open(output_path, encoding="utf-8") as f:
                lines = f.read().splitlines()
            self.assertIn("rkk pattern in SKD dictionary is 1 / 2", lines)
            self.assertIn("rkk pattern in WIL dictionary is 1 / 1", lines)
            self.assertIn("rkk pattern in VCP dictionary is 0 / 0", lines)


class TestLoadSanhw1Validation(unittest.TestCase):
    # L6: hardcoded path only, and a bare ValueError from split() on the
    # first malformed corpus line.

    def test_valid_file_parses(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "sanhw1.txt")
            with open(path, "w", encoding="utf-8") as f:
                f.write("rAma:MW,SKD\n\nsItA:MW\n")
            self.assertEqual(
                hwnorm1.load_sanhw1(path),
                [("rAma", ["MW", "SKD"]), ("sItA", ["MW"])],
            )
            self.assertEqual(
                norm_prototypes.load_sanhw1_entries(path)[0],
                ("rAma", {"MW", "SKD"}),
            )

    def test_malformed_line_reports_path_and_lineno(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "sanhw1.txt")
            with open(path, "w", encoding="utf-8") as f:
                f.write("rAma:MW\nno-colon-here\n")
            with self.assertRaises(ValueError) as cm:
                hwnorm1.load_sanhw1(path)
            self.assertIn(f"{path}:2", str(cm.exception))
            with self.assertRaises(ValueError):
                norm_prototypes.load_sanhw1_entries(path)

    def test_main_accepts_input_path_argument(self):
        cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as tmp:
            os.chdir(tmp)
            try:
                os.makedirs("conv1")
                os.makedirs("proberrors")
                os.makedirs("normalization")  # staged pipeline dirs (ZIS wiring)
                with open("input.txt", "w", encoding="utf-8") as f:
                    f.write("rAma:MW\n")
                hwnorm1.main(["input.txt"])
                with open("conv1/log.txt", encoding="utf-8") as f:
                    self.assertTrue(f.read().strip())  # timestamp logged
                with open("proberrors/41violation.txt", encoding="utf-8") as f:
                    self.assertEqual(f.read(), "")
            finally:
                os.chdir(cwd)


class TestEvaluateKeyRuleBaseKeys(unittest.TestCase):
    # L5: base_groups accumulated every headword just to count distinct
    # base keys; the reported count must be unchanged after the set swap.

    def test_base_normkeys_count(self):
        entries = [
            ("satva", {"MW"}),
            ("sattva", {"PW"}),
            ("eva", {"MW"}),
            ("evam", {"MW"}),
        ]
        res = norm_prototypes.evaluate_key_rule(
            entries, norm_prototypes.normalize_yaro_dve
        )
        expected = len({hwnorm1c.normalize_key(hw) for hw, _ in entries})
        self.assertEqual(res["base_normkeys"], expected)


class TestSqlInputErrorMessage(unittest.TestCase):
    # L4: error path printed a literal "# n" and a b'…' repr; it must
    # print the real line number as plain text.

    def test_error_reports_real_line_number(self):
        script = os.path.join(SANHW1_DIR, "make_hwnorm1c_sql_input.py")
        with tempfile.TemporaryDirectory() as tmp:
            bad = os.path.join(tmp, "bad.txt")
            out = os.path.join(tmp, "out.txt")
            with open(bad, "w", encoding="utf-8") as f:
                f.write("key1:data1\nno-colon-line\n")
            proc = subprocess.run(
                [sys.executable, script, bad, out],
                capture_output=True, text=True, encoding="utf-8",
            )
            self.assertEqual(proc.returncode, 1)
            self.assertIn("error at line 2", proc.stdout)
            self.assertNotIn("b'", proc.stdout)


if __name__ == "__main__":
    unittest.main()
