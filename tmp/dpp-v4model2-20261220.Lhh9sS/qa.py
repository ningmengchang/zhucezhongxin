from cross import *
from book import hidden,titles
from tryval import run
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from openpyxl.utils import get_column_letter as cl
import shutil
p=work/targetname
assert hashlib.sha256(qv4.read_bytes()).hexdigest()=='f271029d12e45f13021c6d3653434a3813171237081e512307315f77dfd1ade6'
assert p2.sha=='b909056e9f54c06929662963573666a456eccca0421be63a367cc7ce24dd7648'
with ZipFile(p) as z:
 assert z.testzip()is None
 for k in z.namelist():
  if k.endswith(('.xml','.rels')):
   txt=z.read(k).decode('utf-8')
   ET.fromstring(txt)
   for tag in ['3.4','1.0.0','#REF!','/home/ningmengchang/', '/tmp/', 'file:///', '第199行','字段171','171个字段','第198行','工程化3','access_token','password=']:
    assert tag not in txt,(tag,k)
book=openpyxl.load_workbook(p)
assert book.sheetnames==titles
assert [(sh.max_row,sh.max_column)for sh in book]==[(84,30),(92,10),(676,14),(137,21),(145,18)]
sh,sd,sr,sc,sp=book
md=list(sh.values)[1:]
assert len(set(r[0]for r in md))==len(set(r[5]for r in md))==len(set(r[20]for r in md))==83
assert set(root(r[20])for r in md)==p2.keys
assert all(r[20][2:]in NEW for r in md)
assert {r[0]for r in list(sc.values)[1:133]}==set(range(2,134))
for n,o in orows.items():
 for j,c in [(6,6),(8,7),(10,8),(12,9),(14,10),(16,11),(18,14)]:
  assert (sc.cell(n,j).value or '')==o[c],(n,j,sc.cell(n,j).value,o[c])
 assert set(re.findall(r'第(\d+)行',sc.cell(n,4).value or ''))=={str(z['i'])for z in mapped[n]},n
 if o[4]:
  assert o[4] in sc.cell(n,2).comment.text
  for z in mapped[n]:
   assert z['k'] in sc.cell(n,3).value
   assert z['x'] in sc.cell(n,20).value
assert all(sc.cell(n,5).value=='披露权限调整'for n in [88,99,104])
assert [n for n in range(2,138)if sc.cell(n,5).value=='披露权限调整']==[88,99,104]
assert all(sh.cell(i,14).value.startswith('RES3') for i in [73,76,78])
assert {n[2]for n in list(sc.values)[133:]}==set(newid)
assert len({r[9] for r in list(sp.values)[1:] if r[9]})==132
assert {r[3]for r in list(sp.values)[1:]if r[3]}==set(ordered)
assert {r[4].removeprefix('$.') for r in list(sr.values)[1+len(info):]}==set(NEW)
assert len([r for r in list(sr.values)[1+len(info):] if r[6]=='禁填'])==9
assert len([r for r in list(sd.values)[1:]if r[1]=='官方 TTL 词表'])==77
assert all(all(code in byname[q]['r'][16] for code in ALG) for q in DOCS)
assert all(c in byname[CRM]['r'][16]for c in unitlist[urg[CRM]])
assert sum(z['sample']=='工程示例'for z in mains)==5
for nr,r in enumerate(md,2):
 assert all(r[n]not in (None,'') for n in [3,4,5,6,10,11,12,13,14,17,18,19,20,21,25,28])
 assert 'http'not in (r[15]or'')
 assert '1.0.0'not in str(r)
 x=r[20][2:];f=root(x)
 assert r[13].startswith(view(f).upper())
 assert set(map(int,str(r[29]).split('、'))) == set(origins[r[5]]) if r[29] else not origins[r[5]]
 assert sh.cell(nr,5).hyperlink.location.rsplit('!',1)[1]=='B'+str(byname[r[5]]['comp'])
 assert sp[sh.cell(nr,8).hyperlink.location.split('!')[-1]].value==r[5]
 assert sr[sh.cell(nr,21).hyperlink.location.split('!')[-1]].value==r[20]
 for w in r[28].splitlines():
  if '.json#' in w:
   fn,pt=w.split('#')
   d=json.loads(p2.z.read(fn))
   for seg in pt.split('/')[1:]:d=d[seg]if isinstance(d,dict)else d[int(seg)]
  if '.ttl L'in w:
   fn,lineid=w.split(' L')
   assert 0<int(lineid)<=len(p2.z.read(fn).decode().splitlines())
print('Status: all 132 baseline lines, 83 output lines, labels and schema paths OK',flush=True)
hits=Counter()
for idx,ws in enumerate(book):
 assert ws.auto_filter.ref=='A1:'+cl(ws.max_column)+str(ws.max_row)
 assert {j for j in range(1,ws.max_column+1)if ws.column_dimensions[cl(j)].hidden}==hidden[idx]
 for c in list(ws._cells.values()):
  assert c.data_type not in ['e','f']
  if c.hyperlink:
   if c.hyperlink.location:
    destsn,destc=c.hyperlink.location.split('!')
    dest=book[destsn.strip("'")][destc]
    assert dest.value not in (None,''),(ws.title,c.coordinate,dest.coordinate)
    assert not dest.parent.column_dimensions[dest.column_letter].hidden,(ws.title,c.coordinate,dest.parent.title,dest.coordinate)
    hits['internal']+=1
   else:
    assert c.hyperlink.target in [UV5,UWEB,live,UGUI,UZIP]
    hits['web']+=1
  if c.comment:hits['comments']+=1
print(hits,flush=True)
assert run(md)==0
print('XLSX passed all checks',p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
