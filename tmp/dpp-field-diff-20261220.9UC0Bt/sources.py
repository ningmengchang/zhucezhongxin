from content import *
import dataclasses
from itertools import chain
SHEETDATE='2026-12-20'
UWEB='https://single-market-economy.ec.europa.eu/single-market/digital-product-passport/resources-documentation_en'
UREP=REP+'/semantics/README.md'
UZIP='https://single-market-economy.ec.europa.eu/document/download/5fad8a3a-9c18-486d-be02-01eb540e91e8_en?filename=DPP%20Registry%20%E2%80%93%20Semantic%20Data%20Artifacts.zip'
UGUI='https://single-market-economy.ec.europa.eu/document/download/fb9dd217-74ae-4d31-b25a-38a68df87c2d_en?filename=DPP%20Registry%20%E2%80%93%20Semantic%20Data%20Guide.pdf'
UV5='https://single-market-economy.ec.europa.eu/document/download/cd1e5e6c-4a4a-4b99-995a-49eb6916187e_en?filename=Digital%20Batteries%20Passport%20-%20data%20point%20by%20category.pdf'
def uniq(xs):return list(dict.fromkeys(xs))
def dotjoin(xs,deflt='—'):return '、'.join(uniq(x for x in xs if x and x!='—')) or deflt
def joins(xs,deflt='—'):return '\n'.join(uniq(x for x in xs if x and x!='—')) or deflt
def typ(f):
 return {'object〈多语言〉':'多语言对象','未限类型':'未限类型','integer':'整数','number':'数值','string':'字符串','object':'对象','integer[]':'整数数组','string[]':'字符串数组','object[]':'对象数组','boolean':'布尔值'}.get(f.dtype,f.dtype)
def tps(f,p):return dotjoin(typ(exp(p,n)[n]) for n in ([f] if p.i==2 else oldnames(f)))
def line(p,k,prop,kind='J'):
 if kind=='J':return p.ln(k,r'"'+re.escape(prop)+r'"\s*:')
 if kind=='S':return p.ln(k,r'sh:path\s+[\w-]+:'+re.escape(prop)+r'\b')
 if kind=='V':return p.ln(k,r'skos:notation\s+"'+re.escape(prop)+'"')
@lru_cache(None)
def loc(p,k,f,ty):
 ln=line(p,k,f,ty)
 if not ln:raise ValueError((p.i,k,f,ty))
 return p.src(k)+' L'+str(ln)
def src1(p,a,b,ff,ty='J'):
 ar=[]
 for n in ff:
  if ty=='J':
   for k,d in p.all[a,b].get(n,[]):ar.append(loc(p,k,n,'J'))
  else:
   for k,x in p.snodes(a,b,n):ar.append(loc(p,k,n,'S'))
 return joins(ar)
def srcpick(p,ff,ty='J'):
 return joins(src1(p,p.pick(f)[0],p.pick(f)[1],[f],ty) for f in ff)
def srcptr(field,p):
 if field is None:return '—'
 return field.loc(p)
def errcodes(d):
 return uniq(re.findall(r'SEM-(?:BAT-|COM-)?MSG-[0-9]{3}',js(d)))
def roote(p,f):
 texts=[]
 for k in ([f] if p.i==2 else oldnames(f)):
  a,b,_,s=p.pick(k)
  texts+=errcodes(s.get('errorMessage',s.get('message',{})))
  for q,x in p.snodes(a,b,k):
   for t in p.tt[q].objects(x,SH.message):texts+=errcodes(str(t))
 return dotjoin(texts)
def ptrcheck(p,f):
 for ky,ptr in [(f.key,f.ptr),*f.refs]:
  n=p.j[ky]
  for seg in ptr.strip('/').split('/'):n=n[int(seg)] if seg.isdigit() else n[seg]
  assert isinstance(n,dict)
for p,X in [(p1,OLD),(p2,NEW)]:
 for f in X.values():ptrcheck(p,f)
def getctx(p,a,f):
 for layer in (a,'batteries','core'):
  key=layer+'-context.jsonld';d=p.ctx[key]['@context']
  if type(d)==list:d=d[-1]
  if f in d:return key,d[f]
 return None,None
def ctxsrc(p,f):
 a,b,_,_=p.pick(f);key,d=getctx(p,a,f)
 if not key:return '未定义'
 return loc(p,key,f,'J')
def ctxiri(p,f):
 a,b,_,_=p.pick(f);key,d=getctx(p,a,f)
 if not key:return '未定义'
 cur=d.get('@id','') if isinstance(d,dict) else d;pre,part=cur.split(':',1)
 for x in (key,a+'-context.jsonld','batteries-context.jsonld','core-context.jsonld'):
  m=p.ctx[x]['@context']
  if isinstance(m,list):m=m[-1]
  if pre in m:return m[pre]+part
 raise ValueError((p.i,f))
def js_context_paths(d,path='',nm='@set'):
 if not isinstance(d,dict):return []
 ar=[path] if d.get('@container')==nm else []
 if isinstance(d.get('@context'),dict):
  for k,q in d['@context'].items(): ar+=js_context_paths(q,path+'.'+k,nm)
 return ar
def mov(f,p):
 return joins(j for n in ([f] if p.i==2 else oldnames(f)) for j in js_context_paths(getctx(p,p.pick(n)[0],n)[1],n))
def groupnotes(f,a,b):
 if f==SPEC and b!='pub':return '两版独立 SHACL 都要求电池和子组标识。2.0 独立 JSON 在提供该键时检查，未列为必填。'
 if change(a,f)[1]=='禁填':return '原 SHACL 已限制。2.0 增补 JSON 禁填，不是新增适用类别。'
 if f=='voluntaryData':return '独立 JSON 选填，未检出对应单项 SHACL。'
 if f==CAT:return '2.0 固定代码 '+p2.j['pub-'+a]['properties'][f]['pattern']+'。'
 if f==SELF and a!='evb':return '父对象与时间戳重组。'+('LMT 机器必填放宽。' if a=='lmt' else 'IND 仍为机器选填。')
 if f==SOCE:return 'EVB 新电池可暂缺。'
 if f==CYC:return '旧两项均选填，新版单个非负整数仍选填。'
 if f in LMT5:return ('LMT 配有 BMS 时适用。' if a=='lmt' else 'IND 为固定式储能且有 BMS 时适用。')+('新电池可暂缺。' if f==LMT5[0] else '新电池或无法提供时可暂缺。')
 if f in VOLT:return '父字段必填不变。valueRange 改选填。'
 return business(f)
def packrows():
 rr=[]
 for f in fieldseq:
  for a,b in itertools.product(G,views(f)):
   s=oldnames(f)
   def state(p,t):return dotjoin(t(a,b,z) for z in (s if p.i==1 else [f])) if p.i==2 or s else '无此字段'
   jo=state(p1,p1.jreq);jn=state(p2,p2.jreq);so=state(p1,p1.sreq);sn=state(p2,p2.sreq)
   c,d=change(a,f)
   status='新增选填' if not s else ('必填放宽' if c!=d else '补充禁填' if jo=='未声明' and jn=='禁填' else '补充声明' if jo=='未声明' and jn=='选填' else '层级重组' if f==SELF else '合并' if f==CYC else '改名' if f=='lastUpdated' else '必填未变')
   rr.append([f,a.upper(),b.upper(),status,jo,jn,so,sn,groupnotes(f,a,b),names(f),src1(p1,a,b,s),src1(p2,a,b,[f]),src1(p1,a,b,s,'S'),src1(p2,a,b,[f],'S')])
 return rr
def childnote(x,y):
 nf=root(y);last=y.split('.')[-1]
 a=OLD.get(x);b=NEW[y]
 if nf==WASTE:return '并入父字段','旧键独立必填。按各语种归并“'+cnpath(x)+'”的实际内容，内部保留来源。'
 if nf==SELF:
  if y==SELF:return '上移到顶层','移除 Set 外层。新数组有值时最少一项，适用性见主表。'
  if last=='unit':return '路径与单位','旧单位为 percent 的完整 URI，新单位 percentPerYear。需确认旧数据的时间基准。'
  if last=='recordedTime':return '下移至每项','从整组共用时间改成每次测量必带日期时间。要求显式时区。'
  return '路径调整','数值改放在顶层数组中的每条记录。年化口径须核实。'
 if nf in DOCS:
  if not x:
   return '新增必填',{'checksum':'每份文档各给一个校验对象。','algorithm':'按完整的 8 种 SPDX 算法代码选一项，见「词表与单位」。','checksumValue':'填写与文件内容及算法匹配的校验值。类型是字符串。'}[last]
  return '对象改数组',{'url':'每份必填 URI。','contentType':'每份必填字符串。未见固定 MIME 枚举。','language':'每份选填，两位字母、连字符、两位字母。','resourceTitle':'每份选填，字符串。'}[last]
 if nf in LIFE:return '新增必填',('固定 '+T[nf]+'。' if last=='unit' else '可以为小数，SHACL 要求严格大于 0。')
 if nf==CHEM:
  if last=='otherValue':return '新增条件项','仅 value=otherChemistry 时必填且至少 1 字符，其余情况禁止携带。'
  return '新增必填','将旧字符串数组中的每个体系改成一个对象。value 用化学体系词表代码。'
 if last=='manufacturerEmail':return '格式变更','URI → email，发送邮箱地址本身，去掉 mailto:。'
 if last=='manufacturingLocality':return '字段改名','所在地与 manufacturingRegion 仍至少给一项。'
 if last=='manufacturingCountry':return '格式变更','三位大写改为两位大写。通过国家字典映射，如 ESP → ES。'
 if last=='manufacturingRegion':return '组合项改名','本键未改名，共同参与条件的 manufacturingCity 改为 manufacturingLocality。'
 if last=='valueRange' and nf in VOLT:return '必填放宽','整体可以省略。一旦提供仍需特性、上下界和单位四项。'
 if last=='valueRange' and nf==POWER:return '范围仍选填','旧 SHACL 的 or 分支已允许省略。新版仍然可省略，父数组至少一项。'
 if last=='valueRange' and nf==TEMP:return 'SHACL 补强','两版 JSON 均要求区间。新版 SHACL 明确最少一项，固定温度和摄氏度。'
 if last=='notInUseTemperatureRangeTest':return '仅 SHACL 放宽','引用多语言对象，移除单个语言值上限。'
 if last in ('binRangeUnit','binValueUnit'):
  g1='区间单位' if last=='binRangeUnit' else '统计值单位'
  eg='hour' if last=='binValueUnit' else ('percent' if nf==SOC else 'degreeCelsius')
  return ('路径与编码' if nf==SOC else '单位编码'),g1+'由 URI 改为词表代码。官方样例为 '+eg+'，未见此处固定为单一单位的约束。'
 if last=='observedCharacteristic':
  return '词表编码','观测特性从 URI 改为词表代码。2.0 该词表只列 temperature。'
 if last=='unit':
  u='degreeCelsius' if '.valueRange.' in y else T[nf]
  return '单位编码','完整 URI 改为代码 '+u+'。使用同一数值时仍需保证量纲一致。'
 if last=='binValue':return ('路径与校验' if nf==SOC else 'SHACL 补强'),'两版 JSON 均要求数值 ≥ 0。新版 SHACL 增加下限。'
 if nf==SOC:return '数组层级调整','SOC 图改为单个对象，内部 bin 仍是非空数组。'
 if last=='environmentalConditionHistogram':return '数组项约束','保持非空数组。移除每项 unevaluatedProperties=false，观测特性和单位改用代码。'
 if nf=='manufacturerContactDetails':return '子项不变','网址仍按 URI，与电子邮箱至少给一项。'
 if nf=='manufacturerIdentification':return '子项不变','名称、商号、商标至少给一项。'
 if nf=='batteryIdentification':return '子项不变','型号与批次须成对，或单独提供序列号、产品号、其他标识之一。'
 if '.valueRange.' in y and nf in VOLT:return '随父项放宽','上下界自身是必填数值，前提是提供了可选的 valueRange。'
 if a and (a.status,a.dtype,dump(a.rule))!=(b.status,b.dtype,dump(b.rule)):raise Exception((x,y,a.rule,b.rule))
 return '子项不变','本子项类型与直接必填规则一致，是否输出取决于上级字段。'
def childrows():
 rr=[]
 for x,y in sorted(pairs,key=lambda r:fieldseq.index(root(r[1]))):
  a=OLD.get(x);b=NEW[y];kind,m=childnote(x,y);f=root(y)
  rr.append([f,cnpath(x or y),kind,x or '—',y,typ(a) if a else '—',typ(b),a.status if a else '—',b.status if b.status!='见分组' else ('父项必填' if f==WASTE else '见分类'),m,af(f),srcptr(a,p1),srcptr(b,p2)])
 return rr
def v4rows():
 rr=[]
 for i,r in enumerate(legacy,2):
  x=legacy_key(r);y=dest(x);f=root(y)
  if root(x)!=x:
   kind,note=childnote(x,y)
   if x.endswith('.value') and kind=='子项不变':
    kind='配套单位改码';note='原数值路径不变。同组 unit 改用 '+T[f]+'。'+D[f][3]
   if x=='powerLimit[].value':kind='数组路径校正';note='两版均是数组。旧表路径漏了 []，新版数组不得为空，功率单位改为 watt。'
  else:kind=D[f][0];note=D[f][3]
  if f in (SOCE,*LMT5) and x.endswith('.value'):
   kind='必填与单位';note=('EVB' if f==SOCE else 'LMT')+' 从必填改为选填。单位用 '+T[f]+'。'+D[f][3]
  if f==SELF and x.endswith('.selfDischargingRate'):
   note='移除外层 Set。每条记录带 value、unit、recordedTime，单位 percentPerYear 需确认年化口径。LMT 由必填改选填。'
  if f in DOCS:note='文档改为非空数组。补齐每份文档的 checksum.algorithm 和 checksum.checksumValue。'
  if f==CYC:note='原充电、放电两行合并为一个非负整数。保留历史记录，按同一循环统计口径取数。'
  if f in LIFE:note+=' 附带 unit='+T[f]+'。'
  if f==ENV:note='内部仍为非空数组。观测特性、分箱单位用词表代码，分箱值不小于 0。'
  if f in VOLT and x.endswith('valueRange'):note+=' 范围单位 degreeCelsius。'
  if f=='manufacturingPlace' and x.endswith('manufacturingCity'):note='manufacturingCity 改为 manufacturingLocality。与 manufacturingRegion 至少给一项。'
  if f=='registrantIdentity':note='此行原中文名称仅指经济运营商。请核对注册人或护照责任主体的名称。'
  if f=='batteryCapacity':note='原表中文写“额定容量”。官方名称 Battery capacity，PUB 电池容量。另有 RES3 ratedCapacity，两处保留，单位用代码。'
  if f=='ratedCapacity':note='原表中文写“容量”。官方名称 Rated capacity，RES3 额定容量。指南第 51 项说明与容量项关联，单位用代码。'
  if f==CHEM:note='旧数组元素是字符串，新版逐项给 value，其他体系还需 otherValue。'
  priority4='沿用' if kind in ['子项不变','规则未变'] else ('复核' if kind in ['仅样例变化','业务条件','组合项改名'] else '调整')
  rr.append([i,r[0],r[3].split('\n')[0],r[5],priority4,kind,'$.'+y,note,vs(f),cls2(f),r[20],f,r[17]])
 assert len(rr)==92
 return rr
if __name__=='__main__':
 for fun in (packrows,childrows,v4rows):
  t=fun();print(fun.__name__,len(t),Counter(x[{'packrows':3,'childrows':2,'v4rows':4}[fun.__name__]] for x in t))
 print('ctx',[(p.i,len([f for f in p.keys if ctxiri(p,f)=='未定义'])) for p in (p1,p2)])
 for f in fieldseq:
  if mov(f,p2)!='—':print(f,mov(f,p2).replace('\n',' '))
