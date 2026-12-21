from make import *
from openpyxl.utils import get_column_letter
import os,stat
def check(q):
 with zipfile.ZipFile(q) as zz:
  assert zz.testzip()==None
  assert not any('externalLinks' in w for w in zz.namelist())
 w=openpyxl.load_workbook(q,read_only=False,data_only=False)
 assert w.sheetnames==['总览',*WT]
 for n,t in WT.items():
  s=w[n]
  assert s.max_column==len(t['widths']) and s.max_row==len(t['data'])+4
  assert s.freeze_panes==get_column_letter(t['freeze']+1)+'5',(n,s.freeze_panes)
  assert s.auto_filter.ref==f'A4:{get_column_letter(s.max_column)}{s.max_row}'
  assert [str(c.value).strip() for c in s[4]]==t['cols']
  for i,row in enumerate(t['data'],5):
   for j,value in enumerate(row,1):
    c=s.cell(i,j)
    assert c.data_type not in ('f','e')
    if c.hyperlink:
     assert c.hyperlink.target+('#'+c.hyperlink.location if c.hyperlink.location else '')==value,(c.hyperlink,value)
    else:assert c.value==value,(n,c.coordinate,c.value,value)
  assert max(x.height or 0 for x in s.row_dimensions.values())<405
 linkset=[c.hyperlink.location for r in w['总览'] for c in r if c.hyperlink]
 assert set(linkset)=={"'"+k+"'!A1" for k in WT}
 assert len(w['来源与口径']._cells)>0
 assert all(x[0]==i for i,x in enumerate(v4rows(),2))
 assert len({t[1] for t in WT['字段差异']['data']})==56
 assert set(t[0] for t in WT['全量及必填']['data'])==p2.keys
 assert set(y for r in WT['全量及必填']['data'] for y in r[7].splitlines() if y!='—')==p1.keys
 assert sorted(k for k in p2.keys-p1.keys)==sorted(ORIG)
 assert len(set(x[3] for x in WT['子字段对照']['data'])-{'—'})==143
 assert {q[4] for q in WT['子字段对照']['data']}|p2.keys==set(NEW)
 assert all(row[6][2:] in NEW for row in v4rows())
 assert all(tuple(fcount(p,a)[k] for k in ('必填','选填','禁填'))==tu for (p,a),tu in zip(itertools.product(P.values(),G),[(52,11,5),(55,11,2),(37,29,2),(50,13,5),(49,17,2),(36,30,2)]))
 assert Counter(x[4] for x in v4rows())=={'调整':72,'复核':3,'沿用':17}
 assert all((URIRef(ctxiri(p,x)),RDF.type,SKOS.Concept) in p.vocg for p in P.values() for x in p.keys)
 assert [sum(diff(f) and change(a,f)[1]!='禁填' for f in fieldseq)for a in G]==[51,54,54]
 assert all(t[3] and t[5] and t[7] for t in json.load(open('exresult.json')))
 assert (len(OLD),len(NEW),len(OLD.keys()&NEW.keys()))==(211,221,166)
 assert len([x for x in json.load(open('cases.json')) for t in x[4] if t[1] is not None and t[2] is not None])==150
 print('xlsx ok',q,os.stat(q).st_size,len(w.sheetnames),sum(len(t['data']) for t in WT.values()),'rows',len(linkset),'tabs linked')
if __name__=='__main__':check(W/OUT)
