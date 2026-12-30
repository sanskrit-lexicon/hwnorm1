"""Probe-lemma assignments for Patel-2016 section TODO conventions (Issue #21).

Patel 2016 ("Normalizing headwords of Cologne digital dictionaries", §TODO)
leaves four conventions open.  Three are operationalised here with the
author's own probe-lemma method (the same probe sets csl-atlas Phase L0 used
for fingerprint dimensions 31-33):

    8  takārānta  (mahat-type, -t / -nt stems)   csl-atlas dim 31
    9  sakārānta  (s-final stems)                csl-atlas dim 32
   10  rephānta   (r-final stems)                csl-atlas dim 33

(ṛ-nipātita, the fourth TODO, still needs a curated lemma list and is not
probed here.)

A dictionary joins an option when it lists any variant form below as a
headword in the repo's own committed sanhw1/sanhw1.txt (headword:dict codes).
Option membership is the union over the probe lemmas, so multi-valued
dictionaries appear under every option they actually use.

Validation: the takārānta probe is checked against Patel 2016's published
महत् sample (p. 7); the exact per-dictionary comparison is printed.

Usage:
    python3 sanhw1/convention_probes.py [sanhw1.txt] [--json] [--selftest]
"""
from __future__ import annotations

import argparse
import json
import os
from collections import defaultdict

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_SANHW1 = os.path.join(REPO_ROOT, "sanhw1", "sanhw1.txt")

#: Option labels (SLP1 probe form + IAST reading).
OPTION_LABELS = {
    "8.1": "-at (mahat)",
    "8.2": "-ant (mahant)",
    "8.3": "-An (mahAn)",
    "8.4": "-Ant (mahAnt)",
    "9.1": "-as (manas)",
    "9.2": "-aH (manaH, visarga)",
    "9.3": "-a (stem)",
    "10.1": "-ar/-r (antar)",
    "10.2": "-aH (antaH, visarga)",
}

#: Convention 8-10 probe sets: {probe lemma: {headword variant: option code}}.
PROBES = {
    8: {
        "name": "takārānta (mahat-type)",
        "lemmas": {
            "mahat": {"mahat": "8.1", "mahant": "8.2", "mahAn": "8.3", "mahAnt": "8.4"},
            "bfhat": {"bfhat": "8.1", "bfhant": "8.2", "bfhAn": "8.3"},
        },
    },
    9: {
        "name": "sakārānta (s-final stems)",
        "lemmas": {
            "manas": {"manas": "9.1", "manaH": "9.2"},
            "tejas": {"tejas": "9.1", "tejaH": "9.2"},
            "payas": {"payas": "9.1", "payaH": "9.2"},
            "yaSas": {"yaSas": "9.1", "yaSaH": "9.2"},
            "Danus": {"Danus": "9.1", "DanuH": "9.2"},
            "cakzus": {"cakzus": "9.1", "cakzuH": "9.2"},
        },
    },
    10: {
        "name": "rephānta (r-final stems)",
        "lemmas": {
            "antar": {"antar": "10.1", "antaH": "10.2"},
            "punar": {"punar": "10.1", "punaH": "10.2"},
            "prAtar": {"prAtar": "10.1", "prAtaH": "10.2"},
            "svar": {"svar": "10.1", "svaH": "10.2"},
        },
    },
}

#: Patel 2016 p. 7, published महत् sample (convention 8 option sets).
PATEL_MAHAT = {
    "8.1": frozenset({"AP", "AP90", "BHS", "BOP", "BUR", "GRA", "INM", "MD", "MW", "MW72",
                      "PUI", "PW", "SHS", "SKD", "VCP", "WIL", "YAT"}),
    "8.2": frozenset({"BEN", "CAE", "CCS", "IEG", "PW", "PWG", "SCH"}),
    "8.3": frozenset({"PE", "PUI", "SKD"}),
    "8.4": frozenset({"STC"}),
}


def _option_sort_key(option):
    """Sort option codes naturally: 8.1 ... 8.4, 9.1 ..., 10.1 ..."""
    return tuple(int(part) for part in option.split("."))


def options_for(convention):
    """Option codes belonging to one convention, in natural order."""
    prefix = f"{convention}."
    return sorted((opt for opt in OPTION_LABELS if opt.startswith(prefix)), key=_option_sort_key)


def load_dict_headwords(path):
    """Return {dict code: set of headwords} from a sanhw1-format file."""
    by_dict = defaultdict(set)
    with open(path, encoding="utf-8") as handle:
        for lineno, raw_line in enumerate(handle, 1):
            line = raw_line.rstrip("\r\n")
            if not line:
                continue
            hw, sep, dictstr = line.rpartition(":")
            if not sep or not hw or not dictstr:
                raise ValueError(
                    f"{path}:{lineno}: expected 'word:dicts' line, got {line!r}"
                )
            for raw_code in dictstr.split(","):
                code = raw_code.strip()
                if code:
                    by_dict[code].add(hw)
    return dict(by_dict)


def detect_options(headwords, lemmas):
    """Return the option codes a dictionary's headword set hits, natural order."""
    options = set()
    for variants in lemmas.values():
        for form, option in variants.items():
            if form in headwords:
                options.add(option)
    return sorted(options, key=_option_sort_key)


def probe_corpus(by_dict):
    """Compute option memberships and per-dictionary hits on a dict->headwords map.

    Returns {"options": {option: [dict codes]},
             "per_dict": {dict code: {"8": [...], "9": [...], "10": [...]}},
             "unprobed": [dict codes with no probe hit in any convention]}.
    """
    members = {
        option: []
        for convention in PROBES
        for option in options_for(convention)
    }
    per_dict = {}
    for code in sorted(by_dict):
        hits = {}
        for convention, spec in PROBES.items():
            hits[str(convention)] = detect_options(by_dict[code], spec["lemmas"])
            for option in hits[str(convention)]:
                members[option].append(code)
        per_dict[code] = hits
    unprobed = sorted(code for code in per_dict if not any(per_dict[code].values()))
    return {"options": members, "per_dict": per_dict, "unprobed": unprobed}


def validate_patel(result):
    """Compare the convention-8 probe with Patel 2016's published महत् sample."""
    expected_by_dict = defaultdict(set)
    for option, codes in PATEL_MAHAT.items():
        for code in codes:
            expected_by_dict[code].add(option)
    rows = []
    shared = exact = 0
    for code in sorted(expected_by_dict):
        expected = expected_by_dict[code]
        observed = set(result["per_dict"].get(code, {}).get("8", []))
        same = observed == expected
        hit = bool(observed & expected)
        shared += hit
        exact += same
        rows.append({
            "dict": code,
            "patel": sorted(expected, key=_option_sort_key),
            "probe": sorted(observed, key=_option_sort_key),
            "shared": hit,
            "exact": same,
        })
    outside = sorted(
        code for code, hits in result["per_dict"].items()
        if hits.get("8") and code not in expected_by_dict
    )
    return {
        "paper_dicts": len(expected_by_dict),
        "shared": shared,
        "exact": exact,
        "outside_paper": outside,
        "rows": rows,
    }


def format_summary(result, validation):
    """Human-readable probe tables + Patel validation."""
    lines = []
    for convention, spec in PROBES.items():
        lines.append(f"== Convention {convention} - {spec['name']} ==")
        for option in options_for(convention):
            codes = result["options"][option]
            label = OPTION_LABELS[option]
            lines.append(f"  {option:5s} {label:24s} n={len(codes):2d}  {' '.join(codes)}")
        lines.append("")
    lines.append("== Convention 8 validation vs Patel 2016 published महत् sample ==")
    lines.append(
        f"  paper-classified dictionaries: {validation['paper_dicts']}; "
        f"shared option: {validation['shared']}/{validation['paper_dicts']}; "
        f"exact option set: {validation['exact']}/{validation['paper_dicts']}"
    )
    for row in validation["rows"]:
        if not row["exact"]:
            lines.append(
                f"  differs: {row['dict']:5s} Patel={'+'.join(row['patel'])} "
                f"probe={'+'.join(row['probe'])}"
            )
    lines.append("  probe-only (outside Patel's sample): " + " ".join(validation["outside_paper"]))
    lines.append("  unprobed dictionaries (no probe hit): " + " ".join(result["unprobed"]))
    return "\n".join(lines)


def selftest():
    """In-memory check of the detection + membership logic (no file I/O)."""
    by_dict = {
        "AP": {"mahat", "manas", "antar"},
        "BEN": {"mahant", "manas", "antaH"},
        "STC": {"mahAnt", "bfhant", "tejaH", "svar"},
        "LEFTOVER": {"somethingElse"},
    }
    result = probe_corpus(by_dict)
    assert result["options"]["8.1"] == ["AP"]
    assert result["options"]["8.2"] == ["BEN", "STC"]
    assert result["options"]["8.4"] == ["STC"]
    assert result["options"]["9.1"] == ["AP", "BEN"]
    assert result["options"]["9.2"] == ["STC"]
    assert result["options"]["9.3"] == []
    assert result["options"]["10.1"] == ["AP", "STC"]
    assert result["options"]["10.2"] == ["BEN"]
    assert result["per_dict"]["STC"]["8"] == ["8.2", "8.4"]
    assert result["unprobed"] == ["LEFTOVER"]
    validation = validate_patel(result)
    assert validation["paper_dicts"] == 25
    assert validation["shared"] == 3  # AP, BEN, STC share an option
    assert validation["exact"] == 2  # STC adds 8.2 (bfhant) beside Patel's 8.4
    print("selftest OK")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("sanhw1", nargs="?", default=DEFAULT_SANHW1)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args(argv)

    if args.selftest:
        selftest()
        return 0

    by_dict = load_dict_headwords(args.sanhw1)
    result = probe_corpus(by_dict)
    validation = validate_patel(result)
    if args.json:
        print(json.dumps(
            {
                "options": result["options"],
                "per_dict": result["per_dict"],
                "unprobed": result["unprobed"],
                "patel_validation": validation,
            },
            indent=2,
            ensure_ascii=False,
        ))
    else:
        print(format_summary(result, validation))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
