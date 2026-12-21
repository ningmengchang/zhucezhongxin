from coretable import *
from readonline import orows,inherited,oheads,online,online_title,tabtitle,first
import hashlib
targetname='电池护照_工程化字段表_v4.0_公共字段合并版_语义模型2.0.0.xlsx'
live=online+'?iframeQuery=sheetId%3Ds2'
def getheading(z):return first(z[3]or z[2])
def original_clips(i):
 raw=orows[i][4]
 if not raw:return []
 if i in range(40,45) or i in range(57,63):raw=first(raw)
 return [x.strip().removeprefix('$.')for x in re.split(r'[，\n]',raw)if x.strip()]
mapped=defaultdict(list);origins=defaultdict(list);oldpath={}
for n in orows:
 tokens=original_clips(n)
 for x in tokens:
  path=dest(x)
  assert path in NEW,(n,x,path)
  if path==root(path):
   hits=byf[path]
   if path==SELF:hits=sorted(hits,key=lambda z:z['x']!=SELF)
  else:hits=[byp[path]]
  for z in hits:
   if n not in origins[z['k']]:
    origins[z['k']].append(n);mapped[n].append(z);oldpath[n,z['k']]=x
for n,x in orows.items():
 assert bool(mapped[n])==bool(x[4])
assert len(orows)==132
empty=[i for i,zs in mapped.items()if not zs]
brandnew=[z for z in mains if not origins[z['k']]]
assert {z['k'] for z in brandnew}=={'batchNumber','productNumber','otherIdentificationElement',MV}
assert len(empty)==42
catall='EV / LMT / IND-other / IND-BESS'
def newcat(f):return 'LMT / IND-BESS' if f in LMT5 else 'EV' if f in [SOCE,'capacityExhaustionThreshold']else catall
def newlevel(z):
 if z['f']in LMT5:return 'LMT/IND-BESS：C\nEV/IND-other：N/A'
 return group(z['f'],z['x'])
rights={'Public':'pub','PLI':'res3','PLI/NB/市场监管机构/委员会':'res1','NB/市场监管机构/委员会':'res2'}
def permchange(n,z):return z['f']!=SPEC and rights[orows[n][8]]!=view(z['f'])
permdiffs=sorted(set(n for n,zs in mapped.items()if any(permchange(n,z)for z in zs)))
assert permdiffs==[88,99,104],permdiffs
newid={z['k']:134+i for i,z in enumerate(brandnew)}
def emissing(n):
 if n in (7,8,12,13,15,16,17,18,19):return '主体资料保留在业务系统。2.0.0 未为这一项设置独立属性，不将编号或其他主体信息填成注册人名称。'
 if n==30:return '无对应的独立投入使用日期字段。可在系统内用于判定是否已启用。'
 if n in (36,45,46,47,48,49,50,51,52,53,54,75,76,77,78):return '保留在线 4.0 的前瞻业务项。本版没有同义的独立标准字段，不推断未来版本的生效要求。'
 if n in range(64,68):return '无独立属性，可作有害物质说明的整理依据。禁止给 hazardousSubstances 数组元素增加未定义的子对象。'
 if n in (70,71,72):return '无独立属性。适用的联系方式可写入备件来源文件，再通过 sparePartReplacementDetails 引用文件。'
 if n in (92,93):return '可作为能量状态计算的源数据。模型未将该原始电量设为独立属性。'
 if n in (122,123):return '模型无独立吞吐量字段。保留原始统计，不能直接代替充放电循环次数。'
 if n in range(127,131):return '可保留在 BMS。时长与温度分箱含义需另行核对，不能直接替代完整的环境条件直方图。'
 if n in (131,132):return '可作负面事件梳理依据。事件计数与多语言事件说明分开保存。'
 return '未找到独立的 2.0.0 语义路径。保留原工程资料。'
def old_label(n):
 o=orows[n]
 return getheading(o)
def bmsval(z):
 return joins([orows[n][15]for n in z['ids']],None)
def combine(a,sep='、'):
 return sep.join(uniq(str(x)for x in a if x not in (None,'','—')))or None
def rnums(ns):return '、'.join(str(i)for i in ns)
def section(z):
 f=z['f']
 if f in LMT5:return '仅 LMT 及固定式储能 IND-BESS。均以配备 BMS 为前提。'
 if f in (SOCE,'capacityExhaustionThreshold'):return '仅 EV。'
 return 'EV、LMT、工业电池。'
def flag(z):
 f,x,k=z['f'],z['x'],z['k'];ids=z['ids']
 if not ids:return '2.0.0 新增' if f==MV else '补齐原表缺项'
 if any(permchange(n,z)for n in ids):return '披露权限调整'
 if f in [CYC,WASTE]:return '多项合并'
 if f==SELF:return '记录结构调整'
 if f in DOCS:return '文件结构调整'
 if f=='detailedComposition':return '多项共用'
 if f in [CHEM,SOC,*LIFE,ENV]:return '结构调整'
 if k in ['manufacturingLocality',TIME]:return '字段更名'
 if any(len(mapped[n])>1 for n in ids):return '分项核对'
 if f in [HAZ,SOCE,*LMT5,'negativeEvents',MP,MI,MC,ID] or z['r'][11]!=orows[ids[0]][7]:return '必填条件核对'
 if f in T:return '计量单位核对'
 if f in urg or f==SPEC:return '编码核对'
 return '已映射'
def notedelta(z):
 f,k=z['f'],z['k']
 if f==MV:return '2.0.0 新增的公开选填项。在线表无对应行。'
 if not z['ids']:return '在线 E 列未列出此标识属性。该属性在旧语义模型中已存在，按识别组合使用。'
 if f=='ratedCapacity':return '按在线 E 列 ratedCapacity 对齐。原表为公开，2.0.0 为 RES3。与第 89 行 batteryCapacity 分开核实取值及权限。'
 if f=='batteryCapacity':return '按 E 列 batteryCapacity 对齐，保留 PUB。原表标为动态，请结合第 88 行核实来源，勿仅按中文名交换数据。'
 if f=='powerCapability':return '在线为公开，2.0.0 为 RES3。初始功率 originalPowerCapability 仍公开。'
 if f=='roundTripEnergyEfficiency':return '在线为公开，2.0.0 为 RES3。仅在适用时提交，与初始能效分开管理。'
 if f==CYC:return '原表充电与放电两行合成一个非负整数。核实循环统计口径，不能将两行简单加总。'
 if f==WASTE:return '10 项内容按语言整合。保留原始业务资料，输出时不继续发送 10 个独立子键。'
 if f==SELF:return '原表自放电率改为非空数组，每项提供 value、unit 和 recordedTime。按 percentPerYear 核实年化口径。'
 if f=='detailedComposition':return '沿用原表 6 项共用一个多语言对象的映射。CAS 等信息按需纳入文字，独立子键未定义。'
 if f==DOCS[-1]:return '在线 5 项共用一个字段。仅将适用的合规测试结果逐份组成非空文件数组，字段必填不代表每一种报告都必填。'
 if f in DOCS:return '由单文件改为非空数组，每份提供媒体类型、链接和 checksum。'
 if k=='manufacturingLocality':return 'manufacturingCity 更名。所在地与区域至少一项，两者可以同时提供。'
 if f==MP:return '生产国家或地区改用两位大写字母，所在地与区域至少提供一项。'
 if f==ID:return selectcond(f)
 if f==MI:return selectcond(f)
 if f==MC:return selectcond(f)
 if f==SYM:return '原表第 35 行拆分。适用时按所含标识填受控代码数组。'
 if f==COLL:return '原表第 35 行拆分为分类收集标识确认和化学符号。此项固定为布尔值 true。'
 if f==TIME:return 'lastUpdate 更名为 lastUpdated，提交带时区的更新时间。'
 if f==SOC:return '外层由数组改成单个对象，内部 bin 仍为非空数组。三类均在开始使用后应填。'
 if f==TEMP:return '把原温度范围对象拆成范围和参考试验两行，两项都要提供。'
 if f in VOLT:return '电压数值和单位必填，温度范围 valueRange 选填。填范围时四个成员都必须提供。'
 if f in LIFE:return '改为包含 value 和 unit 的对象。数值须大于 0，单位为 '+T[f]+'。'
 if f==POWER:return 'powerLimit 为非空数组，各项包含数值、单位及可选温度范围。'
 if f==SOCE:return '旧表要求 BMS 提供出厂值。官方允许新电池暂缺，不能根据必填标记预设 100%。'
 if f in LMT5:return selectcond(f)
 if f==ENV:return '外层对象内保留直方图数组。按当前词表提交观测特性和单位。'
 if f==SPEC:return '三条标识采用带 /semantics/ 的 2.0.0 路径。子组必须与电池类别一致。'
 if f==HAZ:return '有相关物质时填写。三类机器校验均允许省略，不再一律必填。'
 if f=='internalResistance':return '在线第 112 行名称含“初始”。按 E 列对应单个电池的 RES3 内阻，与公开层的电芯和电池包内阻分开。'
 if f in [CRM,CHEM]:return z['r'][19]
 if f in T:return '提交 value 和 unit，单位使用 '+T[f]+'。'+(selectcond(f) if z['r'][11]!='M' else '')
 if f in [CAT,'granularity','dppStatus','batteryStatus']:return z['r'][19]
 return z['r'][12] if z['r'][11]!='M'else z['r'][19]
# Use the desktop workbook for its layout and engineering key order only. All old-side values come from the live spreadsheet.
for z in mains:
 r=z['r'];k=z['k'];f=z['f']
 ids=origins[k]
 z['ids']=ids;z['hids']=ids
 z['comp']=ids[0]if ids else newid[k]
 checks=flag(z);z['summary']=notedelta(z)
 if ids:
  refo=orows[ids[0]]
  r[1]=first(refo[0])or r[1]
  r[2]=first(refo[1])or r[2]
  r[9]=combine((oldpath[n,k]for n in ids),'\n')
  r[17]=combine((orows[n][14]for n in ids),'/')
  assert r[17] in ['Static','Dynamic','BMS'],(k,r[17])
  r[22]=combine(({'2':'系统获取','0':'手动填报'}[orows[n][12]] for n in ids),' / ')
  r[26]=combine((orows[n][20]for n in ids))or '待分配'
 else:
  r[1],r[2]=( ('自愿披露','补充数据') if f==MV else ('标识符和产品数据','电池识别信息') )
  r[9]=None;r[17]='Static';r[22]='待确认';r[26]='待分配'
 if any(i in (109,110)for i in ids):
  r[3]='初始电芯内阻'if f=='internalCellResistance'else'初始电池包内阻'
  z['summary']='沿用在线表的初始内阻名称。官方区分电芯与电池包两个层级，两者都必填。'
 if f==MV:r[4]='新增自愿数据'
 elif not ids:r[4]='原表未列出'
 elif len(ids)>2:r[4]='原表 '+str(len(ids))+' 行合并' if f==WASTE else '原表 '+str(len(ids))+' 行共用'
 else:r[4]='第 '+rnums(ids)+' 行'+(' · 权限' if checks=='披露权限调整' else ' · 拆分' if len(mapped[ids[0]])>1 else '')
 r[7]='在线 V4.0 对照' if ids else '2.0.0 官方属性'
 r[8]=checks
 r[10]=newcat(f);r[11]=newlevel(z)
 r[21]=checks
 r[23]=('BMS＋售后记录（建议）' if f=='negativeEvents' else 'BMS' if r[17]=='BMS' else '建议用'+srcnote(f))
 r[29]=history_value(ids)
 note=[z['summary']]
 if ids:note.append('在线工程化4.0 第 '+rnums(ids)+' 行。')
 if r[17]=='BMS':note.append('原表 P 列出厂值标记 '+str(bmsval(z)or'未指定')+'。原表工程要求与官方机器校验分别管理。')
 if f in [CYC,WASTE]:note.append('字段来源页保留每一项旧字段的名称与路径。')
 if f==SOC:note.append('官方测试数据含负区间，仅展示结构。实际填报应核实百分比边界。')
 if f==CHEM:note.append('官方样例仅供结构核对。已有对应代码时应优先使用，例如磷酸铁锂选 lithiumIonLFP。')
 if f==MV:note.append('JSON-LD 的自愿数据上下文见语义指南第 12 至 13 页。')
 if z['x'].endswith('.value') and f in T:note.append('组装示例 '+r[27].split('组装示例 ')[1].splitlines()[0])
 note.append('示例来源 '+(p2.paths[z['sample']]if z['sample']!='工程示例' else '工程示例，未使用官方样例值。'))
 r[27]='\n'.join(note)
 # historical comparison must never be populated from the old local sheet
 assert r[29]==history_value(origins[k])
if __name__=='__main__':
 print('online maps',len(orows),sum(bool(t) for t in mapped.values()),len(brandnew),len(empty),len([z for z in mains if z['ids']]),sum(len(z)for z in mapped.values()))
 print('split',[(n,','.join(z['k'] for z in mapped[n]))for n in mapped if len(mapped[n])>1])
 print('new',list(newid))
 print('stats',Counter(z['r'][21] for z in mains),Counter(z['r'][17]for z in mains))
