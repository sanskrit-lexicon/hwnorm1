"""Regression tests for GTD ZIS (BUGHUNT M2/M3/M4 closure):

- hwnorm1.main() wires the documented staged pipeline (anu/countlen/difflister)
- proberrors.proberrors() skips dictionaries with no conv1 input file
- link.php upper-cases dictionary codes in generated URLs (M4, live-probed:
  scans/SKDScan/ -> 301/200, scans/skdScan/ -> 404)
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

import hwnorm1
import proberrors


class TestMainPipelineWiring(unittest.TestCase):
    def test_main_emits_staged_and_probe_outputs(self):
        cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as tmp:
            os.chdir(tmp)
            try:
                for d in ("conv1", "proberrors", "normalization"):
                    os.makedirs(d)
                with open("input.txt", "w", encoding="utf-8") as f:
                    f.write("sItA:MW\nrAma:MW,SKD\naMka:SKD\n")
                hwnorm1.main(["input.txt"])
                with open("normalization/hw1.txt", encoding="utf-8") as f:
                    self.assertEqual(f.read().splitlines(), ["aMka", "rAma", "sItA"])
                for name in ("hw2.txt", "hw3.txt", "hw4.txt", "hw5.txt",
                             "hw1minushw2.txt", "hw2minushw3.txt",
                             "hw3minushw4.txt", "hw4minushw5.txt"):
                    self.assertTrue(
                        os.path.exists(os.path.join("normalization", name)), name)
                self.assertTrue(os.path.exists("proberrors/41violation.txt"))
                self.assertTrue(os.path.exists("conv1/MW_anunwords.txt"))
                self.assertTrue(os.path.exists("conv1/SKD_anunwords.txt"))
            finally:
                os.chdir(cwd)


class TestProberrorsSkipMissing(unittest.TestCase):
    def test_missing_input_is_skipped_without_creating_output(self):
        cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as tmp:
            os.chdir(tmp)
            try:
                os.makedirs("conv1")
                os.makedirs("proberrors")
                proberrors.proberrors("ZZZ", 1, mode="w")  # must not raise
                self.assertFalse(os.path.exists("proberrors/anunwords.txt"))
            finally:
                os.chdir(cwd)


@unittest.skipUnless(shutil.which("php"), "php not available")
class TestLinkPhpUppercase(unittest.TestCase):
    def test_dict_codes_uppercased_in_urls(self):
        link_php = os.path.join(ROOT_DIR, "link.php")
        with tempfile.TemporaryDirectory() as tmp:
            fin = os.path.join(tmp, "in.txt")
            fout = os.path.join(tmp, "out.html")
            with open(fin, "w", encoding="utf-8") as f:
                f.write("skd:aMsraM:aMsraM:n:\n")
            proc = subprocess.run(
                ["php", link_php, fin, fout],
                capture_output=True, text=True, encoding="utf-8", check=False)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            with open(fout, encoding="utf-8") as f:
                html = f.read()
            self.assertIn("scans/SKDScan/2013/", html)
            self.assertIn("dict=SKD", html)
            # servepdf contract: key must carry input=slp1, else the server
            # decodes it as hk (its default filterin0) — GTD ZIX.
            self.assertIn("&amp;input=slp1", html)  # &amp; = href-encoded &
            self.assertNotIn("skdScan", html)
            self.assertNotIn("dict=skd", html)

    def test_word_first_legacy_layout(self):
        # proberrors/rxx.txt, 21/61/62violation.txt, anunwords.txt are
        # word:DICT (issue #1): dict must come from field 1, word from field 0.
        link_php = os.path.join(ROOT_DIR, "link.php")
        with tempfile.TemporaryDirectory() as tmp:
            fin = os.path.join(tmp, "in.txt")
            fout = os.path.join(tmp, "out.html")
            with open(fin, "w", encoding="utf-8") as f:
                f.write("akarkkaSa:WIL\naMSasavarRRana:VCP\n")
            proc = subprocess.run(
                ["php", link_php, fin, fout],
                capture_output=True, text=True, encoding="utf-8", check=False)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            with open(fout, encoding="utf-8") as f:
                html = f.read()
            self.assertIn("scans/WILScan/2014/", html)
            self.assertIn("key=akarkkaSa", html)
            self.assertIn("dict=WIL", html)
            self.assertNotIn("dict=akarkkaSa", html)
            self.assertNotIn("%3F", html)  # unknown dict code would yield '?' year


class TestCommittedProberrorsHtml(unittest.TestCase):
    def test_html_row_parity_and_known_dict_links(self):
        proberrors = os.path.join(ROOT_DIR, "proberrors")
        for name in sorted(os.listdir(proberrors)):
            if not name.endswith(".txt.html"):
                continue
            txt = os.path.join(proberrors, name[:-5])
            with open(txt, encoding="utf-8") as f:
                rows = sum(1 for line in f if line.strip())
            with open(os.path.join(proberrors, name), encoding="utf-8") as f:
                html = f.read()
            self.assertEqual(html.count("<tr>"), rows, name)
            self.assertNotIn("%3F", html, name)


if __name__ == "__main__":
    unittest.main()
