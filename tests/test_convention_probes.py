"""Tests for the Issue #21 convention probe harness (conventions 8-10).

Pins the live probe assignments on sanhw1/sanhw1.txt (470,843 rows, 42 dict
codes) and the option lists documented in readme_old.md, so a corpus
regeneration that changes a probe membership fails here first (same drift
guard pattern as tests/test_doc_counts.py).
"""
import os
import re
import sys
import tempfile
import unittest

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT_DIR, "sanhw1"))

import convention_probes as cp

SANHW1 = os.path.join(ROOT_DIR, "sanhw1", "sanhw1.txt")
README_OLD = os.path.join(ROOT_DIR, "readme_old.md")

EXPECTED_OPTIONS = {
    "8.1": ("ABCH", "AP", "AP90", "ARMH", "BHS", "BOP", "BUR", "GRA", "INM", "LRV", "MD", "MW", "MW72", "NMMB", "PUI", "PW", "SHS", "SKD", "VCP", "WIL", "YAT"),
    "8.2": ("BEN", "CAE", "CCS", "FRI", "IEG", "LAN", "PW", "PWG", "PWKVN", "SCH", "STC"),
    "8.3": ("PE", "PUI", "SKD"),
    "8.4": ("STC",),
    "9.1": ("ABCH", "ACPH", "AP", "AP90", "ARMH", "BEN", "BHS", "BOP", "BUR", "CAE", "CCS", "FRI", "GRA", "IEG", "INM", "LAN", "LRV", "MD", "MW", "MW72", "NMMB", "PE", "PUI", "PW", "PWG", "PWKVN", "SCH", "SHS", "STC", "VCP", "VEI", "WIL", "YAT"),
    "9.2": ("AP", "AP90", "BHS", "IEG", "MW", "SKD", "STC"),
    "9.3": (),
    "10.1": ("ABCH", "ACPH", "AP", "AP90", "ARMH", "BEN", "BOP", "BUR", "CAE", "CCS", "FRI", "GRA", "GST", "INM", "LAN", "LRV", "MD", "MW", "MW72", "PD", "PW", "PWG", "SHS", "SKD", "STC", "VCP", "VEI", "WIL", "YAT"),
    "10.2": ("AP", "FRI", "MW", "MW72", "SKD", "STC"),
}

EXPECTED_UNPROBED = ["ACC", "ACSJ", "KRM", "MCI", "PGN", "SNP"]
EXPECTED_OUTSIDE_PAPER = ["ABCH", "ARMH", "FRI", "LAN", "LRV", "NMMB", "PWKVN"]


class ConventionProbeUnitTest(unittest.TestCase):
    def test_selftest(self):
        cp.selftest()

    def test_options_for_is_natural_order(self):
        self.assertEqual(cp.options_for(8), ["8.1", "8.2", "8.3", "8.4"])
        self.assertEqual(cp.options_for(9), ["9.1", "9.2", "9.3"])
        self.assertEqual(cp.options_for(10), ["10.1", "10.2"])

    def test_detect_options_union(self):
        lemmas = cp.PROBES[8]["lemmas"]
        self.assertEqual(cp.detect_options({"mahat", "bfhant"}, lemmas), ["8.1", "8.2"])
        self.assertEqual(cp.detect_options({"mahAnt", "bfhat"}, lemmas), ["8.1", "8.4"])
        self.assertEqual(cp.detect_options(set(), lemmas), [])

    def test_load_dict_headwords_parses_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "sanhw1.txt")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("mahat:AP,MW\nmanas:AP\n")
            by_dict = cp.load_dict_headwords(path)
        self.assertEqual(by_dict, {"AP": {"mahat", "manas"}, "MW": {"mahat"}})

    def test_load_dict_headwords_rejects_bad_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "sanhw1.txt")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("nocolonline\n")
            with self.assertRaises(ValueError):
                cp.load_dict_headwords(path)


class ConventionProbeLiveCorpusTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.by_dict = cp.load_dict_headwords(SANHW1)
        cls.result = cp.probe_corpus(cls.by_dict)
        cls.validation = cp.validate_patel(cls.result)

    def test_assignments_pinned(self):
        for option, expected in EXPECTED_OPTIONS.items():
            self.assertEqual(tuple(self.result["options"][option]), expected, option)

    def test_unprobed_dicts(self):
        self.assertEqual(self.result["unprobed"], EXPECTED_UNPROBED)

    def test_multivalued_dicts(self):
        self.assertEqual(self.result["per_dict"]["PUI"]["8"], ["8.1", "8.3"])
        self.assertEqual(self.result["per_dict"]["PW"]["8"], ["8.1", "8.2"])
        self.assertEqual(self.result["per_dict"]["SKD"]["8"], ["8.1", "8.3"])
        self.assertEqual(self.result["per_dict"]["STC"]["8"], ["8.2", "8.4"])
        self.assertEqual(self.result["per_dict"]["STC"]["9"], ["9.1", "9.2"])
        self.assertEqual(self.result["per_dict"]["STC"]["10"], ["10.1", "10.2"])
        self.assertEqual(self.result["per_dict"]["SKD"]["9"], ["9.2"])

    def test_patel_validation(self):
        v = self.validation
        self.assertEqual(v["paper_dicts"], 25)
        self.assertEqual(v["shared"], 25)
        self.assertEqual(v["exact"], 24)
        self.assertEqual(v["outside_paper"], EXPECTED_OUTSIDE_PAPER)
        diff = [r for r in v["rows"] if not r["exact"]]
        self.assertEqual([r["dict"] for r in diff], ["STC"])
        self.assertEqual(diff[0]["patel"], ["8.4"])
        self.assertEqual(diff[0]["probe"], ["8.2", "8.4"])

    def test_readme_old_option_lines_match_live_probe(self):
        with open(README_OLD, encoding="utf-8") as handle:
            readme = handle.read()
        for conv in (8, 9, 10):
            section = _readme_section(readme, conv)
            documented = _documented_options(section)
            for option in cp.options_for(conv):
                self.assertIn(option, documented, f"Option {option} missing from readme_old.md")
                self.assertEqual(
                    documented[option],
                    set(self.result["options"][option]),
                    f"readme_old.md Option {option} differs from live probe",
                )


def _readme_section(readme, conv):
    marker = f"# Convention {conv} "
    start = readme.index(marker)
    nxt = re.search(rf"^# Convention {conv + 1} ", readme[start + 1:], re.MULTILINE)
    if nxt:
        return readme[start:start + 1 + nxt.start()]
    end = readme.index("# Analysis of hypothesis - optionwise", start)
    return readme[start:end]


def _documented_options(section):
    out = {}
    parts = re.split(r"^## Option (\d+\.\d+)\s*$", section, flags=re.MULTILINE)
    for i in range(1, len(parts), 2):
        option = parts[i]
        block = parts[i + 1]
        m = re.search(r"^> Dictionaries: (.+)$", block, re.MULTILINE)
        if not m:
            continue
        raw = m.group(1).strip()
        out[option] = set() if raw == "(none)" else {c.strip() for c in raw.split(",") if c.strip()}
    return out


if __name__ == "__main__":
    unittest.main()
