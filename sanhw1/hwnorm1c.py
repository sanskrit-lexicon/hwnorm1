# coding: utf-8
""" hwnorm1c.py  
   Feb 25, 2016. Initially, based on hwnorm1_v1c.py used by display
   //www.sanskrit-lexicon.uni-koeln.de/scans/awork/hwnorm/hwnorm1.php
   However, now considered independent.
   Jan 27, 2015
   Feb 22, 2016
   Revised hwnorm1_v1b.py so that 
   records with the same normalized spelling are put on 
   the same line of output.
   Oct 12, 2017. Remove 'fxx' -> 'fx'.  
    There is no sandhi rule for this. It's inclusion was an error.
    ref: https://github.com/sanskrit-lexicon/alternateheadwords/issues/23
   Oct 12, 2017. Add rule 'rxX' -> 'rX', where x is a non-aspirated
     consonant and X is the aspirated form of x.  For instace
     ardDa -> arDa.   Both forms are equivalent, we choose the rX form as
     the normalized form.
   Oct 18, 2017. Revised the 'cC -> C' normalization.
"""
from __future__ import print_function
import re

_RE_C_VOWEL = re.compile(r'([aAiIuUfFxXeEoO])C')
_RE_C_CONS = re.compile(r'([kKgGNcCjJYwWqQRtTdDnpPbBmyrlvhzSsHM])cC')
_RE_HOMORGANIC = re.compile(r'(M)([kKgGNcCjJYwWqQRtTdDnpPbBm])')
# post-r duplication: only a duplicated CONSONANT may collapse (karmma -> karma).
# An unconstrained '.' here also swallowed duplicated non-consonants, e.g.
# 'candraagra' -> 'candragra' and 'Aptor..' -> 'Aptor.', silently corrupting
# the normalized key.  See BUGHUNT-FINDINGS-hwnorm1-05.12.2026.md finding H1.
_RE_RXX = re.compile(r'([r])([kKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzsh])\2')
_RE_RXX_ASP = re.compile(r'r(.)(.)')
_RE_AM_END = re.compile(r'aM$')
_RE_AH_END = re.compile(r'aH$')
_RE_UH_END = re.compile(r'uH$')
_RE_IH_END = re.compile(r'iH$')
_RE_TTR = re.compile(r'ttr')
_RE_ANT_END = re.compile(r'ant$')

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
rxX_helper_data = {
 'k':'K','g':'G',
 'c':'C','j':'J',
 'w':'W','q':'Q',
 't':'T','d':'D',
 'p':'P','b':'B'
}
def rxX_helper(m):
 # m.group(0) == rxX
 x = m.group(1)
 X = m.group(2)
 if (x in rxX_helper_data) and (X == rxX_helper_data[x]):
  return 'r'+X
 else:
  # no change
  return 'r'+x+X

def normalize_key_C(a):
 if 'C' not in a:
  return a
 # X + C -> XcC  (X a vowel)
 a1 = _RE_C_VOWEL.sub(r'\1cC',a)
 # X + cC -> XC  (X a consonant)
 a2 = _RE_C_CONS.sub(r'\1C',a1)
 return a2

def homorganic_nasal(a):
 return _RE_HOMORGANIC.sub(slp_cmp1_helper1,a)

def rxx_rx(a):
 return _RE_RXX.sub(r'\1\2',a)

def rxX_rX(a):
 return _RE_RXX_ASP.sub(rxX_helper,a)

def aM(a):
 return _RE_AM_END.sub('a',a)

def aH(a):
 return _RE_AH_END.sub('a',a)

def uH(a):
 return _RE_UH_END.sub('u',a)

def iH(a):
 return _RE_IH_END.sub('i',a)

def ttr_tr(a):
 return _RE_TTR.sub('tr',a)

def ant_at(a):
 return _RE_ANT_END.sub('at',a)

def normalize_key(a):
 changes = []
 rules = [
  ('Mm',homorganic_nasal),
  ('rxx',rxx_rx),
  ('rxX',rxX_rX),
  ('aM',aM),
  ('aH',aH),
  ('uH',uH),
  ('iH',iH),
  ('ttr',ttr_tr),
  ('ant',ant_at),
  ('cC',normalize_key_C),  

 ]
 for rule in rules:
  code,f = rule
  b = f(a)
  change = (code,b)
  changes.append(change)
  a = b
 return a
 #return changes

def query(sanhwd_norm):
 while True:
    keyin = input('Enter hw (empty to quit): ')
    if keyin == '':
        print("bye")
        break
    normkey = normalize_key(keyin)
    if normkey not in sanhwd_norm:
        print("No match for normalized key ",normkey)
    else:
        for rec in sanhwd_norm[normkey]:
            print("     ",rec)

class Normkey(object):
 def __init__(self,normkey):
  self.normkey = normkey
  self.lines = []

def main():
 import sys
 filein = sys.argv[1]
 fileout = sys.argv[2]
 n = 0
 dnorm={}
 recsout=[]
 with open(filein, encoding='utf-8') as f:
  for line in f:
   n = n + 1
   line = line.rstrip('\r\n')
   (key,dictstr) = line.split(':', 1)
   normkey = normalize_key(key)
   if normkey in dnorm:
    rec = dnorm[normkey]
   else:
    rec = Normkey(normkey)
    recsout.append(rec)
    dnorm[normkey]=rec
   rec.lines.append(line)
 # Loop through recsout, generating output
 with open(fileout, 'w', encoding='utf-8') as fout:
  for rec in recsout:
   outline = ';'.join(rec.lines)
   out = '%s:%s' %(rec.normkey,outline)
   fout.write("%s\n" % out)
 print(n,"lines read from",filein)
 print(len(recsout),"lines written to",fileout)
 dups = [r for r in recsout if len(r.lines)>1]
 print(len(dups),"duplicates found")

if __name__=="__main__":
 main()
