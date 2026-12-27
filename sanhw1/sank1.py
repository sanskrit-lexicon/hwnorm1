"""sank1.py  Composite list of the full headword spellings (key2).

sanhw1.txt lists key1, the plain search spelling. This program makes the same
kind of list for key2, the spelling that keeps accents, hyphens and other
marks of the printed dictionary (sanskrit-lexicon/COLOGNE#83).

Prior-art: PARTIAL -- sanhw1.py (key1 from the built hw2 files); this reads
<k2> directly from csl-orig, so no local build of the dictionaries is needed.

usage: python sank1.py <csl-orig>/v02 sank1.txt [sank2.txt]

sank1.txt   key2:DICT,DICT
sank2.txt   key2:DICT:L-number,L-number   (optional; one line per dictionary)

key2 is copied as it stands in the digitization. PD is not in csl-orig, and AE,
BOR and MWE have English headwords. ABCH, ACPH, ACSJ and NMMB have no key2. These
eight dictionaries are not included.
"""
import collections
import glob
import os
import re
import sys

from slp_cmp import translate_one

ENGLISH = {'ae', 'bor', 'mwe'}
NO_KEY2 = {'abch', 'acph', 'acsj', 'nmmb'}         # verse text with word lists
META = re.compile(r'<L>([^<]*)<.*?<k1>([^<]*)<k2>([^<]*)')


def read_keys(filein):
    """Yield (L, k1, k2) for each entry of one dictionary."""
    with open(filein, encoding='utf-8') as f:
        for line in f:
            if line.startswith('<L>'):
                m = META.match(line.rstrip('\r\n'))
                if not m:
                    raise ValueError(f'{filein}: unexpected metaline {line!r}')
                yield m.group(1), m.group(2).strip(), m.group(3).strip()


def sort_key(item):
    """Sanskrit alphabetical order of key1, then the exact key2."""
    k2, k1 = item
    return translate_one(k1), k2


def main(dirin, file1, file2=None):
    first_k1 = {}                                   # k2 -> key1 used for sorting
    found = collections.defaultdict(dict)           # k2 -> {code: [L, ...]}
    for path in sorted(glob.glob(os.path.join(dirin, '*', '*.txt'))):
        code = os.path.basename(os.path.dirname(path))
        if os.path.basename(path) != code + '.txt' or code in ENGLISH | NO_KEY2:
            continue
        n = 0
        for lnum, k1, k2 in read_keys(path):
            first_k1.setdefault(k2, k1)
            found[k2].setdefault(code.upper(), []).append(lnum)
            n += 1
        print(f'{code}: {n} entries')
    order = [k2 for k2, _ in sorted(first_k1.items(), key=sort_key)]
    with open(file1, 'w', encoding='utf-8', newline='\n') as f:
        for k2 in order:
            f.write(f"{k2}:{','.join(sorted(found[k2]))}\n")
    print(f'{len(order)} lines written to {file1}')
    if file2:
        with open(file2, 'w', encoding='utf-8', newline='\n') as f:
            for k2 in order:
                for code in sorted(found[k2]):
                    f.write(f"{k2}:{code}:{','.join(found[k2][code])}\n")
        print(f'written {file2}')


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    main(*sys.argv[1:4])
