import io
import os
import sys
import unittest

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANHW1_DIR = os.path.join(ROOT_DIR, "sanhw1")
for path in (ROOT_DIR, SANHW1_DIR):
    if path not in sys.path:
        sys.path.insert(0, path)

import hwnorm1c
import slp_cmp

import hwnorm1


class TestHwnorm1c(unittest.TestCase):
    def test_homorganic_nasal(self):
        self.assertEqual(hwnorm1c.normalize_key("aMka"), "aNka")
        self.assertEqual(hwnorm1c.normalize_key("aMca"), "aYca")
        self.assertEqual(hwnorm1c.normalize_key("aMwa"), "aRwa")
        self.assertEqual(hwnorm1c.normalize_key("aMta"), "anta")
        self.assertEqual(hwnorm1c.normalize_key("aMpa"), "ampa")

    def test_post_r_duplication_and_aspiration(self):
        self.assertEqual(hwnorm1c.normalize_key("karmma"), "karma")
        self.assertEqual(hwnorm1c.normalize_key("ardDa"), "arDa")
        self.assertEqual(hwnorm1c.normalize_key("arkKa"), "arKa")

    def test_endings_and_clusters(self):
        self.assertEqual(hwnorm1c.normalize_key("rAmaM"), "rAma")
        self.assertEqual(hwnorm1c.normalize_key("rAmaH"), "rAma")
        self.assertEqual(hwnorm1c.normalize_key("guruH"), "guru")
        self.assertEqual(hwnorm1c.normalize_key("kaviH"), "kavi")
        self.assertEqual(hwnorm1c.normalize_key("puttra"), "putra")
        self.assertEqual(hwnorm1c.normalize_key("gacCant"), "gacCat")

    def test_c_ch_normalization(self):
        self.assertEqual(hwnorm1c.normalize_key("aCa"), "acCa")
        self.assertEqual(hwnorm1c.normalize_key("arcCa"), "arCa")


    def test_rxx_collapses_only_doubled_consonants(self):
        # Duplicated consonants after r still collapse ...
        self.assertEqual(hwnorm1c.normalize_key("karmma"), "karma")
        self.assertEqual(hwnorm1c.normalize_key("arwwa"), "arwa")
        # ... but duplicated VOWELS / punctuation must survive (regression H1,
        # BUGHUNT-FINDINGS-hwnorm1-05.12.2026.md): these were silently dropped.
        self.assertEqual(hwnorm1c.normalize_key("candraagra"), "candraagra")
        self.assertEqual(hwnorm1c.normalize_key("vastraanta"), "vastraanta")
        self.assertEqual(hwnorm1c.normalize_key("tariirE"), "tariirE")
        self.assertEqual(hwnorm1c.normalize_key("Aptor.."), "Aptor..")

    def test_cli_regeneration_reproduces_committed_hwnorm1c_txt(self):
        # Shipped-artifact parity guard (H9385): running the CLI over the
        # committed sanhw1.txt must reproduce the committed hwnorm1c.txt
        # byte-for-byte, so any future refactor or style fix of hwnorm1c.py
        # that changes normalization behavior fails here.
        import filecmp
        import subprocess
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            out = os.path.join(tmpdir, "hwnorm1c.txt")
            subprocess.run(
                [sys.executable, os.path.join(SANHW1_DIR, "hwnorm1c.py"),
                 os.path.join(SANHW1_DIR, "sanhw1.txt"), out],
                check=True, capture_output=True, text=True,
            )
            self.assertTrue(
                filecmp.cmp(out, os.path.join(SANHW1_DIR, "hwnorm1c.txt"),
                            shallow=False),
                "hwnorm1c.py output differs from committed sanhw1/hwnorm1c.txt",
            )


class TestSlpCmp(unittest.TestCase):
    def test_sanskrit_alphabetical_order(self):
        words = ["ha", "ka", "a", "A", "Sa"]
        self.assertEqual(slp_cmp.slp_sorted(words), ["a", "A", "ka", "Sa", "ha"])


class TestHwnorm1Helpers(unittest.TestCase):
    def test_norminflection_does_not_error(self):
        hw_set = {"rAma", "sItA"}
        self.assertEqual(hwnorm1.norminflection(hw_set, "rAmaH"), ["rAma"])
        self.assertEqual(hwnorm1.norminflection(hw_set, "rAmam"), ["rAma"])
        self.assertEqual(hwnorm1.norminflection(hw_set, "unknown"), [])

    def test_conventionviolation_short_word_no_index_error(self):
        buf = io.StringIO()
        hwnorm1.conventionviolation("H", "AP", set(), buf)
        self.assertIn("ap:H:H:n:", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
