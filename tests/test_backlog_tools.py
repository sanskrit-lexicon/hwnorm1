import os
import sys
import tempfile
import unittest

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANHW1_DIR = os.path.join(ROOT_DIR, "sanhw1")
for path in (ROOT_DIR, SANHW1_DIR):
    if path not in sys.path:
        sys.path.insert(0, path)

import diachronic_rxx  # noqa: E402
import examine4_dcs_audit  # noqa: E402
import jaccard_collapse  # noqa: E402
import norm_prototypes  # noqa: E402
import proberrors_explorer  # noqa: E402
import sample_gold_400  # noqa: E402
import stage_funnel  # noqa: E402


class TestBacklogTools(unittest.TestCase):
    def test_cohens_kappa_and_gold_scoring(self):
        self.assertAlmostEqual(
            sample_gold_400.cohens_kappa(["true_variant", "false_merge"], ["true_variant", "false_merge"]),
            1.0,
        )
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as tf:
            tf.write(
                "sample_id,issue,stratum,form_a,form_b,normkey,dicts_a,dicts_b,colliding_dicts,"
                "annotator1_label,annotator2_label,adjudicated_label,notes\n"
                "HWN-G001,issue_12_am_to_a,same_dict_collision,evam,eva,eva,MW,MW,MW,"
                "false_merge,false_merge,false_merge,\n"
                "HWN-G002,issue_10_yaro_dve,cross_dict_only,sattva,satva,satva,PW,MW,,"
                "true_variant,true_variant,true_variant,\n"
            )
            path = tf.name
        try:
            res = sample_gold_400.score_annotated_csv(path)
            self.assertEqual(res["double_annotated"], 2)
            self.assertAlmostEqual(res["cohens_kappa"], 1.0)
            self.assertAlmostEqual(res["precision"], 1.0)
            self.assertAlmostEqual(res["recall"], 1.0)
        finally:
            os.unlink(path)

    def test_conditioned_rules(self):
        self.assertTrue(norm_prototypes.is_conditioned_ar_stem("kartar"))
        self.assertTrue(norm_prototypes.is_conditioned_ar_stem("aMSIkar"))
        self.assertFalse(norm_prototypes.is_conditioned_ar_stem("antar"))
        self.assertFalse(norm_prototypes.is_conditioned_ar_stem("punar"))
        self.assertEqual(norm_prototypes.normalize_yaro_dve_guarded("sattva"), "satva")
        self.assertEqual(norm_prototypes.normalize_yaro_dve_guarded("akarmasannyAsin"), "akarmasannyAsin")

    def test_examine4_dcs_audit(self):
        res = examine4_dcs_audit.audit_examine4(
            ["aBavaH", "xyzabH"],
            ["rAmaH", "kaviH", "devas"],
            {"aBava", "rAma", "kavi"},
            dcs_lemmas={"aBava", "rAma"},
        )
        self.assertEqual(res["examine4"]["n"], 2)
        self.assertEqual(res["examine4"]["dcs_attested"], 1)
        self.assertAlmostEqual(res["examine4"]["dcs_attestation_rate"], 0.5)

    def test_diachronic_rxx_and_stage_funnel_and_jaccard(self):
        entries = [
            ("karmma", {"WIL"}),
            ("karma", {"AP"}),
            ("aMka", {"MW", "PW"}),
            ("aNka", {"MW"}),
        ]
        rxx = diachronic_rxx.compute_diachronic_rxx(entries)
        self.assertIn("pearson_r_year_vs_rxx_rate", rxx)
        stages = stage_funnel.compute_stage_metrics(entries)
        self.assertEqual(len(stages), 5)
        jac = jaccard_collapse.compute_jaccard_deltas(entries, target_dicts=["MW", "PW"])
        self.assertEqual(len(jac["top_pairs"]), 1)

    def test_proberrors_explorer_parser(self):
        with tempfile.TemporaryDirectory() as tmp:
            p1 = os.path.join(tmp, "12violation.txt")
            with open(p1, "w", encoding="utf-8") as f:
                f.write("mw:aMBikA:aMBikA:n:\n")
            data = proberrors_explorer.parse_violation_files(tmp)
            self.assertEqual(data["total_records"], 1)
            self.assertEqual(data["dict_counts"]["MW"], 1)


if __name__ == "__main__":
    unittest.main()
