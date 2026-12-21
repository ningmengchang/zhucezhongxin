from fields import *
def lined(s):return s.strip().split()
seq=lined('''uniqueProductIdentifier registrantIdentity manufacturerIdentification manufacturerPostalAddress manufacturerContactDetails batteryCategory batteryIdentification manufacturingPlace manufacturingDate batteryWeight batteryCapacity batteryChemistry hazardousSubstances extinguishingAgent criticalRawMaterials
renewableContentShare minimalVoltage nominalVoltage maximumVoltage originalPowerCapability powerLimit expectedLifetimeCycles cycleLifeReferenceTest capacityExhaustionThreshold notInUseTemperatureRange commercialWarrantyPeriod initialRoundTripEnergyEfficiency roundTripEfficiencyAtHalfCycleLife internalCellResistance internalPackResistance cycleLifeChargeCRate cycleLifeDischargeCRate separateCollectionSymbol chemicalSymbol euDeclarationOfConformity wasteBatteryPreventionManagementInfo detailedComposition sparePartReplacementDetails dismantlingInformation safetyMeasures complianceTestReportResults ratedCapacity capacityFade powerCapability powerFade internalResistance internalResistanceIncrease roundTripEnergyEfficiency roundTripEnergyEfficiencyFade expectedLifetimeCyclesRest expectedLifetimeYears stateOfCertifiedEnergy remainingCapacity remainingPowerCapability remainingRoundTripEfficiency selfDischargingRate ohmicResistance batteryStatus numberOfChargingAndDischargingCycles negativeEvents environmentalConditionHistogramSet stateOfChargeHistogram voluntaryData''')
nums=list(range(1,16))+[24]+list(range(26,39))+[38]+list(range(39,45))+list(range(46,73))
assert len(seq)==len(nums),(len(seq),len(nums))
num=dict(zip(seq,nums))
fieldseq=['digitalProductPassportId','granularity','dppStatus','lastUpdated',SPEC]+seq
assert set(fieldseq)==p2.keys
def point(f):
 if f not in num:return 'Core'
 i=num[f]
 pg=next(p for end,p in [(8,5),(15,6),(24,8),(31,9),(38,10),(45,11),(48,12),(54,13),(60,14),(65,15),(69,16),(72,17)] if i<=end)
 return f'#{i} · p.{pages.get(i,pg)}'
pages={8:'5–6',31:'9–10',38:'10–11',65:'15–16',69:'16–17'}
# 由旧→新建立直接对照。单独跟踪必填、子结构和 SHACL，不对同一个字段重复计数。
def ident(p,f):return {z:(n.dtype,n.status,dump(n.rule)) for z,n in exp(p,f).items()}
def jdiff(f):
 if f=='voluntaryData':return '新增'
 if f==CYC:return '两项合并'
 if f=='lastUpdated':return '改名'
 if f==SELF:return '层级重组'
 if ident(p1,f)!=ident(p2,f) or any(len(set(change(a,f)))>1 for a in G):return '同名有变'
 return '同名一致'
def diff(f):return jdiff(f)!='同名一致' or f=='detailedComposition'
D={}
def add(f,kind,before,after,action,extra=''):
 D[f]=(kind,before,after,action,extra)
add('digitalProductPassportId','规则未变','字符串，必填。','仍为字符串，必填。','保留护照标识，和产品 UPI 分字段维护。')
add('uniqueProductIdentifier','格式收紧','仅限制为字符串。','URI，长度至少 8 个字符，不含空白。SHACL 同时检查方案前缀。','校验实际 UPI。语义层允许的 URI 范围不能直接当成注册接口的准入条件。')
add('granularity','词表编码','电池填完整的 granularity-level#item URI。','电池填 item。通用表还有 model 和 batch，但电池 PUB 限定为 item。','统一用词表小写 item。EVB 完整样例写 Item，公开样例写 item，SHACL 匹配忽略大小写。')
add('dppStatus','词表编码','instance-status 词表完整 URI。','填 validStatus 或 invalidStatus。','按护照有效性选代码，与电池生命周期状态 batteryStatus 分开。')
add('lastUpdated','改名与时间','lastUpdate，日期时间字符串。','lastUpdated，日期时间字符串。SHACL 明确要求 Z 或 ±HH:MM。','同步改请求、响应和字段映射。保留原时区，转换为 UTC 后才可加 Z。')
add(SPEC,'模型标识','旧路径含 core、product/batteries、subgroup。旧 SHACL 已要求匹配各层标识。','使用 /semantics/ 下的 core、products/batteries、subgroups/{类别} 三层标识。数组去重。','三层均锁定 2.0.0，类别与子组做交叉校验。完整 URI 见「版本与规则」。','受限视图的 JSON 允许省略该键，独立 SHACL 要求电池和子组标识。官方四视图样例都给三条。')
add('registrantIdentity','仅样例变化','非空字符串。EVB 样例给 urn:uuid:…。','仍为非空字符串。新版 EVB 样例给企业名称，词表定义按注册人或责任方名称。','核对责任主体的名称。未发现强制 UUID 或指定 URN 前缀的机器规则。')
add('manufacturerIdentification','规则未变','名称、商号、商标至少一项。','仍为对象，三项至少一项，可并存。','维持组合校验，单个子项不单独强制。')
add('manufacturerPostalAddress','规则未变','非空字符串。','非空字符串，未改为多语言对象。','保留实际邮政地址。格式合规不代表地址内容完整。')
add('manufacturerContactDetails','子项格式','对象选填。若提供，网址或邮箱至少一项。邮箱按 URI。','manufacturerEmail 改为 email。网址仍为 URI，父对象规则未变。','邮箱从 mailto:info@example.com 改为 info@example.com。保留网址。')
add(CAT,'类别约束','电池通用层要求类别 URI，按电池类别词表校验。','由各子组指定代码。EVB、LMT、IND 分别有固定值，三类仍必填。','按子组输出精确代码并核对 contentSpecificationIds，详见「词表与单位」。','子组 Schema 的 pattern 未加首尾锚点，SHACL 用 hasValue 限定精确代码。')
add('batteryIdentification','规则未变','型号与批次成对，或给序列号、产品号、其他标识之一。','组合规则不变。型号和批次只要出现一个，另一个也必须提供。','可单给序列号。不要把五个子项都设为必填。')
add('manufacturingPlace','子项改名与格式','manufacturingCity、manufacturingRegion 至少一项。国家必填，三位大写字母。','manufacturingCity 改 manufacturingLocality，与 manufacturingRegion 至少一项。国家改两位大写字母。','按 ISO 3166-1 从 alpha-3 映射到 alpha-2，如 ESP → ES、CHN → CN。不得直接截取。')
add('manufacturingDate','规则未变','YYYY-MM 字符串。','仍为四位年、短横线、两位月。','应用层校验实际月份。')
add(CHEM,'数组元素重构','化学体系为去重字符串数组，值为词表 URI。JSON 未限最少项数，SHACL 至少一项。','去重对象数组，至少一项。每项给 value。仅当值为 otherChemistry 时必须同时给非空 otherValue。','已列明的化学体系直接填代码，如 lithiumIonLFP，不传 otherValue。','JSON 检查 otherValue 的条件，词表成员还要走 SHACL。')
add('hazardousSubstances','必填放宽','三类均要求出现该数组。JSON 未限最少个数，SHACL 要求至少一项。','三类均改选填。字符串数组去重，确无有害物质时可省略。','有实际物质时仍须据实披露。不要用关键原材料的 none 代填。')
add('extinguishingAgent','规则未变','多语言文本对象，至少一个语言键。','两版 JSON 均允许多个语言键，两版 SHACL 均未设单值上限。','沿用实际适用灭火剂说明和语言键。双语回归两版均通过。')
add('criticalRawMaterials','枚举与数量','必填且去重，34 个材料 URI。JSON 可接收空数组，SHACL 要求至少一项。','必填且去重，JSON 增加 minItems=1。34 种材料代码外新增 none，合计 35 个代码。','确认无清单内材料时填 ["none"]。对 none 与材料并列做互斥拦截。','lead 不是该词表项，须检查整块电池的组成，不能仅凭铅酸体系判断无关键原材料。')
for f in VOLT:
 add(f,'范围改选填','value、unit 和 valueRange 均必填，单位与观测特性用完整 URI。','value、unit 仍必填。valueRange 改选填。主单位 volt，区间单位 degreeCelsius。','无适用温度时省略整个 valueRange。提供时仍给 temperature、上下界和区间单位。')
add(POWER,'数量与单位','功率测量数组。JSON 未设最少项数，SHACL 至少一项。范围可省略。','JSON 新增 minItems=1，仍为去重数组。主单位 watt，适用温度范围仍选填。','至少一组功率。不要把 valueRange 计作本次从必填改选填。','区间如存在，给 temperature、上下界和 degreeCelsius。')
add(TEMP,'区间与多语言','JSON 要求 valueRange 和参考测试。SHACL 对测试文本有单值上限。','两项仍必填。SHACL 强制区间出现，温度代码 temperature，单位 degreeCelsius，测试文本可多语。','保留上下界、特性、单位和参考测试。不要沿用三项电压的范围放宽逻辑。')
for f,oldr,u,cnunit in [('commercialWarrantyPeriod','非负整数，允许 0','month','月'),('expectedLifetimeYears','正整数，至少 1','year','年')]:
 add(f,'数值改对象',oldr+'。','对象含 value 和 unit。单位固定 '+u+'。数值可带小数，SHACL 要求大于 0。','核对原值量纲后封装为'+cnunit+'数。'+('没有质保时按适用性省略，旧值 0 需复核。' if f==LIFE[0] else '不能把剩余循环次数当成年数。'),'JSON 通用量值仅验 number 和非空单位，正值与定单位由 SHACL 补充。')
add('expectedLifetimeCycles','规则未变','正整数，至少 1。','仍为正整数。EVB、LMT 必填，IND 选填。','区别于使用以来的充放电循环次数。')
add('cycleLifeReferenceTest','规则未变','多语言对象。','两版均支持多个语言键，标签格式不变。','保留循环寿命的测试方法及测试条件。')
add('separateCollectionSymbol','规则未变','布尔值，必须为 true。','仍只接受 true。','传布尔值，不能用字符串、图片或 false 替代。')
add('chemicalSymbol','词表编码','选填，去重的化学符号 URI 数组。','仍选填，改为 cadmiumSymbol、leadSymbol、noneSymbol 等代码。','按化学符号适用性填写。noneSymbol 和关键原料 none 含义不同。')
for f in DOCS:
 add(f,'文档改数组','单文档对象。contentType 和 url 必填，resourceTitle 和 language 选填。','去重的文档对象数组，至少一项。每份新增必填 checksum，其下 algorithm 与 checksumValue 均必填。','一份也要包数组。按文件实际字节计算校验值，算法填写完整 SPDX 枚举。','未发现 contentType 固定枚举。文件格式、可访问性与摘要真实性需另外校验。')
add(WASTE,'十项合并','对象含 10 个固定必填的多语言子字段，包括收集点、标识含义和物质影响等。','父字段名及必填不变，内容直接按语言键组织。10 个旧子字段不再作为独立键。','保留内部明细，按语言归并内容，逐项检查覆盖范围。输出为语言对象。','指南写多段文本，实际 JSON Schema 引用 multiLanguage，不能直接改成字符串数组。')
add('detailedComposition','仅 SHACL 放宽','JSON 支持多语言对象，SHACL 对该属性设置 maxCount=1。','移除 SHACL 单值上限，支持同时提供多个语言版本。JSON 结构不变。','保留语言键与文本一一对应，双语样例在旧 SHACL 失败，新版通过。')
add('expectedLifetimeCyclesRest','规则未变','整数，至少 1。','仍为正整数，类别要求未变。','按参考条件下的设计寿命填报，不能仅按字段名 Rest 理解成剩余次数。')
add('batteryStatus','词表编码','电池生命周期状态的完整 URI。','改传 original、reused、repurposed、remanufactured 或 waste。','根据实际生命周期状态映射。此项位于 RES3，与 PUB 护照状态分开。')
add(CYC,'两项合并','充电次数和放电次数分别是选填的非负整数数组。','合为单个非负整数，表示当前充放电循环次数。机器校验选填。','按统一循环口径取当前累计值。旧数组应存档核对，禁止直接相加或按示例推算公式。','官方示例为 [42]、[41] → 42，未据此定义加总、取最大或取末项算法。')
add('negativeEvents','业务条件','可省略的多语言文本，JSON 已允许多个语言键。','机器规则未变。V5 第 69 项明确使用后需填，新电池可暂缺。','建立事件更新流程，核对运行、事故和售后记录。不要为通过校验编造事故。')
add(ENV,'直方图校验','对象内含直方图数组。观测特性和单位填 URI。binValue 在 JSON 中已要求非负。','外层仍是对象，内部仍是数组。特性与单位改代码，SHACL 补非负检查。移除项级 unevaluatedProperties 限制。','保留每个环境特性的统计分箱。温度示例为 temperature、degreeCelsius、hour。','移除额外键限制不等于新增任意可用字段，未映射键仍可能触发 SHACL。')
add(SOC,'数组改单对象','若提供，为至少一个直方图的数组。每张图内有 bin 数组。','外层只给一个直方图对象，内层分箱 bin 仍是非空数组。单位改代码，SHACL 补非负检查。','单图去掉外层 []。多图先核对统计周期和区间，不能直接丢弃或叠加多张图。','官方样例的区间单位为 percent，统计单位为 hour。两版 JSON 都已限定 binValue ≥ 0。')
add(SELF,'层级与单位','selfDischargingRateSet 下有一个 recordedTime 和一组自放电率，单位为 percent 的 URI。','顶层 selfDischargingRate 为非空数组。每项都有 value、unit、recordedTime，单位改为 percentPerYear。','先确认旧数值是否已经年化，再把对应时间放进各记录并保留时区。不要只替换单位。','EVB 禁填。LMT 必填改选填，IND 仍选填。')
add('voluntaryData','新增字段','没有该标准字段。','新增 PUB 选填项。指南按对象描述，JSON 定义为空模式 {}，未限定具体属性。','仅放可公开的自愿补充资料。约定内部结构和命名，不覆盖标准字段。','SHACL 无该属性单独的计数约束，JSON-LD 映射到独立自愿数据词表。')
action_nm={
'batteryWeight':'保持数值与单位一致。把千克转换为克时数值也必须同步换算。',
'batteryCapacity':'保留 PUB 的电池容量，不与 RES3 下的 ratedCapacity 合并。',
'capacityExhaustionThreshold':'只向 EVB 输出。LMT、IND 旧 SHACL 已禁填，新 JSON 明确拦截。',
'renewableContentShare':'统一百分数口径。确保上游与导入模板约定同一种百分数表达。',
'originalPowerCapability':'保持一个功率量值。模型未增加 SOC 20% 或 80% 两个子字段。',
'initialRoundTripEnergyEfficiency':'与使用过程中的往返能效、剩余往返能效分别保存。',
'roundTripEfficiencyAtHalfCycleLife':'保持循环寿命 50% 处的测试值，IND 需判断适用性。',
'internalCellResistance':'电芯层面的内阻，仍与电池包内阻分别必填。',
'internalPackResistance':'电池包层面的内阻，两版三类均必填，不能用单个电芯值代替。',
'cycleLifeChargeCRate':'倍率值用 reciprocalHour，和电流值分开。',
'cycleLifeDischargeCRate':'选填，填报时仍需给单位与数值。完整样例遗漏不代表字段删除。',
'ratedCapacity':'保留 RES3 额定容量。容量衰减率对应 capacityFade。',
'capacityFade':'使用百分数，不能填衰减后的安时数。',
'powerCapability':'与公开的 originalPowerCapability 分开，保留相同的功率量纲。',
'powerFade':'与功率值分开，保持衰减百分数。',
'internalResistance':'与 PUB 下的电芯和电池包内阻、RES3 的 ohmicResistance 分开。',
'internalResistanceIncrease':'用增幅百分数，不要把欧姆差值直接填入。',
'roundTripEnergyEfficiency':'不适用时可省略，记录适用性依据。两版机器校验均为选填。',
'roundTripEnergyEfficiencyFade':'不要与往返能效值混用。不适用时可省略，两版机器校验均为选填。',
SOCE:'EVB 新电池没有实测值时可省略。不要默认填 100 或 null。',
'remainingCapacity':'LMT 和 IND 按适用条件提供，新电池可暂缺。EVB 禁填。',
'remainingPowerCapability':'有值时填实际剩余功率。新电池或无法提供时可暂缺。EVB 禁填。',
'remainingRoundTripEfficiency':'区分剩余值与衰减率。新电池或无法提供时可暂缺。EVB 禁填。',
'ohmicResistance':'按适用条件采集欧姆电阻，与 internalResistance 分开。EVB 禁填。'}
assert set(action_nm)==set(fieldseq)-set(D)
for f,do in action_nm.items():
 rule1='量值对象，unit 使用完整 URI。'
 rule2='仍为 value 和 unit 对象。单位代码为 '+T[f]+'。'
 kind='单位编码'
 extra='单位代码由 SHACL 校验，JSON 只检查非空字符串。'
 if f==SOCE:
  kind='必填与单位';rule1+='EVB 必填。';rule2+='EVB 改选填。';extra='LMT、IND 在旧 SHACL 已禁填，新 JSON 补上禁填。'
 elif f in LMT5:
  kind='必填与单位';rule1+='LMT 必填，IND 选填。';rule2+='LMT 改选填，IND 仍选填。';extra='EVB 在旧 SHACL 已禁填，新 JSON 补上禁填。'
 elif f=='capacityExhaustionThreshold':kind='单位与禁填'
 elif f in ['roundTripEnergyEfficiency','roundTripEnergyEfficiencyFade']:kind='单位与条件'
 add(f,kind,rule1,rule2,do,extra)
assert set(D)==p2.keys
def business(f):
 n=num.get(f)
 if n==2:return '按注册人或护照责任方名称核对。'
 if n==5:return '有资料时提供。若给联系方式对象，网址或电邮至少一项。'
 if n==13:return '不含该项所指的有害物质时可省略，范围见 V5 第 13 项。'
 if n==15:return 'V5 按超过电池质量 0.1% 的清单内材料说明。无应报材料时用 none。'
 if n in [31,32]:return 'IND 在能以循环数表述寿命时适用。'
 if n in [36,37,39]:return '仅部分 IND 适用。指南未把适用性直接等同于储能类别。'
 if n==33:return '仅 EVB。'
 if n==35:return '提供商业质保时填写。'
 if n==40:return '三类均为选填。'
 if n==42:return '镉或铅的化学符号按实际适用性提供。'
 if n in [51,52,53,54,55,56,60]:return 'EVB、LMT 必填。IND 仅可充电电池适用。'
 if n in [57,58]:return '适用时填写。IND 还需属于可充电电池。'
 if n==59:return 'IND 仅适用于可充电且属于循环应用的电池。'
 if n==61:return 'EVB 应提供。新电池可暂缺，LMT、IND 禁填。'
 if n and 62<=n<=66:return 'LMT 配有 BMS、IND 为配有 BMS 的固定式储能时适用。'+('新电池可暂缺。' if n==62 else '新电池或无法提供时可暂缺。')
 if n==67:return '按实际电池生命周期状态填写。'
 if n and 68<=n<=71:return '三类从电池开始使用后应填。新电池可暂缺。'
 if n==72:return '公开选填。自愿补充数据不能改变标准字段含义。'
 if n==34:return '范围和参考测试均保留。'
 if n==38:return '同一指南数据点在语义模型中对应两个独立字段。'
 if n==1:return '区分语义 URI 校验与注册 API 的可解析性检查。'
 return '遵循所属视图的字段规则。' if not n else '三类均适用。'
def tip(f):
 if f==SPEC:return 'Core 与电池、子组三层标识一起更新，四视图样例均包含三条。'
 if f==CYC:return '旧两项均为选填数组。新版按一个非负整数输出，启用后应补齐。'
 if f=='voluntaryData':return 'JSON 新增选填键，未发现对应的独立 SHACL 计数。'
 if f in LMT5:return 'EVB 仍禁填。LMT 必填转选填，IND 不变。'+business(f)
 if f=='hazardousSubstances':return '三类必填转选填。'+business(f)
 if f==SOCE:return 'EVB 必填转选填。'+business(f)
 if f=='capacityExhaustionThreshold':return 'LMT、IND 原有 SHACL 禁令补入 JSON。'
 if f in VOLT:return '父项仍必填。适用范围 valueRange 从必填改为选填。'
 return business(f)
def machine_state(f):
 if f=='voluntaryData':return '新增'
 if f==CYC:return '两项合并'
 if f==SELF:return '层级调整'
 if f=='lastUpdated':return '改名'
 if jdiff(f)=='同名有变':return '同名有变'
 if f=='detailedComposition':return '仅 SHACL'
 if f=='negativeEvents':return '仅业务条件'
 if f=='registrantIdentity':return '仅示例'
 return '规则未变'
def cond_str(f,a):
 j,k=change(a,f)
 return j if j==k else ('新增选填' if j=='无此字段' else j+' → '+k)
def bms(f):
 n=num.get(f,0)
 if 61<=n<=66 or n in [68,70,71]:return 'BMS 或测量系统'
 if n==69:return 'BMS＋售后记录'
 if n in (52,53,54,55,56,57,58):return 'BMS 或试验计算'
 if n==67:return '业务状态管理'
 if n in [51,59,60]:return '规格或试验资料'
 if n in [38,39,40,30,29,26,27,28,31,32,33,34,36,37]:return '规格或试验资料'
 return '业务或主数据'
def important(f):return f in ['uniqueProductIdentifier','lastUpdated',SPEC,'manufacturerContactDetails',CAT,'manufacturingPlace',CHEM,'criticalRawMaterials',WASTE,ENV,SELF,SOC,CYC,POWER,*LIFE,*DOCS]
def priority(f):
 if f=='voluntaryData':return '按需新增'
 if important(f):return '优先改造'
 if diff(f):
  if f in (*VOLT,SOCE,*LMT5,'hazardousSubstances','detailedComposition',TEMP):return '调整规则'
  return '更新编码'
 if f in ('negativeEvents','registrantIdentity'):return '业务复核'
 return '保留'
def sortkey(f):return (['优先改造','调整规则','更新编码','按需新增','业务复核','保留'].index(priority(f)),fieldseq.index(f))
def formal(f):return '全局' if f==SPEC else vs(f)
def af(f):return '、'.join(a.upper() for a in G if change(a,f)[1]!='禁填')
def cview(f):return {'PUB':'公开','RES1':'受限一','RES2':'受限二','RES3':'受限三','全部':'四视图'}[vs(f)]
def cls2(f):return ' | '.join(a.upper()+' '+change(a,f)[1] for a in G)
if __name__=='__main__':
 print(Counter(machine_state(f) for f in fieldseq),Counter(priority(f) for f in fieldseq))
 print(sorted((k,num[k],point(k)) for k in [WASTE,'powerCapability','expectedLifetimeYears','chemicalSymbol',CHEM,'criticalRawMaterials','internalCellResistance','complianceTestReportResults']))
