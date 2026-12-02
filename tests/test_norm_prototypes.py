import os
import sys
import unittest

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANHW1_DIR = os.path.join(ROOT_DIR, "sanhw1")
for path in (ROOT_DIR, SANHW1_DIR):
    if path not in sys.path:
        sys.path.insert(0, path)

import hwnorm1c  # noqa: E402
import norm_prototypes  # noqa: E402


class TestNormPrototypes(unittest.TestCase):
    def test_issue_7_attested_vs_unattested(self):
        entries = [
            ("kartf", {"MW", "AP"}),
            ("kartar", {"PW", "PWG"}),
            ("kartA", {"SKD"}),
            ("punar", {"PW"}),
            ("latA", {"SKD"}),
        ]
        res = norm_prototypes.evaluate_issue_7(entries)
        self.assertEqual(res["ar_attested"], [("kartar", "kartf")])
        self.assertEqual(res["ar_unattested"], [("punar", "punf")])
        self.assertEqual(res["aa_attested"], [("kartA", "kartf")])
        self.assertEqual(res["aa_unattested"], [("latA", "latf")])

    def test_issue_10_yaro_dve(self):
        self.assertEqual(norm_prototypes.normalize_yaro_dve("sattva"), "satva")
        self.assertEqual(norm_prototypes.normalize_yaro_dve("puttra"), "putra")
        self.assertEqual(norm_prototypes.normalize_yaro_dve("tattva"), "tatva")
        self.assertEqual(norm_prototypes.normalize_yaro_dve(hwnorm1c.normalize_key("kIrtti")), "kIrti")
        # Intervocalic geminate (followed by vowel, not consonant) must NOT collapse under anaci ca
        self.assertEqual(norm_prototypes.normalize_yaro_dve("uttama"), "uttama")
        self.assertEqual(norm_prototypes.normalize_yaro_dve("anna"), "anna")

    def test_issue_12_am_to_a(self):
        self.assertEqual(norm_prototypes.normalize_am_to_a("vanam"), "vana")
        self.assertEqual(norm_prototypes.normalize_am_to_a("rAma"), "rAma")


if __name__ == "__main__":
    unittest.main()
