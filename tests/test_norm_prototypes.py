import os
import sys
import unittest

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANHW1_DIR = os.path.join(ROOT_DIR, "sanhw1")
for path in (ROOT_DIR, SANHW1_DIR):
    if path not in sys.path:
        sys.path.insert(0, path)

import hwnorm1c
import norm_prototypes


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
        self.assertAlmostEqual(res["ar_metrics"]["precision"], 0.5)
        self.assertAlmostEqual(res["ar_metrics"]["harm_rate"], 0.5)
        self.assertAlmostEqual(res["ar_metrics"]["recall_vs_opt62_f"], 1.0)
        self.assertAlmostEqual(res["ar_metrics"]["f05"], 0.5556)

    def test_compute_f_beta(self):
        self.assertAlmostEqual(norm_prototypes.compute_f_beta(1.0, 1.0, beta=0.5), 1.0)
        self.assertEqual(norm_prototypes.compute_f_beta(0.0, 0.0, beta=0.5), 0.0)
        # F0.5 weights precision higher than recall
        self.assertGreater(
            norm_prototypes.compute_f_beta(0.8, 0.4, beta=0.5),
            norm_prototypes.compute_f_beta(0.4, 0.8, beta=0.5),
        )

    def test_evaluate_key_rule_harm_and_cross_dict(self):
        entries = [
            # Cross-dict-only merge: 'satva' in MW, 'sattva' in PW -> no single dict has both
            ("satva", {"MW"}),
            ("sattva", {"PW"}),
            # Same-dict collision: both 'evam' and 'eva' appear in MW
            ("eva", {"MW"}),
            ("evam", {"MW"}),
        ]
        res10 = norm_prototypes.evaluate_key_rule(entries, norm_prototypes.normalize_yaro_dve)
        self.assertEqual(res10["new_merges_count"], 1)
        self.assertEqual(res10["cross_dict_only_merges"], 1)
        self.assertEqual(res10["same_dict_collision_groups"], 0)
        self.assertAlmostEqual(res10["silver_precision"], 1.0)
        self.assertAlmostEqual(res10["harm_rate"], 0.0)

        res12 = norm_prototypes.evaluate_key_rule(entries, norm_prototypes.normalize_am_to_a)
        self.assertEqual(res12["new_merges_count"], 1)
        self.assertEqual(res12["cross_dict_only_merges"], 0)
        self.assertEqual(res12["same_dict_collision_groups"], 1)
        self.assertAlmostEqual(res12["silver_precision"], 0.0)
        self.assertAlmostEqual(res12["harm_rate"], 1.0)

    def test_issue_12_ap_only_am_to_a_safe_rule(self):
        existing = {"vana", "gam", "aham", "vanam"}
        fn = norm_prototypes.normalize_am_to_a_ap_only

        # AP-only 'vanam' with attested 'vana' counterpart merges.
        self.assertEqual(fn("vanam", {"AP"}, existing), "vana")
        # Cross-dictionary verbs and indeclinables stay untouched.
        self.assertEqual(fn("gam", {"AP", "MW"}, existing), "gam")
        self.assertEqual(fn("aham", {"AP", "MW"}, existing), "aham")
        # AP-only key without a counterpart, or not ending in 'am', is untouched.
        self.assertEqual(fn("vanam", {"AP"}, {"vanam"}), "vanam")
        self.assertEqual(fn("vana", {"AP"}, existing), "vana")

    def test_issue_12_ap_only_rule_on_real_sanhw1(self):
        entries = norm_prototypes.load_sanhw1_entries(
            os.path.join(SANHW1_DIR, "sanhw1.txt")
        )
        by_key = dict(entries)
        self.assertEqual(by_key.get("vanam"), {"AP"})
        self.assertIn("vana", by_key)

        res = norm_prototypes.evaluate_am_to_a_ap_only(entries)
        # ~14,050 AP-only attested pairs; verbs/indeclinables remain protected.
        self.assertGreater(res["changed_count"], 13000)
        self.assertLess(res["changed_count"], 15000)
        self.assertGreater(res["protected_count"], 7000)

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
