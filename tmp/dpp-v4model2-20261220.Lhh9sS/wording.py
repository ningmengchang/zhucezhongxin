from vocab import *
from read_sheets import wb, col
import unicodedata
from collections import OrderedDict, defaultdict, Counter
work=Path(os.environ['W'])
targetname='电池护照_工程化字段表_v4.0_公共字段合并版_语义模型2.0.0.xlsx'
srcsheets=[json.loads((work/f'sheet{i}.json').read_text()) for i in range(1,6)]
hist={r[0]:r for r in srcsheets[3][1:] if type(r[0])==int}
prev5={r[0]:r for r in srcsheets[4][1:]}
gr={'evb':'EV','lmt':'LMT','ind':'IND'}
catcode={a:p2.j['pub-'+a]['properties'][CAT]['pattern']for a in G}
permissions={'pub':'PUB（公开）','res1':'RES1（合法权益人／公告机构／主管机关／欧委会）','res2':'RES2（公告机构／主管机关／欧委会）','res3':'RES3（合法权益人·单个电池）'}
MV='voluntaryData'
ID='batteryIdentification'
MI='manufacturerIdentification'
MC='manufacturerContactDetails'
MP='manufacturingPlace'
HAZ='hazardousSubstances'
SYM='chemicalSymbol'
CRM='criticalRawMaterials'
COLL='separateCollectionSymbol'
TIME='lastUpdated'
ALG=NEW[DOCS[0]+'[].checksum.algorithm'].rule['enum']
language=[x for x,r in NEW.items() if r.dtype=='object〈多语言〉']
unitlist={k:list(conceptset(p2,k)) for k in VOC}
urg={CAT:'battery-category','granularity':'granularity-level','dppStatus':'instance-status','batteryStatus':'battery-status',SYM:'battery-chemical-symbol',CHEM:'battery-chemistry',CRM:'critical-raw-material'}
unit_s={'gram':'g','kilogram':'kg','ampereHour':'Ah','milliampereHour':'mAh','watt':'W','volt':'V','percent':'%','ohm':'Ω','degreeCelsius':'℃','reciprocalHour':'1/h','month':'月','year':'年','hour':'h','percentPerYear':'%/年'}
cn.update({'granularity':'电池护照颗粒度','registrantIdentity':'注册人或护照责任方名称','manufacturingLocality':'生产地点（所在地）','manufacturingCountry':'生产地点（国家或地区）','manufacturingRegion':'生产地点（区域）','manufacturingDate':'生产日期（年月）','batteryWeight':'电池重量','batteryCategory':'电池分类','manufacturerPostalAddress':'制造商邮政地址','expectedLifetimeYears':'参考条件下预期寿命（年）','expectedLifetimeCycles':'预期使用寿命（循环数）','environmentalConditionHistogram':'运行环境条件直方图','internalCellResistance':'电芯内阻','internalPackResistance':'电池包内阻','notInUseTemperatureRange.valueRange':'非使用状态温度范围','chemicalSymbol':'镉和铅的化学符号','batteryStatus':'电池状态','recordedTime':'自放电率记录时间','capacityExhaustionThreshold':'容量耗尽阈值','powerLimit.valueRange':'功率限值适用温度范围','renewableContentShare':'可再生材料含量','detailedComposition':'详细材料组成','dismantlingInformation':'拆卸信息','sparePartReplacementDetails':'零部件编号及备件来源联系方式','separateCollectionSymbol':'分类收集标识确认'})
cn['notInUseTemperatureRangeTest']='非使用温度范围的参考测试'
cn['internalResistance']='内部电阻（单个电池）'
cn['stateOfChargeHistogram']='荷电状态直方图（SOC）'
cn['expectedLifetimeCyclesRest']='参考条件下预期寿命（循环数）'
# Short engineering explanations in both languages. Text is specific to the current field.
TEXT={}
def define(k,en,zh):TEXT[k]=(en,zh)
define('granularity','The level at which the identifier applies to the battery.','电池护照按单件标识。提交小写代码 item。')
define(TIME,'Date and time of the latest change to this passport.','护照最近一次更新的日期和时间，包含时区。按护照实际更新时间维护。')
define('digitalProductPassportId','Unique identifier of this digital passport instance.','标识这一本护照的实例，与电池唯一标识符 UPI 分开维护。')
define('uniqueProductIdentifier','URI identifying the individual battery.','标识单个电池的 URI。语义层要求 URI 且至少 8 个字符，注册环节还需单独核验可解析性。')
define(SPEC,'Versions of the core, battery and subgroup specifications used by this passport.','填写 Core、电池和相应子组的版本标识。本版三条标识均使用 2.0.0，具体地址见枚举字典。')
define('modelIdentifier','Identifier of the battery model.','电池型号标识。采用型号识别时同时提供同一电池的批次号。')
define('serialNumber','Serial number assigned to this battery.','填单个电池的序列号，可以独立满足电池识别条件。模型未规定固定码长。')
define('batchNumber','Production batch associated with the battery model.','生产批次号。填写批次号时同时提供型号，选择其他独立识别方式可以省略两者。')
define('otherIdentificationElement','Other information that identifies the battery.','填写能够识别该电池的其他标识，内容不能为空。')
define('productNumber','Product number identifying the battery.','填写能够识别该电池的产品编号，可单独用于电池识别。')
define('manufacturerName','Name of the battery manufacturer.','填写电池制造商名称。若采用该项满足制造商识别要求，内容不能为空。')
define('manufacturerTradeName','Registered trade name of the manufacturer.','填写制造商登记的商号，保留登记用名。')
define('manufacturerTrademark','Registered trademark of the manufacturer.','以文字填写制造商已注册的商标。')
define('manufacturerPostalAddress','Single postal contact address of the manufacturer.','用一个非空字符串填写可邮寄的完整联系地址，建议包含街道、城市、邮编和国家。')
define('manufacturerWebsite','Contact website of the manufacturer.','填写可用于联系制造商的完整网址，包含 URI 协议。')
define('manufacturerEmail','Contact email address of the manufacturer.','填写邮箱地址，例如 info@example.com。省略 mailto: 前缀。')
define('manufacturingDate','Year and month in which the battery was manufactured.','按 YYYY-MM 填写生产年月，例如 2026-03。月份应在 01 至 12 之间。')
define('commercialWarrantyPeriod','Duration of the commercial warranty for calendar life, in months.','日历寿命的商业质保期。提交包含 value 和 unit 的对象，数值大于 0，单位 month。')
define(CAT,'Category corresponding to the selected battery subgroup.','使用与护照子组一致的类别代码。IND 指容量超过 2 kWh 的工业电池。')
define('batteryWeight','Mass of the battery expressed in kilograms or grams.','填写电池重量。在克与千克之间转换时，同步换算数值。')
define('batteryStatus','Current lifecycle status of the individual battery.','按电池当前生命周期阶段选择代码，与护照有效状态 dppStatus 分开维护。')
define(COLL,'Confirmation that the battery carries the separate collection marking.','确认电池具备分类收集标识。仅在实际满足标识要求后填布尔值 true。')
define('extinguishingAgent','Extinguishing agents suitable for the battery.','按语言说明适用的灭火剂，内容依据产品安全资料。每个语言标签对应一段文字。')
define(DOCS[0],'Documents containing the EU declaration of conformity for the battery.','提供电池欧盟符合性声明文件的链接、媒体类型和文件校验信息。')
define(CHEM,'Battery chemistry codes with details for any unlisted chemistry.','每项用 value 填写体系代码。仅当 value 为 otherChemistry 时，同时填写非空 otherValue。')
define(CRM,'Critical raw materials present above 0.1% by battery weight.','逐项填报质量占比超过 0.1% 的清单内材料。无应报材料时单独填 ["none"]。数组不能为空。')
define(HAZ,'Hazardous substances in the battery other than mercury, cadmium and lead.','用不重复的字符串逐项列出除汞、镉、铅以外的有害物质。不存在相应物质时可省略。')
define('dismantlingInformation','Documents describing battery dismantling and disassembly.','提供拆卸资料，包括部件位置、拆卸顺序、紧固件、工具和拆卸安全提示。')
define('safetyMeasures','Documents describing the relevant battery safety measures.','提供适用于该电池的安全措施文件及文件校验信息。')
define('renewableContentShare','Share of renewable content in the battery, expressed as a percentage.','填写电池中可再生材料的百分比，数值及单位分开提交。')
define('batteryCapacity','Battery capacity declared in the public view.','公开披露的电池容量。与单个电池受限视图下的 ratedCapacity 分列。')
define('remainingCapacity','Remaining battery capacity used to assess state of health.','填写评估时电池的剩余容量，按容量单位报告。')
define('capacityFade','Loss of battery capacity expressed as a percentage.','按确认的初始基准报告容量衰减百分比。剩余容量另填 remainingCapacity。')
define(SOCE,'State of certified energy used to describe the health of an EV battery.','填写电动汽车电池的认证能量状态百分比。尚无测量值的新电池可暂缺，不预设为 100%。')
define('remainingPowerCapability','Remaining power capability of the battery, in watts.','填写健康状态评估时测得或估算的剩余功率能力。')
define('powerFade','Reduction in power capability expressed as a percentage.','按约定的基准报告功率衰减百分比。')
define('initialRoundTripEnergyEfficiency','Round-trip energy efficiency at the beginning of battery life.','填电池寿命初期的往返能量效率。')
define('roundTripEfficiencyAtHalfCycleLife','Round-trip energy efficiency at half of the specified cycle life.','填写达到预期循环寿命 50% 时测得的往返能效。')
define('remainingRoundTripEfficiency','Remaining round-trip efficiency used to assess state of health.','填健康状态评估中可获得的剩余往返能效百分比。')
define('roundTripEnergyEfficiencyFade','Decline in round-trip energy efficiency expressed as a percentage.','填写相对基准的往返能量效率衰减百分比。')
define('expectedLifetimeYears','Expected lifetime in years under the design reference conditions.','按设计参考条件填写预期日历寿命。提交 value 和 unit，数值大于 0，单位 year。')
define('expectedLifetimeCycles','Expected battery lifetime expressed as a number of cycles.','填写以循环次数表示的预期使用寿命，使用大于等于 1 的整数。')
define('cycleLifeReferenceTest','Reference test used to determine the declared cycle life.','按语言说明用于确定预期循环寿命的参考试验或试验方法。')
define('cycleLifeChargeCRate','Charge C-rate used in the relevant cycle-life test.','填循环寿命试验的充电倍率，用每小时表示。电流值需按试验规定换算。')
define('cycleLifeDischargeCRate','Discharge C-rate used in the relevant cycle-life test.','填循环寿命试验的放电倍率，用每小时表示。')
define('capacityExhaustionThreshold','Capacity threshold used to determine battery exhaustion.','填写判定电池耗尽时采用的容量百分比阈值。')
define(SYM,'Applicable cadmium or lead marking codes.','按实际标识选择镉、铅对应的代码。无相应标识时可省略，明确表示无标识时使用 noneSymbol。')
define('complianceTestReportResults','Test report results demonstrating compliance with applicable requirements.','提供证明满足适用要求的测试报告结果文件。每份文件单独提供链接和校验信息。')
define('detailedComposition','Detailed materials used in the cathode, anode and electrolyte.','分语言说明正极、负极和电解液所用材料等详细组成。')
define('dppStatus','Validity status of this digital product passport.','标明本护照实例当前有效或无效，与电池生命周期状态分开维护。')
define('environmentalConditionHistogram','Distribution of recorded operating conditions, including temperature.','在环境条件组中按观测特性提交直方图数组。每张图列出区间单位、统计单位和各区间统计值。')
define('expectedLifetimeCyclesRest','Design lifetime in cycles under the specified reference conditions.','填写设计参考条件下的预期循环寿命，取正整数。此项不表示当前剩余循环次数。')
define('internalCellResistance','Internal resistance measured at battery cell level.','填写电芯层级的内阻，以欧姆表示。与电池包内阻分别提供。')
define('internalPackResistance','Internal resistance of the battery pack.','填写电池包层级的内阻，以欧姆表示。与电芯内阻分别提供。')
define('internalResistance','Internal resistance reported for the individual battery.','填单个电池的内阻值，保留对应的测量条件。与公开的电芯和电池包内阻分开。')
define('internalResistanceIncrease','Increase in internal resistance expressed as a percentage.','按基准内阻计算并报告内阻增长百分比，避免填入欧姆差值。')
define('manufacturingLocality','Locality of the battery manufacturing plant.','填生产工厂所在的城市、城镇或其他所在地名称。')
define('manufacturingCountry','Two-letter code of the country or jurisdiction of manufacture.','填写生产所在地的两位大写国家或地区代码，例如中国 CN、西班牙 ES。Schema 校验字符形态。')
define('manufacturingRegion','Region in which the battery plant is located.','填写生产工厂所在省、州或相应区域名称。')
for f,en,zh in zip(VOLT,['Minimum','Nominal','Maximum'],['最低','标称','最高']):
 define(f,en+' battery voltage, in volts.','填电池的'+zh+'电压值，单位 volt。适用的温度条件单独填入 valueRange。')
 define(f+'.valueRange','Temperature interval for the '+en.lower()+' voltage.','填写'+zh+'电压的适用温度区间。提供观测特性、下界、上界和摄氏度单位。')
define('negativeEvents','Information on adverse events, including accidents, during battery use.','按语言描述使用中发生的事故等负面事件。经核实没有记录时可说明无记录。')
define(TEMP+'.valueRange','Temperature limits that the battery can withstand while not in use.','填写电池非使用状态下可承受的最低和最高温度，并提供参考试验说明。')
define('notInUseTemperatureRangeTest','Reference test for the temperature range while the battery is not in use.','说明如何确定非使用状态下可承受的温度范围，按语言填写测试依据。')
define(CYC,'Number of charging and discharging cycles for this battery.','按统一口径提交该电池使用以来的充放电循环次数，取单个非负整数。原充电、放电计数不能直接相加。')
define('ohmicResistance','Ohmic resistance used for a battery health assessment.','按健康状态评估结果填写欧姆电阻，单位 ohm。与单个电池的内阻参数分别维护。')
define('originalPowerCapability','Original power capability of the battery, in watts.','填写初始功率能力。模型仅接收一个测量值，未指定 20% 或 80% SOC，取值应与试验依据一致。')
define('powerCapability','Power capability reported for the individual battery.','填写单个电池的功率能力，单位 watt。与初始功率能力和剩余功率能力分开。')
define(POWER,'Power limit for each applicable operating condition.','按工况逐项提交功率限值。powerLimit 为非空数组，每项包含数值和单位，按需给温度范围。')
define(POWER+'.valueRange','Temperature interval associated with an individual power limit.','在对应功率限值条目内填写适用温度区间，包含观测特性、上下界和单位。')
define('ratedCapacity','Rated capacity reported in the restricted individual battery view.','填写额定容量。容量衰减率使用 capacityFade。额定容量与公开的 batteryCapacity 需分别映射。')
define('registrantIdentity','Name of the registrant or party responsible for this battery passport.','填写注册人或电池护照责任方的名称，至少 1 个字符。模型未指定 UUID 格式。')
define('roundTripEnergyEfficiency','Energy returned after a charge and discharge cycle, expressed as efficiency.','填写适用条件下的往返能量效率百分比。与寿命初期、半寿命和衰减指标分别维护。')
define('recordedTime','Timestamp of the individual self-discharge measurement.','每一条自放电率记录都要给出采集时间，包含时区。')
define(SELF,'Time series of self-discharge rates expressed as a percentage per year.','提交非空记录数组。每条记录包含年化自放电率数值、单位 percentPerYear 和带时区的 recordedTime。')
define('sparePartReplacementDetails','Documents listing part numbers and contact details for replacement spares.','提供包含零部件编号及备件来源联系方式的文件，逐份给出链接和校验信息。')
define(SOC,'Distribution of recorded state of charge across intervals.','提交一个直方图对象。bin 数组逐项列出荷电状态区间下界、上界及非负统计值，单位按实际统计口径填写。')
define(WASTE,'Information on waste prevention, collection, safe handling and treatment.','按语言整合废电池预防、分类收集、回收设施、安全、物质影响及标识含义等信息。每种语言对应一段完整说明。')
define(MV,'Optional supplementary data published with the battery passport.','公开的自愿补充信息按对象组织。不得覆盖标准字段或改变其含义，避免放入受限资料。')
