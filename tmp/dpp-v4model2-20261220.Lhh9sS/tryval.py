from onlinebase import *
from checks import jcheck,scheck
def reassemble(mr,a,b):
 doc={}
 # rebuild the payload from sheet values, choosing subgroup constants and all paired units from the workbook
 for r in sorted(mr,key=lambda r:r[20].count('.')):
  x=r[20][2:]
  f=root(x)
  if b not in views(f) or (("IND-BESS" if a=="ind" else gr[a]) not in r[10].split(" / ")): continue
  item=json.loads(r[25])
  if f==SPEC:
   item=[s if '/subgroups/'not in s else s.replace('/evb/','/'+a+'/') for s in item]
  if f==CAT:item=dict(s.split('：') for s in r[16].splitlines())[gr[a]]
  p=doc
  for key in x.split('.')[:-1]:
   if key.endswith('[]'):p=p.setdefault(key[:-2],[{}])[0]
   else:p=p.setdefault(key,{})
  key=x.split('.')[-1]
  if x.endswith('.value')and f in T:
   pm=json.loads(r[27].split('组装示例 ')[1].splitlines()[0])
   assert pm['value']==item and pm['unit']in r[15], (x,item)
   p['unit']=pm['unit']
  if key in p:assert p[key]==item,(x,p[key],item)
  p[key]=item
 return doc
def run(mr):
 bad=0
 for a in G:
  seen=set()
  for b in V:
   testdoc=reassemble(mr,a,b)
   seen|=set(testdoc)
   jj=jcheck(p2,a,b,testdoc);ss=scheck(p2,a,b,testdoc)
   print(a,b,len(testdoc),jj[0],ss[0],str(jj[1])[:410],str(ss[1])[:330],flush=True)
   if not jj[0] or not ss[0]:bad+=1
   (work/('test-'+a+'-'+b+'.json')).write_text(json.dumps(testdoc,ensure_ascii=False,indent=2))
  allowed={f for f in p2.keys if act(p2,a,view(f),f)!='禁填'}
  assert seen==allowed,(a,allowed-seen,seen-allowed)
 return bad
if __name__=='__main__':
 mr=list(openpyxl.load_workbook(work/targetname,data_only=True,read_only=True).worksheets[0].values)[1:] if '--xlsx'in sys.argv else [z['r']for z in mains]
 err=run(mr)
 if err:sys.exit(1)
