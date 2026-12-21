from model import *
def nodes(gr,x,seen=None):
 if seen==None:seen=set()
 if x in seen:return
 seen.add(x)
 for k,o in gr.predicate_objects(x):
  yield x,k,o
  if isinstance(o,BNode) or isinstance(o,URIRef) and 'shapes' in str(o):
   yield from nodes(gr,o,seen)
def walk(p,a,b,f):
 g=p.shape
 for k,x in p.snodes(a,b,f):
  yield from nodes(g,x)
def summarize(p,a,b,f):
 pts=[]
 for s,k,o in walk(p,a,b,f):
  path=un(p.shape.value(s,SH.path) or 'other')
  if k in [SH.minCount,SH.maxCount,SH.hasValue,SH.pattern,SH.minExclusive,SH.minInclusive,SH.datatype,SH.nodeKind,SH['in'],SH.qualifiedMinCount,SH.qualifiedMaxCount,SH.uniqueLang]:
   val=un(o) if isinstance(o,URIRef) else str(o)
   if k==SH['in']:val=','.join(map(un,p.shape.items(o)))
   pts.append(path+' '+un(k).replace('Count','').replace('hasValue','=').replace('datatype','is')+' '+val)
 return sorted(set(pts))
def printdiff():
 for f in sorted(p2.keys):
  a,b,_,_=p2.pick(f)
  oldf={'numberOfChargingAndDischargingCycles':'numberOfChargingCycles','selfDischargingRate':'selfDischargingRateSet','lastUpdated':'lastUpdate'}.get(f,f)
  q=[summarize(p,a,b,key) for p,key in [(p1,oldf),(p2,f)]]
  ch=[p.jreq(a,b,key) for p,key in [(p1,oldf),(p2,f)]]
  if q[0]!=q[1] or ch[0]!=ch[1]:
   print(f,' '.join(ch) if ch[0]!=ch[1] else '',', '.join(t for t in q[0] if t not in q[1]),'→',', '.join(t for t in q[1] if t not in q[0]))
if __name__=='__main__':
 printdiff()
