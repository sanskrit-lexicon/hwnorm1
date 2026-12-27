"""Tests for sanhw1/sank1.py (composite list of key2, COLOGNE issue 83)."""
import os
import sys

import pytest

SANHW1_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sanhw1')
if SANHW1_DIR not in sys.path:
    sys.path.insert(0, SANHW1_DIR)

import sank1


def write_dict(root, code, lines):
    folder = root / code
    folder.mkdir()
    (folder / f'{code}.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')


def test_composite(tmp_path):
    src = tmp_path / 'v02'
    src.mkdir()
    write_dict(src, 'mw', ['<L>1<pc>1,1<k1>agni<k2>agni/<e>1', 'body', '<LEND>',
                           '<L>2<pc>1,1<k1>a<k2>a<h>1<e>1', '<LEND>',
                           '<L>3<pc>1,1<k1>a<k2>a<h>2<e>1', '<LEND>'])
    write_dict(src, 'pw', ['<L>7<pc>1-001-a<k1>agni<k2>agni/', '<LEND>'])
    write_dict(src, 'ae', ['<L>1<pc>1<k1>fire<k2>fire', '<LEND>'])
    write_dict(src, 'abch', ['<L>1<pc>5', '<LEND>'])
    out1, out2 = tmp_path / 'sank1.txt', tmp_path / 'sank2.txt'
    sank1.main(str(src), str(out1), str(out2))
    assert out1.read_text(encoding='utf-8') == 'a:MW\nagni/:MW,PW\n'
    assert out2.read_text(encoding='utf-8') == 'a:MW:2,3\nagni/:MW:1\nagni/:PW:7\n'


def test_unexpected_metaline(tmp_path):
    src = tmp_path / 'v02'
    src.mkdir()
    write_dict(src, 'mw', ['<L>1<pc>1,1<k1>agni'])
    with pytest.raises(ValueError):
        sank1.main(str(src), str(tmp_path / 'sank1.txt'))


def test_committed_list_is_well_formed():
    seen = set()
    with open(os.path.join(SANHW1_DIR, 'sank1.txt'), encoding='utf-8') as f:
        for line in f:
            key2, codes = line.rstrip('\n').split(':')
            assert codes.split(',') == sorted(set(codes.split(',')))
            assert key2 not in seen
            seen.add(key2)
    assert len(seen) > 600000
