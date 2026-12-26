"""slp_cmp.py
 Sanskrit sorting. Works for both python2 and python3
 Assumes words to be sorted are in slp1 transliteration of Sanskrit
"""
import string
import sys

pyversion2 = (sys.version_info[0] == 2)
# Note 'L' and '|' and 'Z' and 'V' are not present
# Not sure where they go 
tranfrom="aAiIuUfFxXeEoOMHkKgGNcCjJYwWqLQ|RtTdDnpPbBmyrlvSzsh"
tranto = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxy"
# 2026-12-25 tech-debt: `cmp` was a python2 builtin; rebuild it on python3 so
# slp_cmp() keeps the module's py2+py3 contract (it is unreachable from the
# maintained py3 dispatchers, but must not carry a latent NameError).
if not pyversion2:
  def cmp(a, b):
    return (a > b) - (a < b)
# ref: https://stackoverflow.com/questions/41708770/translate-function-in-python-3
if pyversion2:
 trantable = string.maketrans(tranfrom,tranto)
else: #version3 of python
 trantable = str.maketrans(tranfrom,tranto)

def translate_one(a):
 if pyversion2:
  a1 = string.translate(a,trantable)
 else:
  a1 = a.translate(trantable)
 return a1

def slp_cmp(a,b):
 try:
  #a1 = string.translate(a,trantable)
  #b1 = string.translate(b,trantable)
  a1 = translate_one(a)
  b1 = translate_one(b)
 except (AttributeError, TypeError):
  print("slp_cmp error: a=",a,"b=",b)
  sys.exit(1)
 return cmp(a1,b1)

def unused_slp_sorted_python2(keys,keyFcn=None):
 # for slp_cmp to work (namely, string.translate, need array of ascii keys
 newkeys=[]
 for key in keys:
  if keyFcn != None:
   newkey = keyFcn(key)
  else:
   newkey = key
  try:
   newkey = newkey.decode("utf-8").encode("ascii","ignore")
  except (AttributeError, UnicodeError):
   print('slp_sorted_python2 error: key=',key,newkey)
   sys.exit(1)
  newkeys.append(newkey)
 sorted_keys = sorted(newkeys,cmp=slp_cmp)
 return sorted_keys

def slp_sorted_python2(keys,keyFcn=None):
 # for slp_cmp to work (namely, string.translate, need array of ascii keys
 newkeys=[]
 for key in keys:
  if keyFcn != None:
   newkey = keyFcn(key)
  else:
   newkey = key
  try:
   newkey = newkey.decode("utf-8").encode("ascii","ignore")
  except (AttributeError, UnicodeError):
   print('slp_sorted_python2 error: key=',key,newkey)
   sys.exit(1)
  newkeys.append(newkey)
 sorted_keys = sorted(newkeys,cmp=slp_cmp)
 return sorted_keys

def slp_sorted_python3(keys,keyFcn=None):
 if keyFcn == None:
  sorted_keys = sorted(keys,key=lambda x: translate_one(x))
 else:
  sorted_keys = sorted(keys,key=lambda x: translate_one(keyFcn(x)))  
 return sorted_keys

def slp_sorted(keys,keyFcn=None):
 if pyversion2:
  return slp_sorted_python2(keys,keyFcn)
 else:
  return slp_sorted_python3(keys,keyFcn)
