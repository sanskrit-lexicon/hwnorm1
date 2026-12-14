# -*- coding: utf-8 -*-
"""hwnorm1.py

To generate normalization of headwords of sanhw1.txt.
Documentation at https://github.com/sanskrit-lexicon/CORRECTIONS/issues/43.
"""
import argparse
import datetime
import re


def timestamp():
	"""Return the current local timestamp."""
	return datetime.datetime.now()


DEFAULT_SANHW1_PATH = '../CORRECTIONS/sanhw1/sanhw1.txt'


def load_sanhw1(path=DEFAULT_SANHW1_PATH):
	"""Load (word, dicts) tuples from sanhw1.txt.

	Raises ValueError naming path and line number on the first malformed
	(non-blank, colon-less or field-less) line, instead of a bare
	split unpacking error with no location (BUGHUNT L6).
	"""
	output = []
	with open(path, 'r', encoding='utf-8') as fin:
		for lineno, line in enumerate(fin, 1):
			line = line.strip()
			if not line:
				continue
			word, sep, dicts_str = line.partition(':')
			if not sep or not word or not dicts_str:
				raise ValueError(
					f"{path}:{lineno}: expected 'word:dicts' line, got {line!r}"
				)
			output.append((word, dicts_str.split(',')))
	return output


def extract_hw1(headwithdicts):
	"""Return the list of headwords from (word, dicts) tuples."""
	return [word for (word, _dicts) in headwithdicts]


def rchop(thestring, ending):
	"""Remove ending suffix from thestring if present."""
	if thestring.endswith(ending):
		return thestring[:-len(ending)]
	return thestring


# See https://github.com/sanskrit-lexicon/CORRECTIONS/issues/43#issuecomment-65781239
ANU_CONVENTIONS = [
	(1, ["AP90"]),
	(2, ["AP", "BEN", "BOP", "BUR", "CAE", "CCS", "MD", "MW", "MW72", "PW", "PWG", "SCH", "SHS", "STC", "VCP", "WIL", "YAT"]),
	(3, ["SKD", "AP90", "BHS", "WIL", "PW", "PWG", "VCP"]),
	(4, ["YAT"]),
	(5, ["AP", "AP90", "CAE", "CCS", "MD", "MW", "PW", "PWG", "STC"]),
	(6, ["BUR", "MW72", "SHS", "VCP", "WIL", "YAT", "SKD"]),
]

ALLDICTS = [
	"ACC", "CAE", "AP90", "AP", "BEN", "BHS", "BOP", "BUR", "CCS", "GRA",
	"GST", "IEG", "INM", "KRM", "MCI", "MD", "MW72", "MW", "PD", "PE",
	"PGN", "PUI", "PWG", "PW", "SCH", "SHS", "SKD", "SNP", "STC", "VCP",
	"VEI", "WIL", "YAT",
]

CONSONANTS = [
	'k', 'K', 'g', 'G', 'N', 'c', 'C', 'j', 'J', 'Y',
	'w', 'W', 'q', 'Q', 'R', 't', 'T', 'd', 'D', 'n',
	'p', 'P', 'b', 'B', 'm', 'y', 'r', 'l', 'v', 'S', 'z', 's', 'h',
]


def anu(headwithdicts, dictionary, convention):
	"""Extract anusvara/nasal pattern word lists for a dictionary."""
	if convention != 1:
		return
	anuwords = []
	nasalwords = []
	anun = []  # anusvAra+nasal consecutively
	mn = []  # m+nasal consecutively
	with (
		open("conv1/" + dictionary + "_anuwords.txt", "w", encoding="utf-8") as anufile,
		open("conv1/" + dictionary + "_nasalwords.txt", "w", encoding="utf-8") as nasalfile,
		open("conv1/" + dictionary + "_anunwords.txt", "w", encoding="utf-8") as anunfile,
		open("conv1/" + dictionary + "_mnwords.txt", "w", encoding="utf-8") as mnfile,
		open("conv1/log.txt", "a", encoding="utf-8") as log,
	):
		for (word, dicts) in headwithdicts:
			if dictionary not in dicts:
				continue
			if re.search('M[kKgGcCjJwWqQtTdDpPbB]', word):
				anuwords.append(word + ":" + dictionary)
				anufile.write(word + ":" + dictionary + "\n")
			if re.search('[NYRnm][kKgGcCjJwWqQtTdDpPbB]', word):
				nasalwords.append(word + ":" + dictionary)
				nasalfile.write(word + ":" + dictionary + "\n")
			if re.search('M[NYRnm]', word):
				anun.append(word + ":" + dictionary)
				anunfile.write(word + ":" + dictionary + "\n")
			if re.search('[NYRnm][NYRnm]', word):
				mn.append(word + ":" + dictionary)
				mnfile.write(word + ":" + dictionary + "\n")
		print(len(anuwords), "words with anusvAra+consonant pattern.")
		print(len(nasalwords), "words with m+consonant pattern.")
		print(len(anun), "words with anusvAra+nasal pattern.")
		print(len(mn), "words with m+nasal pattern.")
		log.write(f"{dictionary}:{len(anuwords)}:{len(nasalwords)}:{len(anun)}:{len(mn)}\n")


def notinarray(patterns, word):
	"""Return True if none of the regex patterns match word."""
	return not any(re.search(member, word) for member in patterns)


def normduplication(hw_set, word):
	"""Return True if removing post-r consonant duplication yields a known headword."""
	for con in CONSONANTS:
		word = word.replace('r' + con + con, 'r' + con)
	return word in hw_set


def duplicatedlist():
	"""Return all post-r duplicated consonant clusters."""
	output = ["r" + con + con for con in CONSONANTS]
	# See https://github.com/sanskrit-lexicon/hwnorm1/issues/1#issuecomment-158735703
	output.extend(['rkK', 'rgG', 'rcC', 'rjJ', 'rwW', 'rqQ', 'rtT', 'rdD', 'rpP', 'rbB'])
	return output


def normupasarga(hw_set, word):
	"""Return True if stripping a leading upasarga yields a known headword."""
	upasargas = [
		'pr', 'prati', 'praty', 'api', 'parA', 'apa', 'sam', 'saM', 'aBi', 'aBy',
		'anu', 'anv', 'ava', 'nir', 'niH', 'niz', 'dur', 'duH', 'duz', 'vi', 'vy',
		'A', 'ni', 'ny', 'aDi', 'aDy', 'ati', 'aty', 'su', 'sv', 'ut', 'ud', 'ul',
		'pari', 'pary', 'upa',
	]
	for upas in upasargas:
		if re.sub("^" + upas, '', word) in hw_set:
			return True
	return False


def normanusvara(hw_set, word):
	"""Return True if anusvara/duplication/upasarga normalization yields a known headword."""
	word = re.sub('M([kKgG])', r'N\g<1>', word)
	word = re.sub('M([cCjJ])', r'Y\g<1>', word)
	word = re.sub('M([wWqQ])', r'R\g<1>', word)
	word = re.sub('M([tTdD])', r'n\g<1>', word)
	word = re.sub('M([pPbB])', r'm\g<1>', word)
	word = re.sub('M$', 'm', word)
	return (
		word in hw_set
		or normduplication(hw_set, word)
		or normupasarga(hw_set, word)
	)


EXCLUSIONLIST12 = [
	'[sS][aA][M][kKgGcCjJwWqQtTdDpPbB]', 'k[iE][M][kKgGcCjJwWqQtTdDpPbB]',
	'aMk[aA]r', 'BujaMg', 'yaMdin', 'aMtap', 'aMg', 'MDar', 'aMBA', 'Mpac',
	'a[hl]aMk', 'ahaM', 'aMBav', 'h[iu]Mk', 'oMk', 'aMDam', 'annaMBaww',
	'yaMd', 'aMkf', 'apAM', 'dv[Aa]Mdv', 'aMkaz', '[aAiIuU]Mjaya', 'puraMDr',
	'MGuz', 'Mdam', 'Mtud', 'alaM', 'Mgat', 'MBar', 'MpaSy', 'Mk[Aa]r',
	'raTaMt', 'AMpati', 'AMkf', 'AsyaMDa', 'itTaM', 'idaM', 'idAnIM',
	'AMd[aA]', '^IMkf', 'ilIMDr', '[aA]laMkr', 'DvaMjAnu', 'fRaMcaya', 'evaM',
	'EdaM', 'kaM[jdD]', 'kawaMkaw', 'k[Aa]TaM', 'karaMDay', 'p[Aa]raMpar',
	'kAMdiS', 'puM', 'k[Uu]laM', 'ASuMga', 'karRaM', 'kAM', 'kupyaMjara',
	'koyaMpurI', 'kzudraM', 'MDa[my]', 'gAM', 'gomaRiMda', 'svayaMB', 'ciraM',
	'cUMkfta', 'jIvaM', 'tadAnIM', 'timiM', 'naktaM', 'tUzRIM', 'tElaM',
	'zaMDi', 'tv[aA]M', 'daM', 'dayyAM', 'puraMdar', 'dAnaM', 'dAMpaty',
	'devAnAM', 'devIMDiyaka', 'dEnaM', 'dEyAM', 'dyAM', 'druhaMtara',
	'D[Aa]naM', 'DiyaM', 'DarmaM', 'DuMDuM', 'DenuM', 'naraM', 'nikftiM',
	'paRyaM', 'paraM', 'pAMkt', 'putraM', 'p[uO]raM', 'pfTivIM', 'prARaM',
	'bAlaMBawwa', 'B[aA]gaM', 'makzuM', 'mahiM', 'mArtyuM', 'mitaM', 'mftyuM',
	'sAyaM', 'yuDiM', 'rAtriM', 'rATaM', 'lakzmIM', 'lokaM', 'varzaM',
	'v[iE]SvaM', 'vftaM', 'SataM', 'S[aA]truM', 'SayyaM', 'SarDaM', 'SAkaM',
	'SunaM', 'SuBaM', 'SyEnaM', 'samaM', 'samitiM', 'sarvaM', 'sahasraM',
	'sAkaM', 'sAtyaM', 'suKaM', 'sEr[ai]M', 'stanaM', 'sv[aA]yaM', 'svarRaM', 'hUM',
]
EXCLUSIONLIST61 = ['kf$', '^f$', '^[gjdnBnvsh]f$']
EXCLUSIONLIST62 = [
	'[GcjJPtvs]ar$', 'kzar$', 'antar$', 'punar$', 'prAtar', 'ahar$',
	'kmar$', 'vaDar$', 'uzar$', '^UDar$', '^janar$',
]


def conventionviolation(word, dictionary, hw_set, violation41):
	"""Check word against convention 41 and log violations."""
	if dictionary in ("AP", "AP90", "SKD", "VCP") and re.search('[MH]$', word):
		if word.startswith('a') and (word[1:] in hw_set or normanusvara(hw_set, word[1:])):
			return
		if word.startswith('an') and (word[2:] in hw_set or normanusvara(hw_set, word[2:])):
			return
		if word[:-1] not in hw_set and not normanusvara(hw_set, word[:-1]):
			if len(word) >= 2 and word[-2] == "A" and (word[:-2] + "a" in hw_set or normanusvara(hw_set, word[:-2] + "a")):
				return
			if len(word) >= 2 and word[-2:] in ("AH", "aH") and (word[:-2] + "as" in hw_set or normanusvara(hw_set, word[:-2] + "as")):
				return
			if len(word) >= 2 and word[-2:] == "EH" and (word[:-2] + "Es" in hw_set or normanusvara(hw_set, word[:-2] + "Es")):
				return
			print('41', word, dictionary)
			violation41.write(dictionary.lower() + ":" + word + ":" + word + ":n:\n")


def norminflection(hw_set, word):
	"""Return normalized inflection variants present in hw_set."""
	output = []
	word = re.sub('([aA])H$', r'\1', word)
	word = re.sub('([aA])m$', r'\1', word)
	if word in hw_set:
		output.append(word)
	return output


def difflist(outputfile, list1, list2):
	"""Write sorted set difference list1 - list2 to outputfile."""
	diff = sorted(set(list1) - set(list2))
	with open(outputfile, 'w', encoding='utf-8') as fout:
		fout.write("\n".join(diff))


def triming(lst):
	"""Strip whitespace from all items in lst."""
	return [str(member).strip() for member in lst]


def exam(test, control, step, outfile):
	"""Write suspect entries for manual review at a given normalization step."""
	examinableentries = []
	ok = []
	test = sorted(test)
	print("Writing suspect entries to", outfile)
	control_set = set(control)
	test1 = set(test) - control_set
	with open(outfile, 'w', encoding='utf-8') as fout:
		if step == 4:
			for member in test:
				if member in test1:
					if member + "H" in control_set:
						fout.write(member + "H\n")
					elif member + "m" in control_set:
						fout.write(member + "m\n")
					else:
						print("Something is wrong")
						raise SystemExit(1)
					examinableentries.append(member)
				else:
					ok.append(member)
	return [sorted(set(ok)), sorted(set(examinableentries))]


def countlen(hw1_list):
	"""Run staged normalization and write hw1.txt through hw5.txt."""
	hw1_sorted = sorted(hw1_list)
	with open('normalization/hw1.txt', 'w', encoding='utf-8') as hw1file:
		hw1file.write("\n".join(hw1_sorted))
	print("Total entries without normalization are", len(hw1_sorted))

	output = []
	for word in hw1_sorted:
		word = re.sub('N([kKgG])', r'M\g<1>', word)
		word = re.sub('Y([cCjJ])', r'M\g<1>', word)
		word = re.sub('R([wWqQ])', r'M\g<1>', word)
		word = re.sub('n([tTdD])', r'M\g<1>', word)
		word = re.sub('m([pPbB])', r'M\g<1>', word)
		word = re.sub('m([Szs])', r'M\g<1>', word)
		word = re.sub('M$', 'm', word)
		output.append(word)
	hw2 = sorted(set(output))
	print("Total entries with anusvAra normalization are", len(hw2))
	with open('normalization/hw2.txt', 'w', encoding='utf-8') as hw2file:
		hw2file.write("\n".join(hw2))

	duplicates = duplicatedlist()
	singles = ['r' + con for con in CONSONANTS] + ['rK', 'rG', 'rC', 'rJ', 'rW', 'rQ', 'rT', 'rD', 'rP', 'rB']
	output1 = []
	for word in hw2:
		for i in range(len(duplicates)):
			word = word.replace(duplicates[i], singles[i])
		output1.append(word)
	hw3 = sorted(set(output1))
	print("Total entries with duplication normalization are", len(hw3))
	with open('normalization/hw3.txt', 'w', encoding='utf-8') as hw3file:
		hw3file.write("\n".join(hw3))

	output3 = [re.sub('aMt$', 'at', word) if re.search('aMt$', word) else word for word in hw3]
	hw4 = sorted(set(output3))
	with open('normalization/hw4.txt', 'w', encoding='utf-8') as hw4file:
		hw4file.write("\n".join(hw4))
	print("Total entries with 'ant' normalization are", len(hw4))

	exclist = [
		r'^aDi.*m$', 'pUrvam$', 'pUrvakam$', '^a[BD][iy].*m$', '^aMta[rH]',
		'naMtaram$', '^anati', '^an[vu].*m$', 'tum$', '[aA]rTam$',
		'^[ua]pa.*m$', '^at[yi].*m$', 'aSaH$', '^ni[rzH].*m$', '^par[i].*m',
		'^pr[aA].*m$', '^up[aAo].*m', 'sa[nMm].*m$', '^u[td].*m$', '^v[iy].*m$',
		'^y[aA]TA.*m$', '^zw.*m$', '^A.*am$', 'ataH$', 'AH$', 'agr[ae].*m$',
		'ta[mr]am$', '^an[AiIU].*m$', '^ana[BD][iy].*m$', '^ana[vp][ae].*m$',
		'^apra.*m$', '^av[aAio].*m$', '^ayaTA.*m$', '^bahi[rzH].*m$',
		'^bahu.*m$', '^catu[rHz].*m$', 'dv[iy].*m$', 'SiraH$', 'AyAm$',
		'^s[aA].*m$', '[DQ]um$', '^kiM', '^kiya[tc].*m', '^maDye.*m',
		'^nAti.*m$', '^niSc.*m$', '^pAre.*m$', 'dyuH$', '^uccEH.*m$',
		'^yAva[tcd].*m$', '^yaT[Aeo].*m$', '^yat.*m$',
	]
	output4 = []
	for word in hw4:
		if not notinarray(exclist, word) or len(word) < 5:
			output4.append(word)
		else:
			word1 = re.sub('([aAiIuU])H$', r'\g<1>', word)
			word1 = re.sub('([aAiIuU])m$', r'\g<1>', word1)
			output4.append(word1)
	hw5 = sorted(set(output4))
	with open('normalization/hw5.txt', 'w', encoding='utf-8') as hw5file:
		hw5file.write("\n".join(hw5))
	print("Total entries with inflection normalization are", len(hw5))


def difflister():
	"""Generate pairwise diff files for hw1.txt through hw5.txt."""
	stages = []
	for idx in range(1, 6):
		with open(f'normalization/hw{idx}.txt', 'r', encoding='utf-8') as f:
			stages.append(triming(f.readlines()))
	difffiles = [
		('normalization/hw1minushw2.txt', stages[0], stages[1]),
		('normalization/hw2minushw3.txt', stages[1], stages[2]),
		('normalization/hw3minushw4.txt', stages[2], stages[3]),
		('normalization/hw4minushw5.txt', stages[3], stages[4]),
	]
	for outfile, list1, list2 in difffiles:
		difflist(outfile, list1, list2)


def main(argv=None):
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument(
		'sanhw1_path',
		nargs='?',
		default=DEFAULT_SANHW1_PATH,
		help=f"input sanhw1.txt path (default: {DEFAULT_SANHW1_PATH})",
	)
	args = parser.parse_args(argv)
	headwithdicts = load_sanhw1(args.sanhw1_path)
	hw1_set = set(extract_hw1(headwithdicts))
	with open("conv1/log.txt", "a", encoding="utf-8") as log:
		log.write(str(timestamp()) + "\n")
	with open('proberrors/41violation.txt', 'w', encoding='utf-8') as violation41:
		for (word, dicts) in headwithdicts:
			for dictionary in dicts:
				conventionviolation(word, dictionary, hw1_set, violation41)
	# Documented staged pipeline (normalization/readme.md, hwnorm1.sh):
	# anu() feeds conv1/*_anunwords.txt for proberrors.py, countlen() writes
	# normalization/hw1.txt..hw5.txt and difflister() the hw*minushw* diffs.
	# These calls were commented out in the pre-port main(), which is why the
	# committed artifacts froze in 2015 (BUGHUNT M2/M3, GTD ZIS).
	for dictionary in ALLDICTS:
		anu(headwithdicts, dictionary, 1)
	countlen(extract_hw1(headwithdicts))
	difflister()


if __name__ == "__main__":
	main()
