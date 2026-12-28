<?php
/*
php link.php inputtextfile outputhtmlfile [Briefheader] [Issuenumber]

e.g.

php link.php abnorm.txt abnorm.html Suspect_word_ends 178
*/

$header = '<!DOCTYPE html>
<html>
<head>
      <style>
         table, td {border:1px solid black; padding: 10px;}
      </style>
<!-- Defining UTF-8 as our default character set, so that devanagari is displayed properly. -->
<meta charset="UTF-8">
</head>
<body>
<table>
';

function h($value)
{
	return htmlspecialchars((string)$value, ENT_QUOTES, 'UTF-8');
}

function pdflink($dict, $word)
{
	// servepdf contract (csl-apidev doc/servepdf.md): dict + key + input.
	// Without input= the server defaults to hk (parm.php filterin0='hk'),
	// so SLP1 keys are mis-decoded (GTD ZIX, probed live 14-12-2026).
	$url = 'https://www.sanskrit-lexicon.uni-koeln.de/scans/awork/apidev/servepdf.php?dict='
		. rawurlencode($dict) . '&key=' . rawurlencode($word) . '&input=slp1';
	return '<a href="' . h($url) . '" target="_blank" rel="noopener noreferrer">' . h($dict) . '</a>';
}

function cologne_years()
{
	return array(
		"ACC" => "2014", "AE" => "2014", "AP90" => "2014", "AP" => "2014",
		"BEN" => "2014", "BHS" => "2014", "BOP" => "2014", "BOR" => "2014",
		"BUR" => "2013", "CAE" => "2014", "CCS" => "2014", "GRA" => "2014",
		"GST" => "2014", "IEG" => "2014", "INM" => "2013", "KRM" => "2014",
		"MCI" => "2014", "MD" => "2014", "MW72" => "2014", "MW" => "2014",
		"MWE" => "2013", "PD" => "2014", "PE" => "2014", "PGN" => "2014",
		"PUI" => "2014", "PWG" => "2013", "PW" => "2014", "SCH" => "2014",
		"SHS" => "2014", "SKD" => "2013", "SNP" => "2014", "STC" => "2013",
		"VCP" => "2013", "VEI" => "2014", "WIL" => "2014", "YAT" => "2014",
		"LAN" => "2020", "ARMH" => "2020", "LRV" => "2022", "ABCH" => "2023",
		"ACPH" => "2023", "ACSJ" => "2023", "PWKVN" => "2020", "FRI" => "2025",
		"NMMB" => "2026",
	);
}

function is_dict_code($token)
{
	$years = cologne_years();
	return array_key_exists(strtoupper($token), $years);
}

function Cologne_hrefyear($dict)
{
	$years = cologne_years();
	$key = strtoupper($dict);
	return isset($years[$key]) ? $years[$key] : '?';
}

function webpagelink($dict, $word)
{
	$y = Cologne_hrefyear($dict);
	$url = 'https://www.sanskrit-lexicon.uni-koeln.de/scans/' . rawurlencode($dict) . 'Scan/' . rawurlencode($y)
		. '/web/webtc/indexcaller.php?key=' . rawurlencode($word) . '&input=slp1&output=SktDevaUnicode';
	return '<a href="' . h($url) . '" target="_blank" rel="noopener noreferrer">' . h($word) . '</a>';
}

function linking($fin, $fout, $issuedescription = 'Violation list', $issuenumber = '')
{
	global $header;
	$input = file($fin);
	if ($input === false) {
		fwrite(STDERR, "Error: could not read $fin\n");
		exit(1);
	}
	$input = array_map('trim', $input);
	$outfile = fopen($fout, "w");
	if ($outfile === false) {
		fwrite(STDERR, "Error: could not open $fout for writing\n");
		exit(1);
	}
	fputs($outfile, $header);
	$heading = '<h1>' . h($issuedescription);
	if ($issuenumber !== '') {
		$issueUrl = 'https://github.com/sanskrit-lexicon/hwnorm1/issues/' . rawurlencode($issuenumber);
		$heading .= ' (See <a href="' . h($issueUrl) . '">This issue</a>)';
	}
	$heading .= "</h1>\n";
	fputs($outfile, $heading);
	$counter = 1;
	foreach ($input as $value) {
		if ($value === '' || strpos($value, ':') === false) {
			continue;
		}
		$split = explode(':', $value);
		// Violation files carry lower-case dict codes (hwnorm1.py writes
		// dictionary.lower()), but the Cologne scans tree is case-sensitive:
		// scans/SKDScan/... responds, scans/skdScan/... is 404 (live-probed
		// 14-12-2026, BUGHUNT M4 / GTD ZIS). Upper-case before building URLs.
		// Two legacy layouts exist: dict:word:... (hwnorm1.py writers) and
		// word:DICT (proberrors/rxx.txt, 21/61/62violation.txt, anunwords.txt,
		// see issue #1). Pick dict/word by which field is a dictionary code so
		// the word-first lists do not render swapped links.
		if (is_dict_code($split[0])) {
			$dict = strtoupper($split[0]);
			$word = $split[1];
		} elseif (count($split) > 1 && is_dict_code($split[1])) {
			$word = $split[0];
			$dict = strtoupper($split[1]);
		} else {
			$dict = strtoupper($split[0]);
			$word = isset($split[1]) ? $split[1] : '';
		}
		fputs($outfile, "<tr><td>" . $counter . "</td><td>" . webpagelink($dict, $word) . "</td><td>" . pdflink($dict, $word) . "</td></tr>\n");
		$counter++;
	}
	fputs($outfile, "</table></body></html>");
	fclose($outfile);
	echo "Check $fout for testing.\n";
}

if ($argc < 3) {
	fwrite(STDERR, "Usage: php link.php <inputfile> <outputfile> [description] [issuenumber]\n");
	exit(1);
}

$desc = isset($argv[3]) ? $argv[3] : 'Violation list';
$issue = isset($argv[4]) ? $argv[4] : '';
linking($argv[1], $argv[2], $desc, $issue);
?>
