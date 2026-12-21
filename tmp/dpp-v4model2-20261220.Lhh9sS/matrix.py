from onlinebase import *
# Dictionary entries are serialized values, not dictionary reference IRIs.
dictrows2=[]
dictstarts={}
dictunit={}
dictcode={}
def newdict(setname, *parts):
 assert len(parts)==10
 i=len(dictrows2)+2
 dictstarts.setdefault(setname,i)
 dictcode[setname,parts[2]]=i
 dictrows2.append(list(parts))
dictnotes={(a[6].split('.ttl')[0],a[2]):a[4]for a in voclist() if a[6].endswith('ttl')}
for q,k in enumerate(VOC):
 for code,s in conceptset(p2,k).items():
  voc=p2.voc[k];lang=next((str(u) for u in voc.objects(s,SKOS.prefLabel) if u.language in ('en','en-IE',None)),None)or str(voc.value(s,SKOS.prefLabel)or code)
  rawlabel=str(voc.value(s,SKOS.definition)or lang)
  note=dictnotes[k,code]
  out=code
  path='$.'+VOC[k]
  j=p2.paths[k]+' L'+str(line(p2,k,code,'V'))
  if k=='measurement-unit':
   path='unit、binRangeUnit、binValueUnit'
   names2=[y for y in NEW if y.endswith('.unit') and code in unitlabel(root(y),y).split(' / ')]
   if code in ('hour','percent','degreeCelsius'):names2.append('直方图（示例）')
   note=('用于 '+ '、'.join(names2)+'。' if names2 else '')+'具体字段按相应 SHACL 约束。'
   dictunit[code]=len(dictrows2)+2
  if k=='granularity-level' and code!='item':out='不用于电池护照'
  if k=='battery-chemical-symbol':
   note='表示无相应化学符号。与关键原材料代码 none 区分。' if code=='noneSymbol' else '按电池实际标识填写。'
  if k=='observed-characteristic':
   path='valueRange.observedCharacteristic\nenvironmentalConditionHistogram[].observedCharacteristic'
   note='温度区间的观测特性固定为 temperature。2.0.0 观测特性词表仅此一项。'
  if k=='battery-chemistry' and code=='otherChemistry':note='value 选择此代码时，须给非空的 otherValue。'
  newdict(k,'EU-'+k.upper(),'官方 TTL 词表',code,COR[code],lang,out,path,note,rawlabel,j)
for c in ALG:
 lab=c.split('Algorithm_')[1].upper().replace('_','-')
 newdict('checksum','EU-CHECKSUM-ALGORITHM','JSON 枚举',c,lab+' 校验算法',lab,c,'五类文档的 [].checksum.algorithm','每份文件选择一种，保留 spdx: 前缀。checksumValue 填对应文件的校验值。',c,p2.paths['common']+' L'+str(p2.ln('common',re.escape(c))))
newdict('boolean','EU-COLLECTION-MARK','JSON 常量','true','分类收集标识已确认','Separate collection marking','true','$.separateCollectionSymbol','JSON 布尔值。提交时不加引号。','const = true',p2.paths['pub-batteries']+'#/properties/'+COLL)
for s,name,en in [('core','核心规范','Core'),('batteries','电池通用规范','Batteries'),('evb','EV 子组','EVB'),('lmt','LMT 子组','LMT'),('ind','IND 子组','IND')]:
 k=s+'-manifest';url=p2.man[k]['id']
 newdict('versions','EU-CONTENT-SPEC','本版标识',s,name,en,url,'$.contentSpecificationIds[]','按本版样例提供 Core、电池和一个对应子组的完整标识。' if s in ('core','batteries') else '仅供 '+gr[s]+' 使用，配套类别代码为 '+catcode[s]+'。',url,p2.paths[k]+'#/id')
assert len(dictrows2)==91
info=[]
def intro(k,what,body,where=None,source=None,url=None,xtra=None):
 info.append(([k,'说明-'+str(len(info)+1).zfill(2),what,'通用',where,None,None,body,xtra,None,None,source or '工程化 v4.0 · 语义模型 2.0.0',None,None],url))
intro('版本','工程化 v4.0 ｜ 语义模型 2.0.0','本表保留原工程化 v4.0 的工作表和列。83 个工程字段覆盖 68 个顶层属性。主表 F 为工程名，U 为 JSON 路径。点击 U 查看子项。','欧盟委员会 · 资源与文档','官网资源页列示 2026-12-18，复核于 2026-12-20。',UWEB)
intro('依据','DPP Registry 语义资源包','Core、电池组与 EVB、LMT、IND 子组统一采用 2.0.0。以压缩包内的 Schema、SHACL、词表、上下文及测试样例为准。','下载官方语义资源 ZIP','semantics/README.md · 2026-12-17',UZIP,'资源包 SHA-256\n'+p2.sha)
intro('依据','数据点指南与适用条件','业务条件参考欧委会电池数据点指南 V5。下载件封面标注 2026-12-23，晚于本表核对日 2026-12-20。此日期为封面日期。按需复核后续正式文本。','电池数据点指南 V5（PDF）','Digital Batteries Passport – data points by category, Version 5',UV5)
intro('依据','语义实现与扩展数据','JSON Schema 校验结构与格式，SHACL 校验语义图及词表。voluntaryData 按指南放置补充对象，使用 JSON-LD 时要配置相应的上下文。','DPP Registry Semantic Data Guide（PDF）','Semantic Data Guide · pp.12–13',UGUI)
intro('对照基准','钉钉 · 工程化4.0','只用“工程化4.0”工作表 A1:U133。按 E 列识别语义路径，展开合并单元格，用 G、H、I 核对分类、必填与披露权限。原表 F、J、K、L、O 用于结构、示例及取值核对。','打开在线工程化4.0',online_title+' · 工程化4.0 · s2 · 2026-12-20',live)
intro('对照基准','132 行在线数据','90 行列明语义字段，42 行未填 E 列。按共享内容和嵌套对象拆合后，79 个工程字段可回溯。另补齐 3 个识别字段，新增 voluntaryData。','在线原表第 2 至 133 行')
intro('对照基准','优先复核披露权限','按 E 列锚定，原表第 88、99、104 行分别为 ratedCapacity、powerCapability 和 roundTripEnergyEfficiency。三项在原表为公开，2.0.0 按 RES3 提供。','在线4.0变更对照 · E 列筛选')
intro('字段口径','电池分类与适用范围','EV 对应官方 EVB。LMT 为轻型交通工具电池。IND 为容量超过 2 kWh 的工业电池。主表保留 IND-other、IND-BESS 业务细分，机器校验共用 IND。固定式储能条件以 M 列为准。','主表 K、M 列')
intro('字段口径','必填规则','M 必填，C 条件必填或组合必填，V 选填，N/A 业务不适用。L 列表达业务适用性。此页 G 列表达 JSON 层规则，H 列另列 SHACL 和使用条件。','主表 L、M 列')
intro('字段口径','路径与嵌套','[] 代表数组中的一项。父项可省略时，子项必填仅在父项存在时成立。多语言对象的键是动态语言标签。被禁用的父项及其子树均不输出。','主表 U 列')
intro('字段口径','披露视图','PUB 公开。RES1 面向具有合法权益的主体、公告机构、成员国主管机关和欧委会。RES2 为公告机构、主管机关及欧委会。RES3 为具有合法权益者的单个电池信息。','主表 N 列')
intro('字段口径','规范标识与枚举','普通受控字段使用词表代码，保留大小写。contentSpecificationIds 使用完整 URI，checksum.algorithm 保留 spdx: 前缀。示例中的文件名和媒体类型不代表限制清单。','主表 P、Q 列和枚举字典')
intro('字段口径','多语言与国家代码','多语言对象至少有一个 xx-XX 形式语言键，值为相应语言文本。文件语言使用同样的标签形式。生产国家或地区为两位大写字母，格式匹配不等同于代码已核实。','主表 O、Y 列')
intro('字段口径','内部备注与责任分工','E 列链接到在线 4.0 对照行。R 列沿用在线 O 列标签，BMS 表示由电池管理系统提供的动态类记录。原表 P 列出厂值标记放在 AB 列。采集方式、责任部门与动静态属于工程信息。','主表 E、R、S、T、W、X、AA 列')
intro('字段口径','示例与字段组装','主表 Z 列按 U 路径给出 JSON 字面值，78 条取自官方样例，5 条为工程示例并单独标注。计量行的 value 与同级 unit 一并提交。切换类别时要同步变更子组标识、类别代码与适用字段。','主表 Z、AB 列','semantics/products/batteries/subgroups/{evb,lmt,ind}/2.0.0/tests/conforms/')
intro('字段口径','覆盖范围和查找','规则区按电池类别列出全部有效路径及禁填根字段。含 221 条去重路径。I 至 N 列沿用原表默认隐藏，可展开查看约束、来源和主表链接。','规则与映射 G 至 N 列')
intro('对照规则','原表必填标记','在线 H 列中 M 为必填，C 为条件项，V 为自愿项。M1、V1 为原表预留项，D 为系统选填项，均不直接作为语义模型的机器校验要求。','在线4.0变更对照 H 列')
intro('对照规则','共用与拆分','对照页每条原始记录占一行。源表第 35、96、97、102、108、126 行拆为多个工程项，字段来源页逐项列出。第 40–44 行共用合规测试结果，第 57–62 行共用详细组成。','在线4.0变更对照、字段来源核对')
intro('对照规则','BMS 及新电池','V5 指南第 17 页提示第 61 至 71 项可能随电池状态变化而更新。采集频率由项目另行确定。SOCE 和使用期数据按实际适用性给出，不代填缺失的测量值。','主表 M、R、AB 列')
for a in G:
 c=fcount(p2,a)
 intro('分类统计',gr[a]+' 顶层校验','四个视图去重后，'+str(c['必填'])+' 项必填，'+str(c['选填'])+' 项选填，'+str(c['禁填'])+' 项禁填。禁填项为 '+'、'.join(f for f in fieldseq if change(a,f)[1]=='禁填')+'。','JSON Schema 和 SHACL 综合口径')
def getdefs():
 dd={}
 for k in ['common-vocabulary','core-vocabulary','battery-vocabulary','voluntary-data-vocabulary']:
  voc=p2.voc[k]
  for s,n in voc.subject_objects(SKOS.notation):
   t=voc.value(s,SKOS.definition) or voc.value(s,SKOS.prefLabel)
   if t:dd[str(n)]=str(t)
 return dd
sdefs=getdefs()
rdefs={'value':'Numerical value of the measurement.','unit':'Unit code for this value.','url':'URI of the linked file.','contentType':'Media type of this file.','language':'Language tag for this file.','resourceTitle':'Display title of this file.','checksum':'Integrity information for a single file.','checksumValue':'Digest of the corresponding file.','algorithm':'Algorithm used for the file digest.','bin':'Distribution across intervals.','binValue':'Non-negative statistic associated with this interval.','lowerBound':'Lower limit of this interval.','upperBound':'Upper limit of this interval.','binValueUnit':'Measurement unit used for bin values.','binRangeUnit':'Unit used for interval boundaries.','observedCharacteristic':'Characteristic represented by the interval.','otherValue':'Name of the chemistry when otherChemistry is selected.'}
descchild={'unit':'按本字段的允许单位提交词表短代码，保留大小写。','value':'填数值，计量单位单独放在同级 unit。','contentType':'填写文件的实际媒体类型，例如 application/pdf。Schema 未列固定枚举。','url':'填文件 URI。文件可访问性与内容完整性需另行核实。','language':'文件语言可省略，提供时采用 xx-XX 形式。','resourceTitle':'可选的文件标题。','checksum':'本文件的校验信息。两项子字段都必须提供。','algorithm':'选择一个允许的算法代码，保留 spdx: 前缀。','checksumValue':'填写文件校验值。Schema 仅限字符串，摘要应由对应文件计算。','bin':'至少填写 1 个区间，每项提供上下界和对应统计值。','binRangeUnit':'标识区间边界的单位。','binValueUnit':'标识各区间统计值的单位。','binValue':'区间统计值须大于等于 0，单位取 binValueUnit。','lowerBound':'本区间下界，与上界使用同一单位。','upperBound':'本区间上界，与下界使用同一单位。','observedCharacteristic':'本版观测特性词表仅列 temperature。','recordedTime':'每一条自放电率记录独立填写，时间必须包含时区。','otherValue':'选择 otherChemistry 时必填非空字符串，其他体系禁填。'}
def rdesc(f,x):
 tail=x.split('.')[-1]
 if x==CHEM+'[].value':return 'Battery chemistry code for this entry.'
 if x==f:return sdefs.get(f,TEXT[ownerof(x)['k']][0])
 if x in byp:return TEXT[byp[x]['k']][0]
 return rdefs.get(tail,sdefs.get(tail,TEXT[ownerof(x)['k']][0]))
def restrict(x,a,b):
 f=root(x);n=NEW[x];d=n.rule;parts=[]
 if x==SPEC:
  parts+=['数组元素不重复。电池层、匹配的子组层标识各 1 条。'+('Core 标识至少 1 条。'if b=='pub'else '仅 JSON 时整项可省略，SHACL 要求电池层及子组层。'),'2.0.0 采用的三条标识',*p2.ex[b+'-batteries-'+a+'.json'][SPEC]]
  return '\n'.join(parts)
 if f==CAT:return '匹配 '+catcode[a]+'，SHACL 限定为该精确值。'
 for key,label in [('minLength','长度下限 '),('minItems','最少条数 '),('minProperties','最少语言键 '),('minimum','最小值 '),('format','格式 '),('pattern','正则 ')]:
  if key in d:parts.append(label+str(d[key]))
 if d.get('propertyNames'):parts.append('语言键 '+d['propertyNames']['pattern']+'，语义值为带语言的文本。')
 if d.get('uniqueItems'):parts.append('数组条目不得重复。')
 if 'const'in d:parts.append('常量 '+js(d['const']))
 if 'enum'in d:parts.append('限 '+str(len(d['enum']))+' 个值，见 J 列。')
 for q,label in [(d,'必填成员 '),(d.get('items',{}),'每项必填 ')]:
  if 'required' in q:parts.append(label+'、'.join(q['required']))
  if q.get('additionalProperties')==False and q.get('type')=='object':parts.append('对象不接受额外属性。')
 if 'anyOf'in d:parts.append('至少满足一组：'+' / '.join(' + '.join(s['required']) for s in d['anyOf']))
 if 'dependentRequired'in d:parts.append('modelIdentifier 和 batchNumber 双向依赖。')
 if x==CHEM:parts.append('当且仅当 value 为 otherChemistry 时给出 otherValue。')
 if x in [TIME, SELF+'[].recordedTime']:parts.append('含秒和时区，使用 Z 或 ±hh:mm。')
 if x in [t+'.value'for t in LIFE]:parts.append('SHACL 要求数值 > 0。')
 if x==MV:parts.append('空模式 {}，未限定属性或类型。语义指南按对象处理。')
 if x=='granularity':parts.append('SHACL 正则 ^item$，忽略大小写。工程统一小写。')
 if x==MC+'.manufacturerEmail':parts.append('SHACL 要求普通邮箱，不含 mailto:。')
 if x=='manufacturingDate':parts.append('使用有效年月，RDF 数据类型为 xsd:gYearMonth。')
 if x.endswith('binValue'):parts.append('SHACL 同样限定非负。')
 if x==CRM:parts.append('无须报告的材料时，按词表选 none。')
 if x.endswith('.valueRange'):parts.append('SHACL 将特性和单位固定为 temperature 与 degreeCelsius。')
 return '\n'.join(uniq(parts))or'按 F 列类型及 G、H 列条件填写。'
def allowed(f,x,a):
 leaf=x.split('.')[-1]
 if f==CAT:return catcode[a]
 if x==SPEC:return 'Core、Batteries、'+a.upper()+' 对应 manifest.json 中的 id。'
 if f==CHEM and leaf=='otherValue':return 'otherChemistry 的配套说明。'
 if f in urg:return 'item' if f=='granularity' else '、'.join(unitlist[urg[f]])
 if f==COLL:return 'true'
 if leaf=='algorithm':return '\n'.join(ALG)
 if leaf=='observedCharacteristic':return 'temperature'
 if x.endswith('.valueRange'):return 'temperature / degreeCelsius'
 if leaf in ['binRangeUnit','binValueUnit']:
  use=('percent'if f==SOC else 'degreeCelsius')if leaf=='binRangeUnit'else'hour'
  return 'measurement-unit.ttl，示例用 '+use+'。'
 if f in T and leaf not in ['recordedTime','notInUseTemperatureRangeTest']:return unitlabel(f,x)
 return None
def specific(f,x,a,b,m,s):
 if m=='禁填':return '该子组禁止提供此属性，整个子树省略，不发 null 或空对象。'
 if f==SPEC and b!='pub':return 'SHACL 要求电池及子组标识各 1 条。受限视图 JSON 允许省略本键。建议与公开视图一样提供三条标识。'
 if x==f:
  r=selectcond(f)
  if a=='ind' and num.get(f)in (51,52,53,54,55,56,59,60):r=r.split('。',1)[-1]
  return 'SHACL '+s+'。'+r
 n=NEW[x]
 if n.status=='组合必填':return selectcond(f)
 if f==CHEM and x.endswith('.value'):return '每个化学体系对象都要给出受控代码。选择 otherChemistry 时还需提供 otherValue。'
 if x in byp and x.endswith('.valueRange'):return mcond(f,x)
 if x in language:return '父对象存在时须提供至少一个语言键，值为该语言的说明。'
 if f==ENV and x.endswith('environmentalConditionHistogram'):return mcond(f,x)
 tail=x.split('.')[-1]
 context='父项存在时必填。' if n.status=='必填' else ''
 if x.endswith('.value')and f in LIFE:return context+'数值须大于 0，配套单位为 '+T[f]+'。'
 if tail=='observedCharacteristic' and f!=ENV:return context+'观测特性固定为 temperature。'
 if tail=='unit':return context+'使用 '+unitlabel(f,x)+'。'
 if tail in descchild:return context+descchild[tail]
 return context+(mcond(f,x) if x in byp else selectcond(f))
def rule_source(f,x,a,b,ban):
 # Replace shared example subgroup identifiers only for schema declarations in the corresponding product subgroup.
 text=srcjson(f,x,a,b,False,ban)
 text=re.sub(r'\b(pub|res[123])-(evb|lmt|ind)\.schema\.json',lambda mt: mt[1]+'-'+a+'.schema.json',text)
 s=src1(p2,a,b,[f],'S')
 src=[text]
 if s!='—':src.append(s)
 if not ban and f in num:src.append('指南 V5 '+point(f))
 if f==MV:src.append('Semantic Data Guide pp.12–13')
 return joins(src)
ruleitems=[];rulekeys={};seenrules=set()
for f in fieldseq:
 for a in G:
  for b in views(f):
   m=p2.jreq(a,b,f);s=p2.sreq(a,b,f);ban=act(p2,a,b,f)=='禁填'
   for x,n in exp(p2,f).items():
    if ban and x!=f:continue
    assert (a,b,x) not in seenrules
    seenrules.add((a,b,x))
    z=ownerof(x);k=z['k']
    ref=rule_source(f,x,a,b,ban)
    y='语义结构' if not ban else '类别禁填'
    if x==f and not ban:y='顶层属性'
    elif not ban and x in byp:y='工程字段'
    title=k if x in byp else (f if f==x else x.split('.')[-1])
    if x==f:q=m
    else:q={'组合必填':'组合必填','选填':'选填','必填':'父项内必填','条件必填':'条件必填'}[n.status]
    cond=specific(f,x,a,b,m,s)
    rem='JSON not: {}，SHACL maxCount = 0。' if ban else restrict(x,a,b)
    u=None if ban else allowed(f,x,a)
    t='禁止出现'if ban else dtype(x)
    keyid=gr[a]+'-'+b.upper()+'-'+str(len(ruleitems)+1).zfill(3)
    rr=[y,keyid,title,gr[a],'$.'+x,t,q,cond,rem,u,rdesc(f,x),ref,z['r'][29],'第'+str(z['i'])+'行']
    ix=len(info)+len(ruleitems)+2
    if not ban:rulekeys.setdefault(x,ix)
    ruleitems.append((rr,z,x,a,b,ban))
assert set(rulekeys)==set(NEW)
if __name__=='__main__':
 print('rules',len(ruleitems),'dictionary',len(dictrows2), 'path',len(rulekeys),Counter((a,b)for _,_,x,a,b,_ in ruleitems))
 print('actual path mappings',len(set(z['k']for t,z,*_ in ruleitems)))
 print('current S5',len(srcsheets[4]),len(byh))
