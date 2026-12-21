from vocab import *
from collections import OrderedDict
WT=OrderedDict()
def reg(name,title,descr,headers,widths,rows,freeze=2,key=(),mark=(),mono=(),cent=(),color='blue',fontsize=10):
 heads=headers.split('|')
 rows=list(rows)
 assert len(heads)==len(widths) and all(len(r)==len(heads) for r in rows),name
 assert all(isinstance(c,(str,int,float)) for r in rows for c in r),name
 WT[name]=dict(name=name,title=title,desc=descr,cols=heads,widths=widths,data=rows,freeze=freeze,key=key,mark=mark,mono=mono,cent=cent,color=color,fs=fontsize)
def rule_summary(f):
 if f==SPEC:return '三层版本 URI'
 if f in (SOC,ENV):return ('percent、hour' if f==SOC else 'temperature、degreeCelsius、hour')+'（示例）'
 if f in VOLT or f==POWER:return T[f]+' / 区间 degreeCelsius'
 if f in T:return T[f]
 if f==CAT:return 'electricVehicleBattery\nlightMeansOfTransportBattery\nindustrialBattery'
 if f=='batteryStatus':return 'original / reused / repurposed / remanufactured / waste'
 if f=='dppStatus':return 'validStatus / invalidStatus'
 if f=='granularity':return 'item'
 if f==CHEM:return '11 项，含 otherChemistry'
 if f=='criticalRawMaterials':return '35 项，含 none'
 if f=='chemicalSymbol':return 'cadmiumSymbol / leadSymbol / noneSymbol'
 if f in DOCS:return '8 种校验算法'
 if f=='separateCollectionSymbol':return 'true'
 return '—'
def most_rows():
 for f in sorted(fieldseq,key=sortkey):
  if not diff(f):continue
  kind,m,n,act0,ext=D[f]
  yield [cn[f],f,kind,names(f),m,n,act0,vs(f),applies(f),priority(f),jdiff(f),ext or '—',point(f)]
reg('字段差异','需要调整的 56 个顶层字段','以 2.0.0 为主键。51 项同名 JSON 规则变化，4 项涉及改名、重组或新增，另有 1 项仅 SHACL 放宽。一个字段有多项变化时只记一行。','中文名称|2.0.0 字段|主要变化|1.0.0 字段|1.0.0 原规则|2.0.0 新规则|建议处理|视图|适用类别|改造建议|JSON 比较|补充核对|V5 定位',[21,36,17,32,35,46,43,11,14,15,16,41,18],most_rows(),2,(1,),(2,9,10),(1,3),(2,7,8,9,10,12),'blue')
def main_rows():
 for f in fieldseq:
  k,m,n,act0,e=D[f]
  yield [f,cn[f],machine_state(f),vs(f),*[cond_str(f,a) for a in G],names(f),tps(f,p1),tps(f,p2),rule_summary(f),tip(f),act0,point(f),bms(f)]
reg('全量及必填','全部 68 个顶层字段与电池分类','EVB 电动汽车、LMT 轻型交通工具、IND 容量大于 2 kWh 的工业电池。箭头表示 1.0.0 → 2.0.0。必填和禁填合并两层规则，单层差异见「分类校验」。','2.0.0 字段|中文名称|变化归类|视图|EVB 规则|LMT 规则|IND 规则|1.0.0 字段|原类型|新类型|2.0.0 单位或代码|适用条件与说明|工程处理建议|V5 定位|建议数据来源',[36,21,16,11,16,16,16,32,15,15,31,42,39,17,21],main_rows(),2,(0,),(2,4,5,6),(0,7),(2,3,4,5,6,8,9,13),'blue')
reg('工程化4.0','本地工程化 v4.0 的 92 行映射','保留原行号、字段 ID、原中文名称与原 JSON 路径。处理建议按这一行本身判定，父项规则另列。新版 voluntaryData 没有旧行，请另行按需新增。','原行号|原字段 ID|原数据项名称|工程化字段名称|处理建议|调整类型|2.0.0 对应路径|迁移说明|视图|新版父项规则|本地表原 JSON 路径|新版顶层字段|原表动静态',[10,14,24,36,13,18,45,48,11,33,44,36,14],v4rows(),3,(3,6),(4,5),(1,3,6,10,11),(0,1,4,8,12),'teal')
reg('子字段对照','嵌套结构与子字段去向','143 条旧子路径逐条映射，另列 21 条新增子路径。[] 表示每个数组元素。必填以父对象存在为前提。10 项废电池信息和旧自放电率容器映射至新版顶层。','新版顶层字段|子项中文名|变化类型|1.0.0 路径|2.0.0 对应路径|旧类型|新类型|旧要求|新要求|调整与保留规则|适用类别|旧定义位置|新定义位置',[34,19,17,42,43,14,14,14,14,45,16,43,43],childrows(),2,(0,4),(2,8),(0,3,4,11,12),(2,5,6,7,8,10,11)[:6],'blue')
reg('分类校验','JSON Schema 与 SHACL 分别要求什么','68 项 × 3 类，加受限视图 contentSpecificationIds 的 9 行。未声明表示本层没有该属性的显式规则。行号从原始文件第 1 行起算。','2.0.0 字段|类别|视图|顶层要求变化|旧 JSON|新 JSON|旧 SHACL|新 SHACL|适用说明|1.0.0 字段|旧 JSON 位置|新 JSON 位置|旧 SHACL 位置|新 SHACL 位置',[36,10,11,16,13,13,14,14,42,34,35,35,35,35],packrows(),3,(0,),(3,4,5,6,7),(0,9,10,11,12,13),(1,2,3,4,5,6,7),'blue')
reg('业务适用','指南 V5 的适用条件与 BMS 数据来源','选取有条件、易混淆或涉及动态采集的 40 项。固定式储能与其他 IND 共用机器规则。最后一列为工程建议。V5 文件封面日期晚于公布日期，详见「来源与口径」。','2.0.0 字段|中文名称|V5 数据点|EVB 适用性|LMT 适用性|IND 固定式储能|IND 其他|IND 机器|填报条件或例外|建议来源（非官方）',[36,21,16,20,20,23,23,13,48,22],v5rows(),2,(0,),(7,),(0,),(2,3,4,5,6,7),'teal')
reg('词表与单位','词表代码、单位和文档校验算法','9 张受控词表共 77 个代码，另有 8 个算法枚举。通用粒度 model 和 batch 不适用于电池。算法保留 spdx: 前缀。相同单位代码可关联多项数据。','适用字段|变化|2.0.0 提交代码|中文含义|字段要求或使用范围|1.0.0 完整 URI|词表或来源|2.0.0 定位',[34,14,36,21,48,51,31,32],voclist(),1,(2,),(1,),(0,2,5,6,7),(1,),'teal')
reg('报文样例','两版官方 JSON 样例对照','优先提取 EVB 完整样例，不适用于 EVB 的字段采用 LMT。直方图只列第一组和首个分箱。节选用于比较结构，不代表业务默认值。','2.0.0 字段|中文名称|视图|1.0.0 示例片段|2.0.0 示例片段|旧来源|新来源|填报与迁移提示',[34,20,10,62,62,26,26,40],examplerows(),1,(0,),(2,),(0,3,4),(2,),'teal',9)
reg('校验实测','96 个边界场景的本地验证','每次只修改官方分视图样例中指定的数据。共 150 组版本输入。两层独立验证，「—」为未执行。通过仅代表本地该层未报错。','编号|被测字段|分类与视图|变更输入|旧 JSON|旧 SHACL|新 JSON|新 SHACL|新版结论|说明|旧 SHACL 码|新 SHACL 码',[10,39,15,37,12,13,12,13,21,42,31,31],testrows(),2,(1,),(4,5,6,7,8),(1,10,11),(0,2,4,5,6,7,8),'gold')
reg('词义与映射','JSON-LD 字段 IRI 与校验错误码','通过 context 展开顶层术语，并核对对应 SKOS Concept。IRI 用于语义定位，不能直接当作提交值。错误码列显示顶层直接关联的主码，未递归罗列子属性错误。','2.0.0 字段|中文名称|1.0.0 字段 IRI|2.0.0 字段 IRI|新版 @set 路径|原规则主码|新规则主码|旧上下文|新上下文',[36,20,51,51,41,28,28,31,31],dictrows(),2,(0,),(5,6),(0,2,3,4,5,6,7,8),(),'gold',9)
reg('错误码','校验错误码的增删与说明变化','按 SKOS notation 与 definition 比较。新增 2 项、撤销 12 项、同码文本变动 79 项。文本调整未直接计作字段规则变化。关联键为 Schema 或词表文本中的检索线索。','错误码|变化|关联键（供检索）|文件名|1.0.0 文件位置|2.0.0 文件位置',[24,16,49,31,34,34],errlist(),1,(0,),(1,),(0,2,3,4,5),(1,),'gold')
def ruleRows():
 r=[]
 def add(t,topic,x,y,h,src):r.append([t,topic,x,y,h,src])
 for a in G:
  A=p1.ex['pub-batteries-'+a+'.json'][SPEC];B=p2.ex['pub-batteries-'+a+'.json'][SPEC];cat=p2.ex['pub-batteries-'+a+'.json'][CAT]
  add('版本锁定',a.upper()+' 三层标识',js(A),js(B),'电池类别固定为 '+cat+'。按数组提交，保留完整 URI。','pub-batteries-'+a+'.json\n'+a+'/2.0.0/manifest.json')
 add('版本锁定','路径变化','/core、/product/batteries、/subgroup','增加 /semantics/ 前缀，product 和 subgroup 使用复数。','模板、词表 IRI、JSON-LD context、$id 与依赖解析同时迁移，不要只替换版本数字。','README.md §2')
 add('版本锁定','层级兼容','当前归档基线为 1.0.0。','电池层依赖 Core，子组依赖电池层。manifest 要求上层版本 ≥2.0.0 且 <3.0.0。','2.0.0 三层一起锁定。勿把正则通过当作版本组合有效。','5 个 manifest.json\n实测 T81')
 add('版本锁定','子组匹配','1.0 子组 SHACL 要求匹配自身子组 URI。电池类别在通用层限制为类别词表。','2.0 通用层检查任一合法子组标识，独立子组规则再检查类别代码。','固定使用 EVB 文件实测，标识错写 IND 仍通过。按标识选择文件前后都应检查类别一致性。','实测 T05、T19、T79')
 add('版本锁定','三层标识的计数','1.0 JSON 主要限制每项格式与去重，SHACL 已核查分层标识。','2.0 PUB 对三层分别匹配。产品、子组在 JSON 限为各一项。Core 的单项上限在 SHACL。','JSON 没有写死 minItems=maxItems=3。建议各给一条，避免无关标识。','core.schema.json\npub-batteries.schema.json\nT04、T80')
 add('披露视图','PUB','Core 与电池公开字段。','仍为公开视图，新增 voluntaryData。','按标准公开字段输出。自愿内容先做公开性核对。','pub-batteries.schema.json')
 add('披露视图','RES1','合法利益相关人、公告机构、成员国有关部门与欧委会。','四个原有业务字段归属未变。','详细组成、备件、拆卸、安全措施。不得因文档改为数组而改作公开内容。','res1-batteries-shapes.ttl 标题')
 add('披露视图','RES2','公告机构、成员国有关部门与欧委会。','合规测试报告结果归属未变。','报告仍在该受限视图。','res2-batteries-shapes.ttl 标题')
 add('披露视图','RES3','针对单块电池具有合法利益的人员。','单体电池层的状态和运行数据。旧循环两项并作一项。','视图反映字段分组，不能据此单独判断某一组织的实际访问授权。','res3-batteries-shapes.ttl 标题')
 add('披露视图','受限视图的公共元数据','受限样例包含 contentSpecificationIds。','2.0 三个受限视图的官方示例都增加其余五个核心属性。独立的 resN 文件不直接继承 core.schema.json。','避免将示例中出现的五个核心键直接统计成新增业务项或独立受限必填项。','res1–res3-batteries-evb.json\nT06')
 add('共用结构','报文根类型','PUB 继承 core 对象。多个受限 Schema 根未写 type。','每个视图显式声明 type=object。','拒绝根节点为数组、数字、布尔值、字符串或 null 的数据。','各分组 4 类 *.schema.json')
 add('共用结构','单位与特性','值使用完整词表 URI。','代码使用 skos:notation。JSON 常只检查 string，SHACL 校验词表与字段级单位。','仅替换受控值。链接、UPI 和内容规范 ID 不可截成短码。','common-shapes.ttl\n实测 T30、T31、T67')
 add('共用结构','多语言','JSON 两版都按语言键对象校验。部分 1.0 SHACL 设 maxCount=1。','保持至少一键，键匹配 ^[A-Za-z]{2}-[A-Za-z]{2}$。详细组成和非使用温度测试移除单值限制。','不要把全部多语言字段误报为新增。仍须保证语言键与实际内容一致。','common.schema.json\nT49、T50、T73–75')
 add('共用结构','文档及完整性','单份，必填 contentType 与 url。','非空去重数组，每份新增 checksum，包含 algorithm 与 checksumValue。未见固定的 MIME 枚举。','示例或占位值不能证明实际完整性。对附件访问及下载内容另作校验。','common.schema.json\ncommon-shapes.ttl\nT42–T47')
 add('共用结构','直方图','binValue 已要求非负，数组元素附额外键限制。','SHACL 补非负，元素的 unevaluatedProperties=false 移除。SOC 外层改单对象，环境图仍为数组。','区间边界可按实际观测量取值。binValue 非负不代表温度下界必须非负。','res3-batteries.schema.json\nT65–T68、T91')
 add('共用结构','JSON-LD 数组与上下文','上下文相对导入，单元素列表在往返转换时可能被折叠。','绝对 URI 组合上下文。14 个顶层字段涉及 15 个 @set 路径，含内部 bin。','回归单元素数组、单图分箱和文档数组。详见「词义与映射」。','5 个 *-context.jsonld')
 add('共用结构','错误码与引用','常见 message 标注与 $ref。','常见 errorMessage、if/$ref/else:false，以及各术语文件版本信息。','引用包装和文案调整未单独计作业务变化。校验器需支持 Draft 2020-12 与所需格式断言。','README.md §2\n错误码页')
 add('共用结构','时间戳','旧 JSON 已有 date-time 格式声明。','lastUpdated 和逐条 recordedTime 在 SHACL 显式要求日期时间和时区。','建议使用 2026-12-01T12:10:11Z 或带 ±HH:MM 的合法时间。','core-shapes.ttl\nres3-lmt-shapes.ttl')
 add('共用结构','关键材料和空值','关键原料 JSON 未要求非空，SHACL 已要求至少一项。','无清单内材料使用 ["none"]。可缺省项与 null 含义不同。','建议应用层额外检查 none 与具体材料互斥，不能用空数组代替。','T20–T25、T53')
 add('共用结构','未声明键','普通 JSON Schema 根没有全局关闭额外属性。','旧名称可能被 JSON 略过，但未映射到 context 的字段可触发 SEM-COM-MSG-013。','按版本生成允许键清单，先做结构校验，再做语义校验。','common-shapes.ttl\nT10、T62')
 return r
reg('版本与规则','模型标识、披露视图与跨字段规则','前三行给出各电池分类可直接核对的完整标识。业务字段的视图按官方文件归属比较，未发现既有业务项在 PUB 与受限视图之间迁移。','主题|核对项|1.0.0|2.0.0|对接建议|文件或用例',[16,24,52,55,49,31],ruleRows(),2,(1,),(0,),(),(0,),'gold')
def sourceRows():
 r=[]
 def add(k,n,desc,link='—',other='—'):r.append([k,n,desc,link,other])
 add('官方发布','DPP 资源与文档目录','技术资源目录的语义包标注 2026-12-18。',UWEB,'网页日期与包内版本日期分开记录。')
 add('官方发布','2.0.0 发布说明','第 2 节列出结构、校验、受控词表及可缺省条件。',UREP,'包内 README.md 的发布时间为 2026-12-17。')
 add('原始文件','1.0.0 归档','使用本地归档 ZIP 原件，旧版原始目录为 eu-dpp-registry-20261030/01_官方原文。',p1.zfile.name,'SHA-256\n'+p1.sha)
 add('原始文件','2.0.0 归档','使用本地 2026-12-18 发布包 ZIP，目录 eu-dpp-update-20261218/官方原文。',UZIP,'SHA-256\n'+p2.sha)
 add('原始文件','Semantic Data Guide','语义文件分层及视图说明。第 3 页提到本版测试环境尚未实现护照报文核验。',UGUI+'#page=3','本文件的测试结果仅来自本地，对实际线上注册结果不作推断。')
 add('业务说明','电池数据点指南 V5','仅作为适用性与例外的辅助材料，页码按 PDF。第 4 页列主要更新。',UV5,'官网已提供，封面标注 2026-12-23，晚于核查日 2026-12-20。不能当作 Schema 版本或单独作为法规结论。')
 add('本地映射','工程化 v4.0','使用本地“工程化v4.0”工作表第 2–93 行。保留本地原称、工程名与原路径，主表中文为本次整理。',qv4.name,'建议数据来源和调整优先级为工程判断。未修改原件或在线表格。')
 add('范围','顶层计数','按 3 个子组、4 个视图联合读取 properties，含继承，各版同名去重。contentSpecificationIds 只计 1 项。','1.0.0 与 2.0.0 各 68 个键，同名 64 个，各 4 个仅见于单版。','排除 JSON-LD 的 @context、@type、未声明扩展键和独立技术元数据。')
 add('范围','同名变化','跟随 $ref 和 allOf 拆解子项，合并直接和继承 required。比较类型、格式、枚举、数量、模式、依赖、条件及子结构。','同名 64 个中 51 个 JSON 有变，13 个一致。13 个中另有 1 个 SHACL 放宽。','51 + 1 + 4 = 56。四项为 lastUpdated、合并循环、自放电率重组、voluntaryData。')
 add('范围','规则未变的边界','未把 URI 命名空间、错误文字和示例值变化本身算作字段输入变化。未变化 12 项仍可能受全局转换影响。','registrantIdentity 为示例变化，negativeEvents 为条件说明变化。','新版有 10 项归类为规则未变，另 2 项建议做业务复核。')
 add('范围','子路径计数','每个具体字段路径计一次。中间对象计入，[] 表示数组元素，不另把数组元素、语言键模板或自愿对象的自定义键作为标准字段。','1.0.0 为 68 + 143 = 211。2.0.0 为 68 + 153 = 221。','164 行含旧 143 条子路径与新增 21 条。旧 10 个废电池子项和旧自放电率子容器并到新版顶层。')
 add('校验口径','必填、选填与禁填','JSON 按所在视图的根 required、not:{} 和属性声明判断。SHACL 读取 minCount、maxCount、限定计数与固定值。','任一层明确禁止按禁填，任一层明确要求按必填。未声明不自动算作禁止。','未出现在某个视图不代表业务可对该视图自由披露。条件性业务要求另见「业务适用」。')
 add('校验口径','官方样例与变体','两版各 12 个子组分视图样例，先验证基线，再按「校验实测」修改输入。每个版本输入独立执行两种校验。','24 份分视图样例两层都通过。96 个场景共 150 组版本输入。','另将两版 6 份完整样例分别对对应的 4 个视图执行 JSON 校验，24 次均通过。')
 add('校验口径','JSON Schema','Ajv 8.20.0 与 ajv-formats 3.0.1，Draft 2020-12，full 模式，按包内 $id 注册依赖。','开启 URI、email、date-time 格式检查。结果使用 Ajv。','其他校验器未开启格式断言或对 email 宽松时，单层结果可能不同。')
 add('校验口径','JSON-LD 与 SHACL','使用 PyLD、本地 context 和 pySHACL。为样例显式设置 DigitalProductPassport 类型，加载公共形状、相应视图层与词表。','1.0 相对引用按 Core、电池、子组顺序在本地合并。2.0 绝对地址解析到包内文件。','PUB 加载 Core 根约束。受限视图独立执行分组和电池层，未额外叠加 Core 根必填。')
 add('校验口径','复核方式','「分类校验」给出原始文件与起始行号。「子字段对照」给出 JSON 指针，公共 $defs 与父字段附加条件一起看。','「词义与映射」保留 IRI，「词表与单位」给出真正提交的代码。','文件列的 L 表示从 1 开始的行号。IND 不存在独立的储能子组 Schema。')
 add('归属','资料与加工说明','原始模型、指南和合规样例来源为欧委会公开 DPP 资料。此表对原件进行了中文归纳、路径展开、比较与本地试验。','European Commission / European Union，2026','按原件 LICENSE、NOTICE 和指南署名条件使用。本清单为工程分析。')
 return r
reg('来源与口径','原始文件与统计方法','核查日期 2026-12-20。蓝绿色网址可点击。原始 ZIP 的校验值用于确认归档版本。官方发布说明、技术规则、指南条件与工程建议分别列示。','类别|资料或口径|核对内容|链接或说明|补充信息',[16,25,51,55,48],sourceRows(),2,(1,),(0,),(),(0,),'gold')
assert len(WT['字段差异']['data'])==56 and len(WT['全量及必填']['data'])==68
assert all(len([t for t in WT['分类校验']['data'] if t[0]==y])==(12 if y==SPEC else 3) for y in fieldseq)
def add_mandatory_tests():
 rows=json.load(open('omissions.json'))
 assert len(rows)==426 and all(t[-1] for t in rows)
 results={(i,a,b,f):(kind,j,s) for i,a,b,f,_,_,kind,j,s,_ in rows}
 seen=set()
 def value(i,a,b,f):
  if not f:return '—'
  key=(i,a,b,f);kind,j,s=results[key];seen.add(key)
  flag=lambda t: '通过' if t else '拒绝'
  return {'加入禁填样例':'加入禁填项','省略已有字段':'移除该项','样例原已缺省':'原样例缺省'}[kind]+' · JSON '+flag(j)+' / SHACL '+flag(s)
 t=WT['分类校验'];t['cols']+=['1.0.0 本地实测','2.0.0 本地实测'];t['widths']+=[28,28]
 for r in t['data']:
  f,a,b=r[0],r[1].lower(),r[2].lower()
  r.extend([joins(value(1,a,b,ff) for ff in oldnames(f)),value(2,a,b,f)])
 assert len(seen)==len(results)
 t['desc']='每版按 3 类和 4 视图核对。两版共 426 组缺省或禁填试验，结果见末两列。旧充电、放电各测一遍。未声明指本层没有该项显式约束。'
 WT['来源与口径']['data'].insert(-1,['校验口径','逐项必填复核','以三类电池四个分视图样例为底稿，两版分别验证 213 个键与视图组合。','399 次移除已有键，9 次样例原已省略，18 次加入禁填项。','426 组输入逐层执行 JSON Schema 与 SHACL，均与表中对应规则相符。此轮 JSON 使用 Python jsonschema 4.26 与格式断言。'])
add_mandatory_tests()
