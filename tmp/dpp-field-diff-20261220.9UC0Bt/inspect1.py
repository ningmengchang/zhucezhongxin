import pathlib,json,os,collections,re,openpyxl,sys
from pathlib import Path
v=[Path(os.environ['V1']),Path(os.environ['V2'])]
base=Path(os.environ['BASE'])/'outputs'
def dump(d):
 if isinstance(d,list):return [dump(x) for x in d]
 if isinstance(d,dict):return {k:dump(v) for k,v in d.items() if k not in ['description','message','title','$schema','$id','errorMessage','$comment']}
 if isinstance(d,str):return re.sub(r'https://repository.product-passport.ec.europa.eu/[^" ]*/schemas/(.+?).schema.json','@\\1',d)
 return d
def short(x):return json.dumps(dump(x),ensure_ascii=False,separators=(',',':'))
if __name__=='__main__':
 for i,p in enumerate(v,1):
  with open(f'j{i}','w') as f:
   for q in sorted(p.rglob('*.schema.json')):
    x=json.loads(q.read_text()); print(q.name,list(x),file=f)
    for typ in ['properties','$defs']:
     for key,o in x.get(typ,{}).items():
      print(('!' if key in x.get('required',[]) else '-'),key,short(o),file=f)
    print(short({k:x[k] for k in x if k not in ['properties','$defs','required']}),file=f)
 for q in [*base.glob('*1.0.0*单列*.xlsx'),*base.glob('eu-dpp-registry-*/12_*/电池护照*公共字段合并版.xlsx')]:
  b=openpyxl.load_workbook(q,read_only=True,data_only=True);print(q.name,b.sheetnames)
  for s in b.worksheets[:2]:
   print(s.title,s.max_row,s.max_column)
   for r in list(s.values)[:4]:print('|'.join(str(t)[:55] for t in r if t!=None)[:410])
