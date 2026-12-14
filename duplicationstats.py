# -*- coding: utf-8 -*-
"""duplicationstats.py

To generate statistics from conv2/rxx.txt and conv2/21violation.txt.
Documentation at https://github.com/sanskrit-lexicon/hwnorm1/issues/1.
"""
import datetime
import re
from collections import Counter

from hwnorm1 import CONSONANTS, duplicatedlist


def timestamp():
	"""Return the current local timestamp."""
	return datetime.datetime.now()


def _write_pattern_stats(patterns, input_path, output_path):
	"""Count pattern occurrences per dictionary and write summary stats."""
	dupdicts = ["SKD", "VCP", "SHS", "WIL", "YAT", "PD"]
	entries = []
	with open(input_path, 'r', encoding='utf-8') as fin:
		for line in fin:
			# conv2 lines are dict:word:word:n: — dictionary code is field 0
			# (lowercase on disk), headword is field 1 (BUGHUNT M1/L3).
			parts = line.strip().split(':')
			if len(parts) >= 2:
				entries.append((parts[1], parts[0].upper()))
	compiled = [(entry, re.compile(entry)) for entry in patterns]
	per_dict_total = Counter(code for _word, code in entries)
	with open(output_path, 'w', encoding='utf-8') as fout:
		for entry, regex in compiled:
			for dictionary in dupdicts:
				counter = sum(1 for word, d in entries if d == dictionary and regex.search(word))
				total = per_dict_total[dictionary]
				print(entry, "pattern in", dictionary, "dictionary is", counter, "/", total)
				fout.write(f"{entry} pattern in {dictionary} dictionary is {counter} / {total}\n")


def dictdupstats():
	"""Write post-r duplication statistics to conv2/rxxstats.txt."""
	_write_pattern_stats(duplicatedlist(), 'conv2/rxx.txt', 'conv2/rxxstats.txt')


def dictnodupstats():
	"""Write single-consonant after r statistics to conv2/rxstats.txt."""
	rcon = ['r' + con for con in CONSONANTS]
	_write_pattern_stats(rcon, 'conv2/21violation.txt', 'conv2/rxstats.txt')


if __name__ == "__main__":
	dictdupstats()
	dictnodupstats()
