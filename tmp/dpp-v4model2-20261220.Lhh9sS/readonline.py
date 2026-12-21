from pathlib import Path
import json,re
from collections import Counter
online='https://alidocs.dingtalk.com/i/nodes/Qnp9zOoBVBByzZaNClgbvO9xV1DK0g6l'
online_title='电池护照模型V4.0-20261104'
tabtitle='工程化4.0'
def extract(fn='scells.json'):
 s=json.load(open(fn))
 info=json.load(open('sinfo.json'))
 assert s['success'] and s['hasMore']==False and not s['truncationReasons'] and s['returnedRange']==info['nonEmptyRange']['range']=='A1:U133'
 assert s['rowIndices']==list(range(1,134)) and len(s['cells'])==133
 cells=s['cells']
 clean=lambda x:re.sub(r'\n *\n+', '\n',str(x).replace('\r\n','\n').replace('\r','\n')).strip() if x!=None else ''
 rows={i:[clean(c.get('value')if c else None) for c in rr] for i,rr in enumerate(cells,1)}
 assert all(len(c)==21 for c in rows.values())
 gets={}
 for ref in info['mergedRanges']:
  key,start,end=re.match(r'([A-Z])(\d+):[A-Z](\d+)',ref).groups()
  idx=ord(key)-65
  for i in range(int(start)+1,int(end)+1):
   assert not rows[i][idx] or rows[i][idx]==rows[int(start)][idx]
   rows[i][idx]=rows[int(start)][idx];gets[(i,idx)]=int(start)
 return rows,gets
orows,inherited=extract()
oheads=orows.pop(1)
def first(x):return x.split('\n')[0].strip()
if __name__=='__main__':
 print(oheads[7],oheads[8],oheads[14])
 for i,x in orows.items():
  print('%3d'%i,first(x[3]or x[2])[:23],(x[4]or'-').replace('\n',' ')[:86], '/'.join(x[7].splitlines())[:24],x[8].split('\n')[0][:15],x[14][:10])
 for j in [6,7,8,14,15]:print(j,Counter(x[j]for x in orows.values()).most_common(12))
