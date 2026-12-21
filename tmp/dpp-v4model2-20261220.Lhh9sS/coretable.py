from wording import *
from dataclasses import dataclass,field
allclass='EV / LMT / IND'
actualtypes={'object〈多语言〉':'object（多语言）','object[]':'array<object>','string[]':'array<string>','integer[]':'array<integer>','未限类型':'未限类型'}
aliases={'manufacturingCity':'manufacturingLocality','lastUpdate':TIME}
msrc={'micro':None}
def dtype(x,main=False):
 n=NEW[x]
 if x==MV:return 'object（指南建议）' if main else '未限定（指南用对象）'
 if x=='manufacturingDate':return 'string / YYYY-MM'
 if x==MP+'.manufacturingCountry':return 'string / 2 位大写字母'
 if x.endswith('.language'):return 'string / xx-XX'
 if n.rule.get('format'):return n.dtype+' / '+n.rule.get('format')
 if x==POWER+'[].value' and main:return 'number（数组条目内）'
 return actualtypes.get(n.dtype,n.dtype)
def classes(f):
 return ' / '.join(gr[a]for a in G if act(p2,a,view(f),f)!='禁填')
def bycat(lst,br='\n'):
 m=OrderedDict()
 for a,val in zip(G,lst):m.setdefault(val,[]).append(gr[a])
 if len(m)==1:return next(iter(m))
 return br.join('/'.join(v)+'：'+k for k,v in m.items())
def group(f,x=None):
 # Business requirement for each subgroup, keeping conditional cases distinct from machine-level optionality.
 res=[]
 for a in G:
  m=act(p2,a,view(f),f)
  if m=='禁填':z='N/A'
  elif x and x.endswith('.valueRange') and f!=TEMP:z='V'
  elif x and NEW[x].status in ['组合必填','条件必填']:z='C'
  elif m=='必填':z='M'
  elif f in [MV,'cycleLifeDischargeCRate']:z='V'
  else:z='C'
  res.append(z)
 return bycat(res)
def selectcond(f):
 if f==SPEC:return '公开视图的 JSON Schema 要求填写。三个受限视图的 JSON 未列为必填，SHACL 均要求电池及子组标识。四视图按官方样例统一给三条。'
 if f==ID:return '至少满足一组：型号和批次号、序列号、产品编号或其他识别要素。型号与批次号须同时提供或同时省略。'
 if f==MI:return '制造商名称、注册商号、注册商标至少提供一项。所填字符串不得为空。'
 if f==MC:return '有联系方式时提供。父对象可省略，一旦提交，网址或电子邮箱至少提供一项。'
 if f==MP:return '生产国家或地区代码必填，所在地与区域至少填一项。'
 if f==HAZ:return '有相应有害物质时填报，不含时可省略。三类电池的机器校验均允许省略该项。'
 if f==SYM:return '适用镉或铅标识时填报。机器校验允许省略。无标识代码与关键原材料的 none 分开处理。'
 if f==SOCE:return '仅 EV 适用。新电池可暂缺，投入使用后应填。EV 机器校验选填，LMT、IND 禁填。'
 if f in LMT5:return 'EV 禁填。LMT 配备 BMS 时适用，IND 仅配备 BMS 的固定式储能系统适用。'+('新电池可暂缺。' if f==LMT5[0] else '新电池或无法取得数据时可暂缺。')+'LMT、IND 机器校验选填。'
 if f in [CYC,'negativeEvents',ENV,SOC]:return '三类电池投入使用后应填，新电池可暂缺。机器校验允许省略整个字段。'
 if f==LIFE[0]:return '提供商业质保时填写。此项可省略，一旦给出须同时提供数值和单位。'
 if f in DOCS:return '三类均必填，至少 1 份文件且条目不重复。每份提供 contentType、url、checksum，后者含 algorithm 和 checksumValue。'
 if f=='capacityExhaustionThreshold':return 'EV 必填。LMT、IND 在 JSON Schema 和 SHACL 中均禁填。'
 if f in ['expectedLifetimeCycles','cycleLifeReferenceTest']:return 'EV、LMT 必填。IND 在寿命可用循环数表述时填写，机器校验允许 IND 省略。'
 if num.get(f) in (36,37,39):return 'EV、LMT 必填。仅部分 IND 适用，指南未细分具体子类。IND 机器校验选填。'
 if num.get(f) in (51,52,53,54,55,56,60):return 'EV、LMT 必填。IND 仅可充电电池适用，机器校验允许 IND 省略。'
 if num.get(f)==59:return 'EV、LMT 必填。IND 仅可充电且用于循环应用时填写，机器校验允许 IND 省略。'
 if num.get(f) in (57,58):return 'EV、LMT 在指标适用时填报。IND 还需属于可充电电池。三类机器校验均允许省略。'
 if f==MV:return '三类均可自愿公开。JSON Schema 未对内容限型，无独立 SHACL 必填约束。语义指南按对象组织。'
 if f=='cycleLifeDischargeCRate':return '三类均选填。提供时须同时给出数值和单位。'
 if f in VOLT:return '三类均必填。数值和单位必填，适用温度范围可省略。'
 if f==POWER:return '三类均必填。至少提供 1 项功率限值，每项的适用温度范围可省略。'
 if f==TEMP:return '三类均必填。温度区间及相应的参考试验说明须同时提供。'
 if f==CRM:return '三类均必填。至少 1 项，各项不得重复。没有符合条件的材料时使用 none。'
 if f==CHEM:return '三类均必填。至少 1 项且各项不重复。选择其他化学体系时必须补充具体名称。'
 if f in ['internalCellResistance','internalPackResistance']:return '三类均必填。电芯与电池包是两个独立量值，均需提供。'
 if f in language:return '三类均必填。至少提供 1 个语言键，键形如 en-IE，值为该语言的文字。'
 if f==COLL:return '三类均必填。JSON 固定布尔值 true，字符串和 false 均不符合要求。'
 if f==CAT:return '三类均必填。每个子组只使用其对应的类别代码。'
 if f in T:return '三类均必填。提交时同时提供 value 和 unit。'
 return '三类均必填，按所属披露视图提供。'
def mcond(f,x):
 if x==MP+'.manufacturingCountry':return '三类均必填。生产地点还须填所在地或区域中的至少一项。'
 if x.endswith('.valueRange') and f!=TEMP:return '三类均选填。给出范围时，观测特性、下界、上界和单位全部必填。'
 if x.endswith('.recordedTime'):return 'EV 禁填。LMT、IND 在提交自放电率时，每条记录都必须带采集时间。'
 if f==ENV:return '三类投入使用后应填，新电池可暂缺。外层对象可省略，提交后本数组至少 1 项。'
 return selectcond(f)
def readat(t,x):
 for z in x.split('.'):
  t=t[z.removesuffix('[]')]
  if z.endswith('[]'):t=t[0]
 return t
engmock={ID+'.serialNumber':'EVB-2026-000001',ID+'.productNumber':'PACK-LFP-075',ID+'.otherIdentificationElement':'PACK-2026-EU-001','cycleLifeDischargeCRate.value':1.0,MV:{'productSeries':'Example Series'}}
def getexample(f,x):
 for a in G:
  if act(p2,a,view(f),f)=='禁填':continue
  for fname in [view(f)+'-batteries-'+a+'.json','batteries-'+a+'.json']:
   try:v=readat(p2.ex[fname],x)
   except KeyError: continue
   return v,fname
 return engmock[x],'工程示例'
def unitstr(f,x):
 if x.endswith('recordedTime') or x.endswith('RangeTest'):return None
 if x.endswith('.valueRange'):return '℃（degreeCelsius）'
 if f==ENV:return '示例\n区间 degreeCelsius（℃）\n统计 hour（h）'
 if f==SOC:return '示例\n区间 percent（%）\n统计 hour（h）'
 if f in T:return '\n'.join(unit_s[z]+'（'+z+'）'for z in T[f].split(' / '))
 if f in (CYC,'expectedLifetimeCycles','expectedLifetimeCyclesRest'):return '次（无 unit 成员）'
 return None
def enumstr(f,x):
 if f=='granularity':return 'item（单件）'
 if f==CAT:return '\n'.join(gr[a]+'：'+catcode[a] for a in G)
 if f==SPEC:return '本版固定 2.0.0\nCore ＋ Batteries ＋ EVB、LMT、IND 中对应的子组\n完整标识见字典'
 if f==CHEM:return '\n'.join(v+'（'+COR[v]+'）'for v in unitlist[urg[f]])
 if f==CRM:
  ls=[];z=''
  for code in unitlist[urg[f]]:
   if z and len(z)+len(code)>33:ls.append(z);z=''
   z=('、'.join([z,code]) if z else code)
  if z:ls.append(z)
  return '\n'.join(ls)+'\n共 34 种材料及 none。'
 if f in urg:return '\n'.join(c+'（'+COR[c]+'）' for c in unitlist[urg[f]])
 if f==COLL:return 'true（布尔常量）'
 if f in DOCS:return 'checksum.algorithm 取一项\n'+'\n'.join(ALG)
 if x.endswith('.valueRange') or f==ENV:return 'observedCharacteristic\ntemperature（温度）'
 return None
def enumkey(f,x):
 if f in urg:return urg[f]
 if f==SPEC:return 'versions'
 if f==COLL:return 'boolean'
 if f in DOCS:return 'checksum'
 if x.endswith('.valueRange')or f==ENV:return 'observed-characteristic'
 return None
def srcjson(f,x,a=None,b=None,full=False,blocked=False):
 a=a or p2.pick(f)[0];b=b or view(f);refs=[]
 for k,d in p2.all[a,b][f]:
  refs.append((k,'/properties/'+f))
 if not blocked and f!=SPEC:
  par=exp(p2,f)
  for w,n in par.items():
   if w==x or x.startswith(w+'.') or x.startswith(w+'[].'):
    if w!=f:refs.append((n.key,n.ptr))
    refs.extend(n.refs)
 def path(k):return p2.paths[k] if full else p2.src(k)
 return joins(path(k)+'#'+ptr for k,ptr in uniq(refs))
def reflong(f,x):
 res=[]
 for a in G:
  if p2.jreq(a,view(f),f)=='禁填':continue
  for b in views(f):
   res.extend(srcjson(f,x,a,b,True).splitlines())
   for k,node in p2.snodes(a,b,f):res.append(p2.paths[k]+' L'+str(line(p2,k,f,'S')))
 for k,voc in p2.voc.items():
  if k not in ('battery-vocabulary','core-vocabulary','common-vocabulary','voluntary-data-vocabulary'):continue
  ln=line(p2,k,f,'V')
  if ln:res.append(p2.paths[k]+' L'+str(ln))
 if f in num:res.append('电池数据点指南 V5 '+point(f))
 if f==MV:res.append('DPP Registry Semantic Data Guide pp.12–13')
 return joins(res)
def unitlabel(f,x):
 if x.endswith('.valueRange') or '.valueRange.' in x:return 'degreeCelsius'
 if x.endswith('RangeTest') or x.endswith('recordedTime'):return ''
 return T.get(f,'')
def srcnote(f):
 if f in [CYC,SOC,ENV,SELF,SOCE,*LMT5,'negativeEvents']:return bms(f)
 if f in [WASTE,'dismantlingInformation','safetyMeasures','sparePartReplacementDetails','complianceTestReportResults','euDeclarationOfConformity']:return '产品合规及技术文件'
 if f in [TIME,'granularity','dppStatus','digitalProductPassportId',SPEC,'uniqueProductIdentifier']:return '护照系统'
 if f in [MI,MC,'manufacturerPostalAddress','registrantIdentity']:return '主体登记资料'
 if f in [MP,ID,'manufacturingDate']:return '生产追溯系统或生产台账'
 if f in [CRM,HAZ,CHEM,'detailedComposition','renewableContentShare']:return '材料清单及检测资料'
 if f in ['commercialWarrantyPeriod']:return '商业质保文件'
 if f==MV:return '经确认的公开补充资料'
 return bms(f)
def nameclass(f,x,names,k):
 if not names:return '新增语义字段'
 if len(names)>1:return '多项合并'
 if names[0]!=k:return '官方字段更名'
 if f==SELF:return '记录结构调整'
 if x.endswith('.valueRange') and f in VOLT:return '范围改为选填'
 if f==POWER and x.endswith('.value'):return '数组路径校正'
 if f in LMT5 or f in [HAZ,SOCE]:return '必填规则调整'
 if f==MP:return '组合条件调整'
 if f==MC:return '联系方式调整'
 if f==ID:return '组合条件核对'
 if f==MV:return '新增语义字段'
 return {'不变':'已核对','规则未变':'已核对','仅示例':'示例更新'}.get(D[f][0],D[f][0])
def tname(row):
 if row is None:return ''
 ls=hist[row][1].splitlines()
 return ls[1] if len(ls)>1 else ls[0]
def normalize_map():
 rr=OrderedDict()
 for i,row in enumerate(legacy,2):
  x=dest(legacy_key(row));f=root(x);k=f if f in (CYC,WASTE) else aliases.get(row[5],row[5])
  rr.setdefault(k,{'x':x,'f':f,'ids':[]})['ids'].append(i)
 rr[MV]={'x':MV,'f':MV,'ids':[]}
 assert set(rr)==set(TEXT) and len(rr)==83
 return rr
ordered=normalize_map()
def history_ids(z):
 a=[legacy[i-2][29]for i in z['ids'] if legacy[i-2][29]]
 if z['f']==MP:a=[27]
 return uniq(a)
def history_value(rows):
 return rows[0] if len(rows)==1 else '、'.join(map(str,rows))or None
mains=[]
for i,(k,z) in enumerate(ordered.items(),2):
 x,f,ids=(z[t]for t in ('x','f','ids'))
 assert x in NEW,(k,x)
 r=legacy[ids[0]-2] if ids else [None]*30
 rs=[legacy[q-2]for q in ids]
 fid={CYC:'V4-0200',WASTE:'V4-0201',MV:'V4-0202'}.get(f,r[0])
 oldkeys=[s[5]for s in rs]
 label=cn[k]
 nclass=nameclass(f,x,oldkeys,k)
 officialname=f if x.endswith(('.value','.valueRange')) else x.split('.')[-1]
 mainunit=unitstr(f,x);types=dtype(x,True)
 hids=history_ids(z)
 note=joins([s[4]for s in rs],None)
 disclosure=permissions[view(f)]if f!=SPEC else 'PUB（公开）\nRES1、RES2、RES3 共用'
 dyn=r[17]or 'Static'
 en,zh=TEXT[k]
 val,source=getexample(f,x)
 ename=enumkey(f,x)
 vnote=D[f][3].replace('「版本与规则」','“枚举字典”').replace('「词表与单位」','“枚举字典”')
 if f==CRM:vnote='没有应报材料时使用单项 ["none"]。建议在业务层检查 none 与具体材料互斥。'
 if f in DOCS:vnote='每份文件独立提供校验信息。contentType 无固定枚举，应填写文件的实际媒体类型。'
 if k.endswith('.valueRange'):vnote='区间按同一工况的下界和上界填写，单位使用 degreeCelsius。'
 if k=='recordedTime':vnote='每条记录独立维护时间，同一记录中的 value 和 unit 同步提供。'
 if f==ID:vnote=selectcond(f)
 if f==MI:vnote=selectcond(f)
 if f==MP:vnote=selectcond(f)
 if x.endswith('.value') and f in T:
  vnote+='\n组装示例 '+ js({'value':val,'unit':T[f].split(' / ')[0] if source=='工程示例' else readat(p2.ex[source],x[:-5]+'unit')})
 if f==SOC:vnote+='\n官方测试文件含负下界，示意结构。业务采样时请核实 SOC 的实际区间。'
 if f==CHEM:vnote+='\n工程填报优先使用已有体系代码。例如磷酸铁锂可直接选 lithiumIonLFP。'
 if f==MV:vnote='如输出 JSON-LD，请按语义指南第 12–13 页引入自愿数据上下文。'
 if f=='ratedCapacity':vnote+='\n指南第 51 项关联第 11 项容量，同源取值需分别按视图输出。'
 if note:vnote+='\nE 列为原工程备注，若与本版冲突，以 2.0.0 校验规则及适用条件为准。'
 if f in [CYC,WASTE]:vnote+= '\n原字段编号 '+ '、'.join(s[0]for s in rs)
 vnote+='\n示例来源 '+(p2.paths[source] if source!='工程示例' else '工程示例，未使用官方样例值。')
 if f in (TIME,'ratedCapacity','expectedLifetimeYears','expectedLifetimeCyclesRest','powerCapability','internalResistance'):
  vnote+='\n动静态沿用工程管理标签，不表示官方规定的数据来源或更新频率。'
 if f in (CYC,WASTE):nameorigin='2.0.0 合并后的官方名称'
 elif f==MV:nameorigin='2.0.0 新增官方名称'
 elif k.endswith('.valueRange'):nameorigin='按官方对象拆分适用范围'
 elif oldkeys[0]!=k:nameorigin='2.0.0 官方更名'
 elif hids and tname(hids[0])==k:nameorigin='3.4 与官方名称一致'
 else:nameorigin='官方语义名称'
 div=r[1]or'补充信息'
 sub=r[2]or'自愿披露'
 if f==ID:sub='标识符'
 if f==WASTE:div='循环和资源效率';sub='废电池预防与管理'
 if sub=='语义包补齐指标':
  sub=('功率能力' if f in [POWER,'originalPowerCapability','powerCapability'] else '容量、能量和电压' if f in VOLT or f=='ratedCapacity' else '内阻' if 'Resistance'in f else '运行记录' if f in [CYC,ENV,SOC,'negativeEvents'] else '往返能效与自放电率' if f in [SELF,'roundTripEnergyEfficiency'] else '电池生命周期')
 how=next((s[22]for s in rs if s[22] and s[22]!='待确认'),None) or ('系统获取（建议）'if dyn=='Dynamic' and f!='negativeEvents' else '手动填报（建议）')
 owner=joins([s[26]for s in rs if s[26]!='待分配'],'待分配')
 readsrc=next((s[23] for s in rs if s[23] and s[23]!='待确认'),None)or('建议用'+srcnote(f))
 tag='多语言对象'if x in language else '文档可标注语言' if f in DOCS else '否'
 path='$.{}'.format(x)
 vals=[fid,div,sub,label,note,k,officialname,nameorigin,nclass,'\n'.join(oldkeys)or None,classes(f),group(f,x),mcond(f,x),disclosure,types,mainunit,enumstr(f,x),dyn,en,zh,path,nclass,how,readsrc,('是' if tag=='多语言对象'else '否（可标注文件语言）' if f in DOCS else '否'),js(val),owner,vnote,reflong(f,x),history_value(hids)]
 assert len(vals)==30
 z.update({'i':i,'k':k,'fid':fid,'r':vals,'hids':hids,'sample':source,'ekey':ename,'summary':vnote.split('\n')[0]})
 mains.append(z)
byname={z['k']:z for z in mains}
byf=defaultdict(list)
byh=defaultdict(list)
byp={}
for z in mains:
 byf[z['f']].append(z);byp[z['x']]=z
 for k in z['hids']:byh[k].append(z)
def ownerof(x):
 if x in byp:return byp[x]
 z=byf[root(x)]
 for w in sorted(z,key=lambda a:-len(a['x'])):
  if x.startswith(w['x']+'.') or x.startswith(w['x']+'[].'):return w
 for w in z:
  if w['x'].endswith('.value') or w['x']==w['f']:return w
 return z[0]
if __name__=='__main__':
 print(len(mains),len(byf), set(NEW)-{y for f in byf for y in exp(p2,f)},set(byf)-set(fieldseq))
 print(Counter(z['r'][11] for z in mains))
 print(Counter(z['sample']for z in mains))
 print(Counter(z['r'][21] for z in mains))
 print('missing',[q for q in hist if q not in byh and '待确认' not in hist[q][4]])
 print('main Z',max(len(z['r'][25])for z in mains),'AB',max(len(z['r'][27])for z in mains))
