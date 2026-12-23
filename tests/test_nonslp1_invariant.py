"""H9338 - non-SLP1 pass-through invariant + regex-hygiene lint for sanhw1/hwnorm1c.py.

Two guards over the dots/non-SLP1 key lifecycle (H9338, 23-12-2026):

1. Corpus invariant: the non-SLP1 character multiset of sanhw1/hwnorm1c.txt
   equals that of sanhw1/sanhw1.txt, and every non-SLP1 char of every
   headword passes normalize_key() verbatim (order preserved).
   SLP1 alphabet: aAiIuUfFxXeEoOkKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzshMH
   (the same set pinned by the H1 regression test in test_hwnorm1c.py).

2. Regex hygiene: no compiled regex in sanhw1/hwnorm1c.py carries an
   unconstrained dot outside a character class. Patterns documented as
   dot-safe via their helper table are allowlisted explicitly.

Edit scope (H9338): tests only; NO normalize_key semantics change and NO
hwnorm1c.txt regeneration. The lint walker lives here as a small helper.

Group-line format note (observed on committed data): a hwnorm1c.txt line is
``normkey:`` followed by ``;``-joined ``keypart:dictstr`` entries, e.g.
``aheLat:aheLat:AP,AP90,MW,MW72;aheLant:PW,PWG``. The ORIGINAL keyparts ride
along on every group line; grouping may collapse two originals onto one
normkey (aheLant -> aheLat), so the invariant is asserted over the original
keyparts of both files, not over the normkey column alone.
"""

import ast
import os
import re
import sys
import tempfile
import unittest
from collections import Counter

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SANHW1_DIR = os.path.join(ROOT_DIR, "sanhw1")
for path in (ROOT_DIR, SANHW1_DIR):
    if path not in sys.path:
        sys.path.insert(0, path)

import hwnorm1c  # noqa: E402

SANHW1_TXT = os.path.join(SANHW1_DIR, "sanhw1.txt")
HNORM1C_TXT = os.path.join(SANHW1_DIR, "hwnorm1c.txt")
HNORM1C_PY = os.path.join(SANHW1_DIR, "hwnorm1c.py")

SLP1_CHARS = set("aAiIuUfFxXeEoOkKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzshMH")


def _iter_sanhw1_keys():
    """Yield the key part (before the first ':') of every sanhw1.txt row."""
    with open(SANHW1_TXT, encoding="utf-8") as f:
        for line in f:
            yield line.rstrip("\n").split(":", 1)[0]


def _iter_hwnorm1c_original_keys():
    """Yield every original keypart carried on hwnorm1c.txt group lines."""
    with open(HNORM1C_TXT, encoding="utf-8") as f:
        for line in f:
            _, rest = line.rstrip("\n").split(":", 1)
            for entry in rest.split(";"):
                yield entry.split(":", 1)[0]


def _non_slp1(s):
    """The subsequence of s's characters outside the SLP1 alphabet, in order."""
    return [ch for ch in s if ch not in SLP1_CHARS]


# --- regex-hygiene lint helper (H9338) ----------------------------------------

# Patterns explicitly documented as dot-safe only via their helper table:
# r(.)(.) matches any two chars after r, but rxX_helper() keeps the rewrite
# only when the captured pair is a key of rxX_helper_data (an aspirate pair),
# so no unconstrained dot can ever fire a rewrite. Any new dot-carrying
# pattern must either avoid unconstrained dots or land here WITH the helper
# argument spelled out.
DOT_SAFE_PATTERNS = {
    r"r(.)(.)": "rxX_helper validates the captured pair against rxX_helper_data",
}


def _has_unconstrained_dot(pattern):
    """True if pattern contains a '.' outside any [...] class, unescaped.

    Simple char-class-aware scan; sufficient for the literal r-string
    patterns this module pins (no lookaheads, no comments, no {,n} forms).
    """
    in_class = False
    escaped = False
    for ch in pattern:
        if escaped:
            escaped = False
            continue
        if ch == "\\":
            escaped = True
            continue
        if in_class:
            if ch == "]":
                in_class = False
            continue
        if ch == "[":
            in_class = True
            continue
        if ch == ".":
            return True
    return False


def _compiled_regex_patterns(src_text):
    """(pattern, lineno) for every re.compile(...) call in src_text.

    A non-literal first argument yields (None, lineno): an unverifiable
    pattern is a hygiene offender by default.
    """
    out = []
    for node in ast.walk(ast.parse(src_text)):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "compile"
            and node.args
        ):
            arg = node.args[0]
            if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                out.append((arg.value, node.lineno))
            else:
                out.append((None, node.lineno))
    return out


def _hygiene_offenders(src_text):
    """Compiled patterns violating the unconstrained-dot rule, with lines."""
    offenders = []
    for pattern, lineno in _compiled_regex_patterns(src_text):
        if pattern is None or (pattern not in DOT_SAFE_PATTERNS and _has_unconstrained_dot(pattern)):
            offenders.append((pattern, lineno))
    return offenders


class TestNonslp1PassthroughInvariant(unittest.TestCase):
    def test_corpus_nonslp1_passthrough_invariant(self):
        """(1) Corpus invariant: non-SLP1 multiset equality + verbatim pass-through."""
        sanhw1_keys = list(_iter_sanhw1_keys())
        hwnorm1c_keys = list(_iter_hwnorm1c_original_keys())

        # Structural pairing: grouping must preserve every original row.
        self.assertEqual(
            len(hwnorm1c_keys),
            len(sanhw1_keys),
            "hwnorm1c.txt group lines carry a different number of original "
            "keyparts than sanhw1.txt has rows",
        )

        # Multiset invariant over non-SLP1 characters.
        ms_sanhw1 = Counter(ch for k in sanhw1_keys for ch in _non_slp1(k))
        ms_hwnorm1c = Counter(ch for k in hwnorm1c_keys for ch in _non_slp1(k))
        self.assertEqual(
            ms_sanhw1,
            ms_hwnorm1c,
            "non-SLP1 character multiset differs between sanhw1/sanhw1.txt "
            "and sanhw1/hwnorm1c.txt",
        )

        # Verbatim pass-through: every non-SLP1 char of every headword
        # survives normalize_key() unchanged and in order (H1 regression
        # class: Aptor.. was once silently dropped).
        violations = []
        for key in sanhw1_keys:
            src = _non_slp1(key)
            if not src:
                continue
            if _non_slp1(hwnorm1c.normalize_key(key)) != src:
                violations.append(key)
        self.assertEqual(
            violations,
            [],
            "normalize_key() altered or dropped non-SLP1 characters in: %r" % (violations[:10],),
        )


class TestRegexHygiene(unittest.TestCase):
    def test_regex_hygiene_no_unconstrained_dots(self):
        """(2) Hygiene: no unconstrained dot outside a class in hwnorm1c.py.

        Negative control: a scratch copy carrying _RE_RXX_ASP = r'r(..)'
        (unconstrained dots, no helper-table defence in the pattern itself)
        must trip the same lint.
        """
        with open(HNORM1C_PY, encoding="utf-8") as f:
            src = f.read()

        offenders = _hygiene_offenders(src)
        self.assertEqual(
            offenders,
            [],
            "unconstrained dots outside character classes in hwnorm1c.py "
            "(pattern, line): %r" % (offenders,),
        )

        # Negative control on a scratch copy (temp dir; repo untouched).
        bad = src.replace(
            r"_RE_RXX_ASP = re.compile(r'r(.)(.)')",
            r"_RE_RXX_ASP = re.compile(r'r(..)')",
        )
        self.assertNotEqual(bad, src, "negative-control mutation did not apply")
        with tempfile.TemporaryDirectory() as tmp:
            scratch = os.path.join(tmp, "hwnorm1c_scratch.py")
            with open(scratch, "w", encoding="utf-8") as f:
                f.write(bad)
            with open(scratch, encoding="utf-8") as f:
                scratch_src = f.read()
        scratch_offenders = _hygiene_offenders(scratch_src)
        self.assertTrue(
            any(p == r"r(..)" for p, _ in scratch_offenders),
            "scratch copy with unconstrained dot did NOT trip the hygiene "
            "lint (found: %r)" % (scratch_offenders,),
        )


if __name__ == "__main__":
    unittest.main()
