from vocab import *
with open('constraints','w') as out:
 for f in fieldseq:
  a,b,k,_=p2.pick(f)
  ss=sorted(set([un(t)+' '+str(un(o))[:70] for s,t,o in walk(p2,a,b,f) if t not in (SH.path,SH.node,SH.message,RDF.type,SH.name,SH.description,SH.minCount,SH.maxCount,SH.datatype,SH.nodeKind,RDF.rest) and not isinstance(o,BNode)]))
  print(f,'/ '.join(ss),file=out)
print(p2.paths['pub-evb'], p2.paths['battery-vocabulary'])
for a in G:
 print(a,[(b,[f for f in p2.all[a,b] if p2.jreq(a,b,f)!=p2.sreq(a,b,f)])for b in V])
print('SPEC',short(NEW[SPEC].rule))
print([(k,b) for k,b in p2.j['core']['properties'].items() if k in ('digitalProductPassportId','granularity')])
print('sample',[(f,js(p2.ex['batteries-evb.json'].get(f))[:240]) for f in [SPEC,'manufacturerIdentification',WASTE,'batteryIdentification', 'chemicalSymbol','granularity',SOC,ENV,'expectedLifetimeYears']])
print([k for k in p2.tt])
