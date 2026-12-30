"""sanhw2.py
 Nov 2, 2015
 A variant. Show the first L-number 
 Oct 26, 2014
 Construct merge of all Cologne Sanskrit-Lexicon dictionaries 
   with Sanskrit headwords.
 Merge the raw headwords into one list.
 The output file contains two fields, separated by colon
  hw  =  the headword spelled in SLP1
  dicts = the Cologne dictionary codes having this hw; separated by 'comma'.
 NO spelling normalization is done, though this may be useful in future
 revisions.
 The output is sorted into Sanskrit alphabetical order by headword.
 Nov 28, 2014  Modified to place M+consonant in the order of 
     [homorganic nasal of consonant]+consonant.
     e.g., aMka  would be (for purpose of ordering) thought of as aNka.
     This is when the consonant is among the 5 vargas.  For other consonants
     (  yrlvSzsh), the ordering remains as M.
 Dec 29, 2014. Revised to make the sort faster.
     Checked it gives same result as prior version.
 Apr 13, 2015. Added specialized dictionaries
 Oct 20, 2016.  Use revised key2 format.
   Currently, SKD has extra fields  (see skd/2012/pywork/make_xml.py)
   This program is changed to parse both this (new) format, and the
   old formats
"""
import re
import sys

from slp_cmp import translate_one

# dictyear has all dictionary codes, with the 'year'.
# This 'year' is required to locate the files
# This is a Python dictionary data structure, quite like a PHP associative array
dictyear={"ACC":"2020" , "AE":"2020" , "AP":"2020" , "AP90":"2020",
       "BEN":"2020" , "BHS":"2020" , "BOP":"2020" , "BOR":"2020",
       "BUR":"2020" , "CAE":"2020" , "CCS":"2020" , "GRA":"2020",
       "GST":"2020" , "IEG":"2020" , "INM":"2020" , "KRM":"2020",
       "MCI":"2020" , "MD":"2020" , "MW":"2020" , "MW72":"2020",
       "MWE":"2020" , "PD":"2020" , "PE":"2020" , "PGN":"2020",
       "PUI":"2020" , "PWG":"2020" , "PW":"2020" , "SCH":"2020",
       "SHS":"2020" , "SKD":"2020" , "SNP":"2020" , "STC":"2020",
       "VCP":"2020" , "VEI":"2020" , "WIL":"2020" , "YAT":"2020"}
# sandicts is list of dictionaries with Sanskrit Headwords
# only the 'general' dictionaries are included.
san_en_dicts = ["WIL","YAT","GST","BEN","MW72","AP90","CAE","MD",
               "MW","SHS","BHS","AP","PD"]
san_fr_dicts = ["BUR","STC"]
san_de_dicts = ["PWG","GRA","PW","CCS","SCH"]
san_lat_dicts = ["BOP"]
san_san_dicts = ["SKD","VCP"]
san_spc_dicts = ["INM","VEI","PUI","ACC","KRM","IEG","SNP","PE","PGN","MCI"]
sandicts = san_en_dicts + san_fr_dicts + san_de_dicts + san_lat_dicts +san_san_dicts + san_spc_dicts

def extracthw_mw(filein):
 try:
  with open(filein, encoding="utf-8") as f:
   hws = []
   for raw_line in f:
    line = raw_line.rstrip('\r\n')
    (hw, _dummy1, dummy2) = re.split('\t',line)
    recs = re.split(r';',dummy2)
    firstrec = recs[0]
    (_hcode, L1, _L2) = re.split(r',',firstrec)
    L = L1  # use first L
    hws.append((hw,L))
 except OSError:
  print("ERROR extracthw_mw file not found:",filein)
  sys.exit(1)
 return hws

def old_extracthw(filein):
 try:
  with open(filein, encoding="utf-8") as f:
   hws = []
   L = 0
   for raw_line in f:
    line = raw_line.rstrip('\r\n')
    (_dummy, hw, _dummy2) = re.split(':',line)
    L = L + 1
    hws.append((hw,L))
 except OSError:
  print("ERROR extracthw file not found:",filein)
  sys.exit(1)
 return hws

class HW2:
 def __init__(self,line,n):
  line = line.strip() # remove starting or ending whitespace
  self.line = line
  self.n = n
  parts = re.split(':',line)
  if len(parts) == 5:
   (self.pagecol,self.hw,self.line12,self.L,self.type) = parts
  elif len(parts) == 4:
   (self.pagecol,self.hw,self.line12,self.L) = parts
   self.type='n' # default 'normal'
  elif len(parts) == 3:
   (self.pagecol,self.hw,self.line12) = parts
   self.L = n  # default, line number within hw2 file
   self.type='n'
  else:
   raise ValueError(f"hw2 line {n}: expected 3-5 colon-separated fields, got {len(parts)}: {line!r}")

def init_hw2(filein):
 recs=[]
 #with open(filein,'r') as f:
 with open(filein, encoding='utf-8') as f:
  n = 0
  for line in f:
   n = n + 1
   if not line.strip():
    continue
   rec = HW2(line,n)
   recs.append(rec)
 #print(len(recs),"records from",filein)
 return recs

def extracthw(filein):
 recs = init_hw2(filein)
 hws = [(rec.hw,rec.L) for rec in recs]
 return hws

def addhw(code,d):
 """ Uses global dictyear to locate codehw2.txt file 
 """
 try:
  year = dictyear[code]
 except KeyError:
  print("ERROR dictyear has no code",code)
  sys.exit(1)
 # dirmain example:  PWGScan/2020/  if code == PWG
 dirmain = f"{code}Scan/{year}/"
 # "../../"  due to relative location of this program file
 # Nov 2, 2015.  the 'hws' variable now contains a list of strings,
 # each string having the form 'hw;L', where 'L' is the L-number of the
 # first record containing the given 'hw'.  
 dirbase = "../../" + dirmain
 if code == 'MW': 
  #filein = dirbase + "mwaux/mwkeys/extract_keys_b.txt"
  # revised 2018-11-27
  filein = dirbase + "pywork/mwkeys/extract_keys_b.txt"
  hws = extracthw_mw(filein)
 else:
  # hw2name = pwghw2.txt  for code = PWG
  hw2name = f"{code.lower()}hw2.txt"
  filein = dirbase + "pywork/" + hw2name
  hws = extracthw(filein)
 print(f"{len(hws)} hws extracted from dict {filein}")
  # add these to 'd'
 for (hw0,L) in hws:
  hw = hw0
  curval = f'{code};{L}'  # semi
  if hw not in d:
   d[hw] = [curval]
  else:
   oldvals = d[hw]
   found=False
   for val in oldvals:
    (code1, _L1) = re.split(r';',val)
    if code == code1:
     found=True
   if not found:
    d[hw].append(curval)

slp1_cmp1_helper_data = {
 'k':'N','K':'N','g':'N','G':'N','N':'N',
 'c':'Y','C':'Y','j':'Y','J':'Y','Y':'Y',
 'w':'R','W':'R','q':'R','Q':'R','R':'R',
 't':'n','T':'n','d':'n','D':'n','n':'n',
 'p':'m','P':'m','b':'m','B':'m','m':'m'

}

def slp_cmp1_helper1(m):
 #n = m.group(1) # always M
 c = m.group(2)
 nasal = slp1_cmp1_helper_data[c]
 return (nasal+c)
def slp_cmp1_helper(a):
 a = re.sub(r'(M)([kKgGNcCjJYwWqQRtTdDnpPbBm])',slp_cmp1_helper1,a)
 return a

def sanhw1(fileout):
 # d is a dictionary
 # key is headword
 # value is list of dict codes
 d = {}
 test = False
 if test:
  dicts = ["MW","PW"] # for testing
  print("Testing with dicts=",dicts)
 else:
  print("Using all",len(sandicts),"dictionaries")
  dicts = sandicts
 for code in dicts:
  addhw(code,d)
 # sort hws
 hws = d.keys()
 hwpairs = [(hw,slp_cmp1_helper(hw)) for hw in hws]
 sorted_hwpairs = sorted(hwpairs,key=lambda x: translate_one(x[1]))
 sortedhws = [hw for (hw,hwadj) in sorted_hwpairs]
 # output 
 with open(fileout, "w", encoding="utf-8") as fout:
  for hw in sortedhws:
   codes = sorted(d[hw])
   codestr = ','.join(codes)
   fout.write(f"{hw}:{codestr}\n")
 print(f"{len(hws)} hws written to {fileout}")
if __name__=="__main__":
 fileout = sys.argv[1] # output path
 sanhw1(fileout)

