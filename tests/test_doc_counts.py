"""Pin the corpus line-counts claimed in docs/HWNORM1_RESEARCH_AGENDA.md
against the files actually on disk.

Recurring-means-rule (MG 25-12-2026): the agenda's Scope & Ground Truth line
drifted from the corpus silently twice (02-12-2026 counts superseded by the
23-12 census: sanhw1.txt 470,839 -> 470,843; hwnorm1c.txt 407,035 -> 407,034;
hw1/hw5 434,830 -> 470,842 / 389,841 -> 397,657 after the GTD-ZIS
regeneration). A one-off fix is relief, not the answer: this standing test
forces any corpus regeneration to update the agenda in the same PR, or CI
fails here first.
"""
import os
import re
import unittest

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGENDA = os.path.join(ROOT_DIR, "docs", "HWNORM1_RESEARCH_AGENDA.md")

SCOPE_RE = (
    r"`sanhw1/sanhw1\.txt`: ([\d,]+) lines; "
    r"`sanhw1/hwnorm1c\.txt`: ([\d,]+) lines; "
    r"`normalization/hw1\.txt`\u2013`hw5\.txt`: ([\d,]+) \u2192 ([\d,]+) lines"
)


def _newlines(path):
    """Line count identical to `wc -l` (newline bytes), no decoding cost."""
    with open(path, "rb") as f:
        return f.read().count(b"\n")


def _scope_counts():
    with open(AGENDA, encoding="utf-8") as f:
        text = f.read()
    m = re.search(SCOPE_RE, text)
    if m is None:
        raise AssertionError(
            "Scope & Ground Truth count line not found in "
            "docs/HWNORM1_RESEARCH_AGENDA.md in the pinned format "
            "(`sanhw1/sanhw1.txt`: N lines; `sanhw1/hwnorm1c.txt`: N lines; "
            "`normalization/hw1.txt`\u2013`hw5.txt`: N \u2192 N lines)"
        )
    return [int(g.replace(",", "")) for g in m.groups()]


class TestAgendaCorpusCounts(unittest.TestCase):
    def test_scope_line_present(self):
        self.assertEqual(
            len(_scope_counts()), 4,
            "Scope line must pin four counts: sanhw1.txt, hwnorm1c.txt, "
            "hw1.txt, hw5.txt",
        )

    def test_sanhw1_count(self):
        claimed = _scope_counts()[0]
        actual = _newlines(os.path.join(ROOT_DIR, "sanhw1", "sanhw1.txt"))
        self.assertEqual(
            claimed, actual,
            "Agenda Scope sanhw1.txt count is stale - update the doc in the "
            "same PR as the corpus regeneration (live: %d)" % actual,
        )

    def test_hwnorm1c_count(self):
        claimed = _scope_counts()[1]
        actual = _newlines(os.path.join(ROOT_DIR, "sanhw1", "hwnorm1c.txt"))
        self.assertEqual(
            claimed, actual,
            "Agenda Scope hwnorm1c.txt count is stale - update the doc in the "
            "same PR as the corpus regeneration (live: %d)" % actual,
        )

    def test_hw_funnel_counts(self):
        claimed = _scope_counts()[2:]
        actual = [
            _newlines(os.path.join(ROOT_DIR, "normalization", "hw1.txt")),
            _newlines(os.path.join(ROOT_DIR, "normalization", "hw5.txt")),
        ]
        self.assertEqual(
            claimed, actual,
            "Agenda Scope hw1/hw5 counts are stale - update the doc in the "
            "same PR as the corpus regeneration (live: %s)" % actual,
        )


if __name__ == "__main__":
    unittest.main()
