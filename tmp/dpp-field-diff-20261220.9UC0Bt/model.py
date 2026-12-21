from inspect1 import *
from collections import defaultdict,Counter,OrderedDict
from rdflib import Graph,RDF,RDFS,URIRef,Literal, BNode, Namespace, SKOS,OWL
from rdflib.namespace import SH
import zipfile,hashlib,itertools,math
def un(s): return str(s).split('#')[-1].split('/')[-1]
def js(s):return json.dumps(s,ensure_ascii=False,separators=(',',':'))
def local(s):return un(s).split('.schema')[0]
REP="https://repository.product-passport.ec.europa.eu"
dpp=['','1.0.0','2.0.0']
G=['evb','lmt','ind']
V=['pub','res1','res2','res3']
class Pack:
 def __init__(p,i):
  p.i=i
  p.zfile=next((v[i-1].parent/['01_官方原文','官方原文'][i-1]).glob('*Artifacts.zip'))
  p.z=zipfile.ZipFile(p.zfile)
  p.sha=hashlib.sha256(p.zfile.read_bytes()).hexdigest()
  p.paths={};p.raw={};p.j={};p.tt={};p.ex={};p.ctx={};p.voc={};p.tokens={};p.exraw={};p.man={};p.shape=Graph();p.vocg=Graph()
  for w in p.z.namelist():
   if w.endswith('/'): continue
   bn=Path(w).name
   b=p.z.read(w)
   k=bn
   if bn.endswith('.schema.json'):k=bn[:-12];p.j[k]=json.loads(b)
   elif bn.endswith('-shapes.ttl'):k=bn[:-4];p.tt[k]=Graph().parse(data=b,format='turtle');p.shape+=p.tt[k]
   elif bn.endswith('.ttl'):k=bn[:-4];p.voc[k]=Graph().parse(data=b,format='turtle');p.vocg+=p.voc[k]
   elif bn.endswith('.jsonld'):p.ctx[k]=json.loads(b)
   elif bn=='manifest.json':k=w.split('/')[-3]+'-manifest';p.man[k]=json.loads(b)
   elif bn.endswith('.json') and '/tests/' in w:p.ex[k]=json.loads(b);p.exraw[k]=b
   if k in p.paths: print('duplicate',k);continue
   p.paths[k]=w;p.raw[k]=b.decode('utf-8-sig')
  p.byid={s['$id']:k for k,s in p.j.items()};p.props={};p.all={};p.views=defaultdict(set)
  for k,g in p.tt.items():
   p.props[k]=defaultdict(list)
   for node in g.subjects(SH.targetClass,None):
    for x in g.objects(node,SH.property):
     path=g.value(x,SH.path)
     if path:p.props[k][un(path)].append(x)
     else: print('no path',node)
  for a in G:
   for b in V:
    pr=p.all[a,b]={}
    for k in p.layers(a,b):
     for f,d in p.j[k].get('properties',{}).items():
      pr.setdefault(f,[]).append((k,d))
      p.views[f].add(b)
  p.keys=set(p.views)
 def layers(p,a,b): return (['core'] if b=='pub' else [])+[b+'-batteries',b+'-'+a]
 def jreq(p,a,b,f):
  r=p.all[a,b].get(f,[])
  if not r:return '未声明'
  if any(d.get('not')=={} for _,d in r):return '禁填'
  if any(f in p.j[k].get('required',[]) for k,d in r):return '必填'
  return '选填'
 def snodes(p,a,b,f):
  for k in p.layers(a,b):
   for x in p.props[k+'-shapes'].get(f,[]):yield (k+'-shapes',x)
 def sreq(p,a,b,f):
  nodes=list(p.snodes(a,b,f))
  if not nodes:return '未声明'
  if any(p.tt[k].value(x,SH.maxCount)==Literal(0) for k,x in nodes):return '禁填'
  if any(any(int(p.tt[k].value(x,t) or 0)>0 for t in (SH.minCount,SH.qualifiedMinCount)) or p.tt[k].value(x,SH.hasValue)!=None for k,x in nodes):return '必填'
  return '选填'
 def pick(p,f):
  for b in V:
   for a in G:
    r=p.all[a,b].get(f,[])
    if r and p.jreq(a,b,f)!='禁填':
     return a,b,r[0][0],r[0][1]
  raise ValueError(f)
 def src(p,k):return Path(p.paths[k]).name
 def ln(p,k,r,ix=0):
  return next((i for i,t in enumerate(p.raw[k].splitlines(),1) if i>ix and re.search(r,t)),0)
p1,p2=Pack(1),Pack(2)
P={1:p1,2:p2}
if __name__=='__main__':
 for p in (p1,p2):
  print(p.sha,len(p.paths),len(p.j),len(p.tt),len(p.voc),len(p.ex),len(p.ctx),len(p.keys))
  print(list(p.ctx),list(p.ex))
  print('RDF',[(k.split('-shapes')[0],len(v)) for k,v in p.props.items()])
  print('sh-extra',set().union(*[set(x) for x in p.props.values()])-p.keys)
  for k,h in sorted(p.voc.items()):
   codes=[(un(x),str(v)) for x,v in h.subject_objects(SKOS.notation)]
   print(k,'concepts',len(set(h.subjects(RDF.type,SKOS.Concept))),'codes',len(codes),str(codes[:2])[:80])
  print('j/sh comp')
  for a,b in itertools.product(G,V):
   dd={x:(p.jreq(a,b,x),p.sreq(a,b,x)) for x in set(p.all[a,b])|set().union(*[set(p.props[k+'-shapes']) for k in p.layers(a,b)]) if p.jreq(a,b,x)!=p.sreq(a,b,x)}
   if dd:print(a,b,dd)
  for typ in ['pub','res1','res2','res3']:
   print(typ,len([f for f in p.keys if typ in p.views[f]]))
 print('oldonly',p1.keys-p2.keys,'newonly',p2.keys-p1.keys)
