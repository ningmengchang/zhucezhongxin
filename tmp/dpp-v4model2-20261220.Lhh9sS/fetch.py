from sources import *
from urllib.request import urlopen
from urllib.parse import quote
import concurrent.futures
def run(z):
 k,u,raw=z
 try:
  data=urlopen(u,timeout=16).read()
  print(k,len(data),hashlib.sha256(data).hexdigest(), data==raw,flush=True)
  if data!=raw:(Path.cwd()/(k+'.latest')).write_bytes(data)
 except Exception as ex:print(k,type(ex).__name__,str(ex)[:64],flush=True)
jobs=[('Artifacts',UZIP,p2.zfile.read_bytes()),('README',UREP,p2.raw['README.md'].encode())]
for nm,d in p2.man.items():jobs.append((nm,d['id']+'/manifest.json',p2.raw[nm].encode()))
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(run,jobs))
