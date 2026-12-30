""" make_hwnorm1c_sql_input.py
   Prepare input for hwnorm1c.sqlite
   Jul 17, 2017
"""
import re
import sys


def main():
 filein = sys.argv[1]
 fileout = sys.argv[2]
 n = 0
 with open(filein, encoding='utf-8') as f, open(fileout, 'w', encoding='utf-8') as fout:
  for raw_line in f:
   n = n + 1
   line = raw_line.rstrip('\r\n')
   m = re.search(r'^(.*?):(.*)$',line)
   if not m:
    print("error at line", n, line)
    sys.exit(1)
   (key,data) = (m.group(1),m.group(2))
   fout.write(f'{key}\t{data}\n')
 print(n,"lines read from",filein)


if __name__=="__main__":
 main()
