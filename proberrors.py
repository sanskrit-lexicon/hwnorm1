# -*- coding: utf-8 -*-
"""proberrors.py

To generate list of potential errors from output of hwnorm1.py.
"""
import os
import re

ALLDICTS = [
	"ACC", "CAE", "AP90", "AP", "BEN", "BHS", "BOP", "BUR", "CCS", "GRA",
	"GST", "IEG", "INM", "KRM", "MCI", "MD", "MW72", "MW", "PD", "PE",
	"PGN", "PUI", "PWG", "PW", "SCH", "SHS", "SKD", "SNP", "STC", "VCP",
	"VEI", "WIL", "YAT",
]
ANULIST = ["paMqita", "annaMBa", "laMk", "aMkar"]

_ANUN_EXCLUSION_RE = re.compile(
	r'(?:[sS][aA]M[NYRnm]|Mmany[aA]H*|k[Ei]M[NYRmn]|puM[NYRmn]|idaM[NYRmn]'
	r'|AMniDi|ahaM[NYRmn]|sAyaM[NYRmn]|svayaM[NYRmn]|AnAM[NYRmn]|apAM[NYRmn]'
	r'|[iE]raM[NYRmn]|alaM[NYRmn]|evaM[NYRmn]|MmAnin|AMnetf)'
)


def proberrors(dictionary, convention, mode="a"):
	"""Filter convention 1 anunwords for a dictionary into proberrors/anunwords.txt.

	mode="w" truncates the output first (use for the first dictionary of a
	run, so a re-run does not duplicate every row — BUGHUNT L2); later
	dictionaries of the same run append with mode="a".
	"""
	if convention != 1:
		return
	input_path = "conv1/" + dictionary + "_anunwords.txt"
	if not os.path.exists(input_path):
		print(dictionary, "skipped: no", input_path)
		return
	counter1 = 0
	with (
		open(input_path, encoding="utf-8") as fin_anun,
		open("proberrors/anunwords.txt", mode, encoding="utf-8") as fout_anun,
	):
		for line in fin_anun:
			if not _ANUN_EXCLUSION_RE.search(line):
				fout_anun.write(line)
				counter1 += 1
	print(dictionary, counter1, "entries written to proberrors/anunwords.txt")


if __name__ == "__main__":
	for index, dictionary in enumerate(ALLDICTS):
		proberrors(dictionary, 1, mode="w" if index == 0 else "a")
