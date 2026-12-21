from cross import *
import fitz
doc=fitz.open(next(Path('rendered').glob('*.pdf')))
def slug(v):
 return re.sub(r'[\s\-‐‑–（）()“”"；:：*／/，、。,;．’‘‐·#<>℃°]', '',str(v or '').lower())
xls=openpyxl.load_workbook(work/targetname)
print('display')
from book import hidden
txall=slug('\n'.join(x.get_text()for x in doc))
for si,sh in enumerate(xls):
 misses=[]
 for c in sh._cells.values():
  if c.column in hidden[si] or not c.value or str(c.value).strip()=='—':continue
  if slug(c.value)not in txall:misses.append(c)
 print(si,len(misses),Counter(c.column_letter for c in misses),[(c.coordinate,slug(c.value)[:28]) for c in misses[:7]])
 print('headers', [c.value for c in sh[1]if c.value and c.column not in hidden[si] and slug(c.value) not in txall])
bad=set()
for arr,z,x,a,b,ban in ruleitems:
 for ref in arr[11].splitlines():
  if '.json#'not in ref: continue
  name,ptr=ref.split('#')
  d=p2.j[name.removesuffix('.schema.json')]
  try:
   for k in ptr.lstrip('/').split('/'):d=d[k]if type(d)==dict else d[int(k)]
  except:bad.add((x,a,ref))
print('rule bad',len(bad),list(bad)[:8])
print('rules csv',len(seenrules))
print('machine', Counter(z['r'][11]for z in mains))
print('ids',[(n,old_label(n),orows[n][6],orows[n][7],orows[n][8])for n in permdiffs])
