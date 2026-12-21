from checks import *
from content import *
import traceback,time,os
def run():
 out=[];tim=time.time()
 for p in P.values():
  for a in G:
   for b in V:
    baseobj=off(p,a,b);other=[off(p,x,b) for x in G if x!=a]
    keys=set(p.all[a,b])|{x for k in p.layers(a,b) for x in p.props[k+'-shapes'] if x in p.keys}
    for f in sorted(keys):
     o=deepcopy(baseobj);orig=p.jreq(a,b,f);shape=p.sreq(a,b,f)
     flag='禁填' in (orig,shape)
     if flag:
      oo=next(z for z in other if f in z)
      o[f]=oo[f]
     else:o.pop(f,None)
     j,e=jcheck(p,a,b,o)
     try:sh,err,txt=scheck(p,a,b,o)
     except Exception as ex:print('ERR',p.i,a,b,f,ex,flush=True);raise
     jj=(orig not in ('必填','禁填'));ss=(shape not in ('必填','禁填'))
     if j!=jj or ss!=sh:print('DIFF',p.i,a,b,f,orig,shape,j,sh,str(e)[:45],str(err)[:85],flush=True)
     out.append([p.i,a,b,f,orig,shape,'加入禁填样例' if flag else ('省略已有字段' if f in baseobj else '样例原已缺省'),j,sh,j==jj and ss==sh])
     if len(out)%50==0:print(len(out),time.time()-tim,flush=True)
    Path('omissions.json').write_text(js(out))
 print('OK',len(out),sum(1 for r in out if not r[-1]),time.time()-tim,flush=True)
if __name__=='__main__':run()
