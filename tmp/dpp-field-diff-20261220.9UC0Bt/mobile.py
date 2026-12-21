from make import *
from reportlab.pdfgen import canvas as cv
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics as pm
import fitz
pm.registerFont(TTFont('zh','/usr/share/fonts/truetype/wqy/wqy-microhei.ttc',subfontIndex=0))
pm.registerFont(TTFont('latin','/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'))
pm.registerFont(TTFont('lb','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'))
MOBILE='欧盟电池护照_语义模型2.0.0_56项字段变化速览_20261220.pdf'
pagespec=[
 ('标识与生产信息', ['lastUpdated','uniqueProductIdentifier',SPEC,'granularity','dppStatus','manufacturerContactDetails','manufacturingPlace',CAT]),
 ('材料、状态与自愿披露',[CHEM,'criticalRawMaterials','hazardousSubstances','chemicalSymbol','detailedComposition','batteryStatus','voluntaryData','renewableContentShare']),
 ('文档、废电池管理与期限',[*DOCS,WASTE,*LIFE]),
 ('电压、功率与内阻',[*VOLT,POWER,TEMP,'originalPowerCapability','internalCellResistance','internalPackResistance']),
 ('电池状态与运行数据',[SOCE,'remainingCapacity','remainingPowerCapability','remainingRoundTripEfficiency',SELF,'ohmicResistance',CYC,SOC]),
 ('环境、容量与循环测试',[ENV,'batteryWeight','batteryCapacity','capacityExhaustionThreshold','cycleLifeChargeCRate','cycleLifeDischargeCRate','initialRoundTripEnergyEfficiency','roundTripEfficiencyAtHalfCycleLife']),
 ('单块电池的性能与衰减',lined('ratedCapacity capacityFade powerCapability powerFade internalResistance internalResistanceIncrease roundTripEnergyEfficiency roundTripEnergyEfficiencyFade'))]
assert sorted(chain.from_iterable(y for x,y in pagespec))==sorted(f for f in fieldseq if diff(f))
txt={
'lastUpdated':'原 lastUpdate 改为 lastUpdated。日期时间须带时区，保留 Z 或 ±HH:MM。',
'uniqueProductIdentifier':'普通字符串改为至少 8 个字符且不含空白的 URI。注册 API 的地址要求另行核对。',
SPEC:'三层 URI 改用 /semantics/、products 和 subgroups。一起锁定 2.0.0，并核对类别和子组是否一致。',
'granularity':'原完整 URI 改为 item。电池的公开规则排除通用词表中的 model 和 batch。',
'dppStatus':'原完整 URI 改为 validStatus 或 invalidStatus。与电池生命周期状态分开。',
'manufacturerContactDetails':'manufacturerEmail 由 URI 改为邮箱地址，去掉 mailto:。若提交联系方式，网址和电子邮箱至少一项。',
'manufacturingPlace':'manufacturingCity 改为 manufacturingLocality。国家由三位改为两位，例如 ESP 改 ES。所在地、地区至少一项。',
CAT:'由完整 URI 改为类别代码。EVB、LMT、IND 依次为 electricVehicleBattery、lightMeansOfTransportBattery 和 industrialBattery。',
CHEM:'字符串数组改为非空对象数组。每项给 value，只有选 otherChemistry 时才必须给出非空 otherValue，其他情况下禁填。',
'criticalRawMaterials':'仍必填，数组至少一项。34 种原料改用代码，新增 none。确无应申报原料时填 ["none"]，不能填空数组。',
'hazardousSubstances':'三类从必填改为机器选填。不存在该项所指的有害物质时可省略。有实际内容时仍应据实提供。',
'chemicalSymbol':'完整 URI 改为代码数组。使用 cadmiumSymbol、leadSymbol 或 noneSymbol，区别于关键原料的 none。',
'detailedComposition':'JSON 语言对象结构不变。SHACL 取消单值上限，同一护照可同时给出多种语言的组成说明。',
'batteryStatus':'完整 URI 改为 original、reused、repurposed、remanufactured 或 waste 之一。',
'voluntaryData':'新增公开选填项。指南按对象说明，JSON 未限定内部结构。只放可公开的补充信息。',
'renewableContentShare':'仍给 value 和 unit。单位从完整 URI 改为 percent，核对百分数口径。',
WASTE:'原 10 个独立子键合并为按语种组织的文本。内部保留收集点、处理设施、物质影响等内容，再按语种汇总。',
LIFE[0]:'原非负整数改为 {value, unit}，单位 month。可用小数，数值必须大于 0。没有质保时按适用条件省略。',
LIFE[1]:'原正整数改为 {value, unit}，单位 year。可用小数，数值须大于 0。EVB、LMT 必填，IND 按条件提供。',
POWER:'功率数组至少一项。主单位改为 watt，区间单位改为 degreeCelsius。两版都可以省略 valueRange。',
TEMP:'区间仍必填，观测特性为 temperature，单位 degreeCelsius。参考测试字段放宽语言数量。',
'originalPowerCapability':'保留一个功率量值，单位从完整 URI 改为 watt。模型未拆分 20% 和 80% SOC 两个必填字段。',
'internalCellResistance':'单位从完整 URI 改为 ohm。三类仍必填，单独提供电芯内阻。',
'internalPackResistance':'单位从完整 URI 改为 ohm。三类仍必填，不能拿单个电芯的内阻值代替。',
SOCE:'EVB 从必填改为可省略，新电池可暂缺，单位改为 percent。LMT 和 IND 明确禁填。不要默认补 100 或 null。',
SELF:'移除 selfDischargingRateSet。顶层改非空数组，逐条给 recordedTime。单位改 percentPerYear。LMT 改选填，须核对是否年化。',
CYC:'原 numberOfChargingCycles 和 numberOfDischargingCycles 合为当前非负整数。不要直接相加，电池启用后应填。',
SOC:'外层数组改为单个直方图。bin 仍为非空数组，统计值非负。区间和时长单位示例为 percent、hour。',
ENV:'环境直方图仍是数组。观测特性和单位改代码，SHACL 补充分箱非负校验。启用后应提供。',
'batteryWeight':'单位由完整 URI 改用 kilogram 或 gram。改变单位时同步换算数值。',
'batteryCapacity':'公开电池容量的单位改用 ampereHour 或 milliampereHour。与 RES3 的 ratedCapacity 分别维护。',
'capacityExhaustionThreshold':'EVB 单位改为 percent。LMT、IND 在旧 SHACL 已禁填，2.0.0 的 JSON 也会拦截。',
'cycleLifeChargeCRate':'单位改为 reciprocalHour。EVB 和 LMT 必填，IND 仅部分适用。',
'cycleLifeDischargeCRate':'单位改为 reciprocalHour。三类选填。官方完整样例没有此项，模型仍保留。',
'initialRoundTripEnergyEfficiency':'单位改为 percent。EVB、LMT 必填，IND 仅部分适用。',
'roundTripEfficiencyAtHalfCycleLife':'单位改为 percent。保留半循环寿命时的测试值，IND 需判断适用性。'}
for f in VOLT:txt[f]='主单位改为 volt，valueRange 从必填改选填。如提供区间，仍需上下界、temperature 和 degreeCelsius。'
for f in DOCS:txt[f]='单个文档改为非空数组。每份均需 contentType、url 和 checksum，后者包含 algorithm 与 checksumValue。'
for f in [LMT5[0],LMT5[1],LMT5[2],LMT5[4]]:
 txt[f]='LMT 必填改选填，IND 仍选填，EVB 禁填。单位改为 '+T[f]+'。'+('新电池可以暂缺。' if f==LMT5[0] else '新电池或无法提供时可暂缺。')
for f in pagespec[-1][1]:
 txt[f]='单位从完整 URI 改为 '+T[f]+'。'+D[f][3]
PW,PH=472,766
def brief():
 c=cv.Canvas(MOBILE,pagesize=(PW,PH),pageCompression=1);c.setTitle('欧盟电池护照语义模型 2.0.0 · 56 项字段变化速览');c.setAuthor('DPP 字段对照')
 def rect(x,y,w,h,fg):
  c.setFillColor(HexColor(fg));c.rect(x,PH-y-h,w,h,fill=1,stroke=0)
 def w(t,fs,font='zh'):return pm.stringWidth(t,font,fs)
 def label(x,y,t,fs=12,fg=INK,font='zh',align='left',b=False):
  if align=='center':x-=w(t,fs,font)/2
  if align=='right':x-=w(t,fs,font)
  assert x>=0 and x+w(t,fs,font)<PW+1,(x,t)
  c.setFont(font,fs);c.setFillColor(HexColor(fg));c.drawString(x,PH-y,t)
  if b:c.drawString(x+.24,PH-y,t)
 def wrap(t,maxw,fs):
  L=[];s=''
  for chunk in re.findall(r'[A-Za-z0-9_/:.%+@#\-\[\]]+|.',t):
   if s and w(s+chunk,fs)>maxw and chunk not in '。！、，；）':
    L.append(s.strip());s=''
   s+=chunk
  return L+[s.strip()]
 def block(x,y,t,maxw,fs,gap,n=3,fg=INK):
  while fs>=9 and len(wrap(t,maxw,fs))>n:fs-=.25
  ls=wrap(t,maxw,fs);assert len(ls)<=n,(t,ls)
  for j,row in enumerate(ls):label(x,y+j*gap,row,fs,fg)
 def footer(z):
  rect(18,727,436,1,LINE)
  label(19,746,'欧委会语义资源包   /   1.0.0 → 2.0.0    ·    2026-12-20',9,SLATE)
  label(452,746,f'{z:02}   /   08',10,TEAL,'lb','right')
  c.linkURL(UWEB,(18,12,310,34),relative=0,thickness=0)
  if z>1:
   label(367,746,'返回目录',9,TEAL,align='right')
   c.linkAbsolute('返回目录','home',(310,12,373,36),thickness=0)
 c.bookmarkPage('home');c.addOutlineEntry('差异速览','home')
 rect(0,0,PW,105,NAVY);rect(0,0,5,105,'#42BDA6')
 label(21,27,'EU   /   BATTERY PASSPORT',11,'#98DAD1','lb');label(451,27,'1.0.0  →  2.0.0',11,'#98DAD1',align='right',b=True)
 label(20,63,'欧盟电池护照语义模型',24,WHITE,b=True)
 label(21,88,'56 项字段变化速览    /    EVB、LMT、IND',14,'#D1DFEA')
 label(20,136,'两版都是 68 个顶层字段，变在哪儿？',16,NAVY,b=True)
 block(20,159,'64 个同名字段中，51 个 JSON 约束有变，另有 1 个仅 SHACL 放宽。其余 4 项分别为改名、两项合并、自放电率调整层级、新增自愿数据。',430,12.1,18)
 rect(20,204,432,29,NAVYM)
 for x,s in zip([75,187,288,390],['类别','可用字段','其中有变化','必填数量']):label(x,223,s,11,WHITE,align='center')
 for i,(a,n,q,u) in enumerate([('EVB','63','51','52 → 50'),('LMT','66','54','55 → 49'),('IND','66','54','37 → 36')]):
  rect(20,233+i*30,432,30,PALE if i%2==0 else '#F9FBFC')
  for x,s in zip([75,187,288,390],[a,n,q,u]):label(x,253+i*30,s,12,TEAL if x==288 else INK,align='center',b=x in [75,288])
 block(20,347,'合计按字段去重。机器允许省略时，还要判断电池是否启用、是否配有 BMS 及实际用途。IND 储能与其他工业电池共用同一套机器规则。',430,11.4,16,3,SLATE)
 label(20,400,'按主题查看 56 项变化',15,NAVY,b=True)
 for i,(title,fs) in enumerate(pagespec):
  y=413+i*34
  rect(20,y,432,32,'#EAF4F2' if i%2==0 else '#F3F7FA')
  label(32,y+21,f'{i+2:02}',11,TEAL,'lb');label(71,y+21,title,12,INK,b=True);label(438,y+21,'8 项   ›',11,TEAL,align='right')
  c.linkAbsolute(title,'p'+str(i+2),(19,PH-y-33,452,PH-y),thickness=0)
 block(20,679,'本册按新版字段定位。必填范围、旧工程化表行号、例外条件和校验依据详见 Excel。指南 V5 仅辅助解释业务条件，封面日期为 2026-12-23。',430,10.3,15,3,SLATE)
 footer(1);c.showPage()
 for j,(title,fs) in enumerate(pagespec,2):
  c.bookmarkPage('p'+str(j));c.addOutlineEntry(title,'p'+str(j))
  rect(0,0,PW,74,NAVY);rect(0,0,5,74,'#42BDA6')
  label(20,23,f'EU   /   BATTERY PASSPORT      {j:02}    /    08',10,'#98DAD1','lb')
  label(20,54,title,20,WHITE,b=True);label(451,52,'1.0.0  →  2.0.0',10.6,'#CFDFEB',align='right')
  for idx,f in enumerate(fs):
   y=82+idx*80
   if idx%2==0:rect(14,y,444,79,'#F2F6F9')
   label(23,y+17,f'{(j-2)*8+idx+1:02}',10,TEAL,'lb');label(47,y+17,cn[f],12,INK,b=True)
   label(448,y+17,('四视图' if f==SPEC else vs(f))+'   /   '+applies(f),9.8,SLATE,align='right')
   label(47,y+35,f,12,BLUE,'lb')
   block(47,y+52,txt[f],399,11,15,2,INK)
  footer(j);c.showPage()
 c.save()
 doc=fitz.open(MOBILE)
 assert len(doc)==8
 raw=''.join(q.get_text() for q in doc)
 assert all(f in raw for f in txt) and not any(x in raw for x in ("�","□"))
 print('PDF',len(txt),len(doc),len(raw),'chars',len(doc[0].get_links()),Path(MOBILE).stat().st_size)
 for k in range(8):
  doc[k].get_pixmap(matrix=fitz.Matrix(1.2,1.2)).save('render/mob'+str(k)+'.png')
if __name__=='__main__':brief()
