from sources import *
COR={s:t for s,t in zip('antimony arsenic bauxiteAluminaAluminium baryte beryllium bismuth boron cobalt cokingCoal copper feldspar fluorspar gallium germanium hafnium helium heavyRareEarthElements lightRareEarthElements lithium magnesium manganese graphite nickelBatteryGrade niobium phosphateRock phosphorus platinumGroupMetals scandium siliconMetal strontium tantalum titaniumMetal tungsten vanadium none'.split(),'锑 砷 铝土矿/氧化铝/铝 重晶石 铍 铋 硼 钴 焦煤 铜 长石 萤石 镓 锗 铪 氦 重稀土元素 轻稀土元素 锂 镁 锰 石墨 电池级镍 铌 磷矿石 磷 铂族金属 钪 金属硅 锶 钽 钛金属 钨 钒 无关键原材料'.split())}
COR.update(dict(zip('kilogram gram ampereHour milliampereHour percent volt degreeCelsius watt ohm reciprocalHour hour percentPerYear month year temperature'.split(),'千克 克 安时 毫安时 百分比 伏特 摄氏度 瓦特 欧姆 每小时（倍率） 小时 每年百分比 月 年 温度'.split())))
COR.update(dict(zip('leadAcid nickelCadmium nickelMetalHydride lithiumIonNMC lithiumIonLFP lithiumIonLMO lithiumIonLCO lithiumIonNCA lithiumMetal sodiumIon otherChemistry'.split(),'铅酸 镍镉 镍氢 锂离子（镍锰钴） 锂离子（磷酸铁锂） 锂离子（锰酸锂） 锂离子（钴酸锂） 锂离子（镍钴铝） 锂金属 钠离子 其他化学体系'.split())))
COR.update(dict(zip('item model batch electricVehicleBattery lightMeansOfTransportBattery industrialBattery validStatus invalidStatus cadmiumSymbol leadSymbol noneSymbol original reused repurposed remanufactured waste'.split(),'单件 型号 批次 电动汽车电池 轻型交通工具电池 工业电池（>2kWh） 有效 无效 镉符号 铅符号 无化学符号 原始 再使用 改变用途 再制造 废弃'.split())))
VOC=OrderedDict([('battery-category',CAT),('granularity-level','granularity'),('instance-status','dppStatus'),('battery-status','batteryStatus'),('battery-chemical-symbol','chemicalSymbol[]'),('battery-chemistry','batteryChemistry[].value'),('critical-raw-material','criticalRawMaterials[]'),('measurement-unit','unit / binRangeUnit / binValueUnit'),('observed-characteristic','observedCharacteristic')])
def conceptset(p,k):
 if k not in p.voc:return {}
 return {str(p.voc[k].value(s,SKOS.notation)):s for s in p.voc[k].subjects(RDF.type,SKOS.Concept)}
def voclist():
 out=[]
 for k,f in VOC.items():
  oldc=conceptset(p1,k);newc=conceptset(p2,k)
  for c in sorted(set(oldc)|set(newc),key=lambda s:(s in oldc,s)):
   h=COR[c];note=''
   if k=='granularity-level':note='电池护照使用 item。' if c=='item' else '仅通用词表。电池 PUB 不接受该值。'
   elif k=='measurement-unit':
    u=[x for x in fieldseq if c in T.get(x,'').split(' / ')]
    if c=='degreeCelsius':u.extend([z+'.valueRange' for z in VOLT]+['powerLimit[].valueRange'])
    if c in ('hour','degreeCelsius','percent'):u+=['直方图样例使用']
    note=', '.join(u)
   elif k=='battery-chemistry':note='必须再给非空 otherValue。' if c=='otherChemistry' else '不得同时填写 otherValue。'
   elif k=='critical-raw-material':note='仅在没有应填报的清单内材料时单独使用。' if c=='none' else '使用实际命中的材料代码，数组去重。'
   elif k=='battery-category':note={'electricVehicleBattery':'EVB','industrialBattery':'IND','lightMeansOfTransportBattery':'LMT'}[c]+' 子组固定代码。'
   elif k=='battery-chemical-symbol':note='区分化学符号、危害物质和关键原料三套字段。'
   elif k=='battery-status':note='电池生命周期状态。'
   elif k=='instance-status':note='护照实例有效性。'
   elif k=='observed-characteristic':note='新版此表仅有一项。温度范围与环境直方图会使用。'
   out.append([f,'编码变化' if c in oldc else '新增代码',c,h,note,str(oldc.get(c,'—')),k+'.ttl',loc(p2,k,c,'V')])
 enums=NEW['euDeclarationOfConformity[].checksum.algorithm'].rule['enum']
 for s in enums:
  out.append(['五类文档[].checksum.algorithm','新增枚举',s,s.split('Algorithm_')[1].upper().replace('_','-'),'完整字符串保留 spdx: 前缀。每个文档选一种算法。','—','common.schema.json','common.schema.json L'+str(p2.ln('common',re.escape(s)))])
 return out
def errlist():
 out=[]
 for k in ['battery-error-code','common-error-code','core-error-code']:
  A=conceptset(p1,k);B=conceptset(p2,k)
  for c in sorted(set(A)|set(B)):
   desc=lambda p,h:str(p.voc[k].value(h[c],SKOS.definition)) if c in h else '—'
   x=desc(p1,A);y=desc(p2,B)
   if x==y:continue
   stat='移除' if c not in B else '新增' if c not in A else '文案变化'
   found=[]
   for p in (p2,p1):
    for f in fieldseq:
     for f0 in ([f] if p.i==2 else oldnames(f)):
      a,b,u,d=p.pick(f0)
      if c in errcodes(d):found.append(f0)
   if not found:
    found=uniq(x for x in re.findall(r'\b[a-z][a-zA-Z]+\b',x+' '+y) if x in set(cn)|{'multiLanguage','unitValue','relatedResource','histogram'})
   subset=dotjoin(found)
   if len(subset)>145:subset='多个字段共用'
   out.append([c,stat,subset,k+'.ttl',loc(p1,k,c,'V') if c in A else '—',loc(p2,k,c,'V') if c in B else '—'])
 return sorted(out,key=lambda x:(['新增','移除','文案变化'].index(x[1]),x[0]))
def dictrows():
 out=[]
 for f in fieldseq:
  fi=oldnames(f)
  out.append([f,cn[f],joins(ctxiri(p1,x) for x in fi),ctxiri(p2,f),mov(f,p2),roote(p1,f),roote(p2,f),joins(ctxsrc(p1,x) for x in fi),ctxsrc(p2,f)])
 return out
def compare_code(p,f):
 codes=sorted(set(re.findall(r'SEM-(?:COM-|BAT-)?MSG-\d{3}',p.raw[f])))
 return codes
def sample(p,f):
 ns=[f] if p.i==2 else oldnames(f)
 if not ns:return ['—','未定义']
 g=p.pick(ns[0])[0]
 for file in ['batteries-'+g+'.json',view(f)+'-batteries-'+g+'.json']:
  data=p.ex[file]
  if any(k in data for k in ns):
   s='\n'.join(k+' = '+js(data[k]) for k in ns if k in data)
   if len(s)>720 and f==WASTE:
    s=WASTE+' = {\n'+',\n'.join('  "'+k+'": {…}' for k in data[WASTE])+'\n}'
    return [s,file+'（仅列子键）']
   if len(s)>820 or f in [ENV,SOC]:
    q=deepcopy(data[ns[0]])
    if f==SOC:
     if isinstance(q,list):q=q[:1];h=q[0]
     else:h=q
     h['bin']=h['bin'][:1]
    elif f==ENV:
     q['environmentalConditionHistogram']=q['environmentalConditionHistogram'][:1];q['environmentalConditionHistogram'][0]['bin']=q['environmentalConditionHistogram'][0]['bin'][:1]
    elif f in DOCS and type(q)==list:q=q[:1]
    s=ns[0]+' = '+js(q)
    return [s,file+'（节选）']
   return [s,file]
 return ['—','未提供该项']
def examplerows():
 rows=[]
 for f in fieldseq:
  v1,fn1=sample(p1,f);v2,fn2=sample(p2,f)
  rows.append([f,cn[f],vs(f),v1,v2,fn1,fn2,D[f][3]])
 return rows
def hint(i,case):
 if case[-1]:return case[-1].replace('化学体系和 BMS 适用条件需另行判断。','按固定式储能与 BMS 条件另行判断。')
 notes={1:'新版 UPI 必须符合 URI 格式。',2:'最短长度为 8。',4:'SHACL 早已检查多层标识，新版 JSON 也做组合检查。',9:'新版 JSON 仅验字符串，需在语义层校验状态代码。',11:'带上时区，例如 Z 或 +08:00。',13:'新版 email 格式和 SHACL 均不接受 mailto: 前缀。',14:'旧 JSON 要求 URI，新版要求邮件地址。',20:'两版联合校验均不接受空数组。',21:'新版提供专用的无材料代码。',22:'是否为关键材料代码由 SHACL 校验。',26:'旧 JSON 允许空数组，旧 SHACL 仍要求至少一项。',30:'完整 URI 已不符合新版单位词表输入格式。',31:'单位要与具体字段匹配。',33:'通用数字类型允许 0，字段级 SHACL 限制大于 0。',35:'通用数字类型允许负数，字段级 SHACL 限制大于 0。',39:'旧 SHACL 已要求至少一条功率测量。',40:'两版均可省略功率限值的温度区间。',41:'旧版 JSON 已要求该区间，新版 SHACL 也明确检查。',49:'详细组成的语言值上限变化可复现。',50:'此项两版都可给两种语言。',52:'新版允许省略，是否为新电池由业务层核对。',54:'EVB 旧 SHACL 已禁填，新版 JSON 也拦截。',61:'每年百分比应使用 percentPerYear。',63:'RDF 可能折叠单元素数组，JSON 仍应拦截。',65:'单元素数组在 RDF 层不一定能区分，需先做 JSON 校验。',66:'新版 SHACL 补上非负检查，JSON 两版均限制。',67:'词表成员由 SHACL 检查。',73:'新版取消参考测试文本的单值限制。',79:'旧版仅核电池类别词表，新版按子组固定。',80:'JSON 允许出现更多 Core 匹配项，SHACL 限定一个。',82:'value 为字符串不足以通过语义词表校验。',86:'IND 原 SHACL 已禁止 SOCE。',87:'LMT 原 SHACL 已禁止耗尽阈值。',96:'有温度条件时两版都可以附区间。'}
 if i in notes:return notes[i]
 if i in [55,56,57,58,59]:return 'LMT 机器规则放宽，按 BMS 和使用状态判断。'
 t=case[4]
 if len(t)>1 and t[0][1:3]==t[1][1:3]:return '该用例两版结果相同。'
 if len(t)>1:return '该输入在两版的接受结果不同。'
 return '本用例仅对 2.0.0 执行。'
def testrows():
 out=[]
 for i,case in enumerate(json.load(open('cases.json')),1):
  a,b,path,name,tests,note=case
  if i==92:name="沿用旧化学体系字符串数组"
  pair={t[0]:t for t in tests}
  def ret(v,k):
   if v not in pair:return '—'
   return {True:'通过',False:'拒绝',None:'未完成'}[pair[v][k]]
  def label(v):
   if v not in pair:return '—'
   j=pair[v][1];s=pair[v][2];return '均通过' if j and s else '均拒绝' if not j and not s else ('仅 SHACL 拒绝' if j else '仅 JSON 拒绝')
  def errors(v):
   if v not in pair:return '—'
   return dotjoin(errcodes(pair[v][4]))
  out.append([f'T{i:02}',path,a.upper()+' / '+b.upper(),name,ret(1,1),ret(1,2),ret(2,1),ret(2,2),label(2),hint(i,case),errors(1),errors(2)])
 return out
def v5rows():
 out=[]
 for f in fieldseq:
  n=num.get(f,-1)
  if n not in [2,5,12,13,15,31,32,33,34,35,36,37,38,39,40,42,44,*range(51,73)]:continue
  e,l,st,other=[change(a,f)[1] for a in ['evb','lmt','ind','ind']]
  if n in [2,12,34,38,44,67]:e=l=st=other='应填'
  if n==5:e=l=st=other='有资料时填'
  if n==13:e=l=st=other='存在时填'
  if n==15:e=l=st=other='应填，含 none'
  if n in [31,32]:st=other='寿命可按循环数表达'
  if n in [35,42]:e=l=st=other='按适用性'
  if n in [36,37,39]:st=other='部分适用'
  if n in (51,52,53,54,55,56,60):st=other='可充电时'
  if n==59:st=other='可充电且为循环应用'
  if n in (57,58):e=l='适用时';st=other='可充电且适用'
  if n==61:e='应填，新电池可暂缺'
  if 62<=n<=66:l=st='配有 BMS 时';other='不属此项必填范围'
  if 68<=n<=71:e=l=st=other='启用后应填'
  if n==72:e=l=st=other='自愿提供'
  note=business(f)
  if n==15:note='V5 按电池质量占比超过 0.1% 的清单内物质说明。2.0 增加 none。'
  if n==13:note='V5 指汞、镉、铅以外的有害物质。不存在时可省略。'
  if n==5:note='指南将两项列为可选。JSON 要求如给出联系方式对象，网址或邮箱至少一项。'
  if n==51:note='V5 关联第 11 项电池容量。保留 PUB 与 RES3 两个键，核对数据口径。'
  if n==12:note='V5 可附其他体系说明，JSON 用 otherChemistry 搭配 otherValue。'
  out.append([f,cn[f],point(f),e,l,st,other,change('ind',f)[1],note,bms(f)])
 return out
if __name__=='__main__':
 for fun in [voclist,dictrows,testrows,examplerows,v5rows,errlist]:
  x=fun();print(fun.__name__,len(x),[max(len(str(r[k])) for r in x) for k in range(len(x[0]))])
 print('errors',Counter(r[1] for r in errlist()))
 print('missing examples',[(r[0],r[5],r[6]) for r in examplerows() if r[3]=='—' or r[4]=='—'])
