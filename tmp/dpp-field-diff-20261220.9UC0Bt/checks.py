from model import *
from jsonschema import Draft202012Validator,FormatChecker
from referencing import Registry,Resource
from pyld import jsonld
import pyshacl,copy,logging,warnings
from functools import lru_cache
from rdflib import XSD
logging.basicConfig(level=logging.ERROR)
@lru_cache(None)
def val(p,a,b):
 reg=Registry().with_resources((s,Resource.from_contents(p.j[k])) for s,k in p.byid.items())
 return Draft202012Validator(p.j[b+'-'+a],registry=reg,format_checker=FormatChecker())
def jcheck(p,a,b,obj):
 err=list(val(p,a,b).iter_errors(obj));return (not err,[(q.json_path,q.validator,q.message[:122]) for q in err])
def loader(url,opt):
 k=url.split('/')[-1];return dict(contextUrl=None,documentUrl=url,document=p2.ctx[k])
def cxt(p,a):
 if p.i==2:return p.man[a+'-manifest']['id']+'/contexts/'+a+'-context.jsonld'
 dd={}
 for k in ('core','batteries',a):
  d=copy.deepcopy(p.ctx[k+'-context.jsonld']['@context']);d.pop('@import',None);dd.update(d)
 return dd
@lru_cache(None)
def tshapes(p,a,b):
 h=Graph()
 for k in ['common']+p.layers(a,b):
  h+=p.tt[k+'-shapes']
 return h
def scheck(p,a,b,obj):
 sh=tshapes(p,a,b)
 root=list(sh.objects(None,SH.targetClass))
 if not root:raise Exception('no target')
 uu=REP+'/tests/validation-dpp'
 data={'@context':cxt(p,a),'@type':str(root[0]),'@id':uu,**obj}
 opts={'documentLoader':loader,'format':'application/n-quads','base':REP+'/'}
 nq=jsonld.to_rdf(data,opts)
 g=Graph().parse(data=nq,format='nt')
 assert (URIRef(uu),RDF.type,root[0]) in g
 g+=p.vocg
 ok,r,msg=pyshacl.validate(g,shacl_graph=sh,inference='none',advanced=True,do_owl_imports=False,allow_infos=False,allow_warnings=False,abort_on_first=False)
 if not ok:
  errs=[]
  for x in r.subjects(RDF.type,SH.ValidationResult):
   path=r.value(x,SH.resultPath)
   er=(un(path),un(r.value(x,SH.sourceConstraintComponent)),str(r.value(x,SH.resultMessage))[:80])
   if er not in errs:errs.append(er)
  return ok,errs,msg
 return ok,[],''
def off(p,a,b,full=False):
 k=('' if full else b+'-')+'batteries-'+a+'.json';return copy.deepcopy(p.ex[k])
def runex():
 out=[]
 for p in P.values():
  for s in p.j.values():Draft202012Validator.check_schema(s)
  for a,b in itertools.product(G,V):
   obj=off(p,a,b)
   j,e=jcheck(p,a,b,obj);allj,alle=jcheck(p,a,b,off(p,a,b,True))
   try:ok,err,txt=scheck(p,a,b,obj)
   except Exception as ex:ok=None;err=[type(ex).__name__,str(ex)[:240]];txt=str(ex)
   if txt:Path('issue'+str(p.i)+a+b+'.txt').write_text(txt)
   print(p.i,a,b,j,e[:1],allj,alle[:1],ok,err[:2],flush=True)
   out.append((p.i,a,b,j,e,allj,alle,ok,err))
 Path('exresult.json').write_text(js(out))
if __name__=='__main__':runex()
