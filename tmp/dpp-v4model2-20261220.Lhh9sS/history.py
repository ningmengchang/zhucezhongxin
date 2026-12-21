from matrix import *
# Spreadsheet 4 preserves historical values on their original side. The new side is projected from the new main table.
def picknotes(i):
 if i==3:return ['dppStatus'],'仅在原状态能明确换算为有效或无效时映射，工作流状态需单独保留。'
 if i==15:return ['registrantIdentity'],'仅当原主体实际承担注册或护照责任时使用其名称。'
 if i==8:return [],'原值为标识符。registrantIdentity 的官方释义为名称，不能直接取原编号。'
 if i in [41,42]:return [DOCS[-1]],'仅在文件确实为合规测试结果时纳入，并补齐链接、媒体类型和校验信息。'
 if 58<=i<=63:return ['detailedComposition'],'可作为详细材料组成的文字来源。新版未为该旧字段定义独立键。'
 if 65<=i<=68:return [HAZ],'可按业务整理为有害物质说明。字符串数组没有独立的 CAS、等级、位置或浓度属性。'
 if 71<=i<=74:return [DOCS[1]],'将零部件编号与备件来源联系方式整理到文件中，再提供文件链接及校验信息。'
 if i==83:return [WASTE],'按语言整合到废电池预防与管理信息内，核实覆盖范围。'
 if i==90:return [SOC],'旧单点 SOC 不能直接变成直方图，需有历史分箱统计。'
 if i==92:return ['minimalVoltage','maximumVoltage'],'按上下界分别核对最低、最高电压。温度范围与电压范围分开处理。'
 if i in [93,94]:return ['originalPowerCapability'],'原字段区分 SOC 测试点，2.0.0 仅有一个初始功率量值。须先确认试验条件。'
 if i==97:return [POWER],'旧数值按实际工况转换为限值数组，每项带数值和单位。'
 if 102<=i<=104:return [SELF],'核实年化自放电率和测量时间后逐条组成记录数组。'
 if 105<=i<=108:return [('internalCellResistance' if i in (105,107) else 'internalPackResistance')],'先核实交流和直流测试方法。2.0.0 只区分电芯、电池包两个层级。'
 if i==109:return ['internalResistanceIncrease'],'统一测试基准和电池层级后，核实增长百分比。'
 if i==110:return ['ohmicResistance','internalResistance'],'区分健康状态下的欧姆电阻和单个电池内阻，核实测量方法与适用分类。'
 if i==113:return [CYC],'先核对旧完全循环数与新充放电循环次数口径。新版为一个非负整数。'
 if i==118:return ['environmentalConditionHistogram'],'温度时序数据需先分箱统计，不能直接填入直方图。'
 if i in [120,121,122]:return ['negativeEvents'],'仅在符合负面事件定义时纳入多语言事件说明，计数不能直接代替说明。'
 return [],'2.0.0 中未建立可直接对应的独立路径。保留历史值，不自动写入标准字段。'
def mainrefs(zs):return '、'.join('第'+str(z['i'])+'行'for z in zs)
def addchange(orig,zs,status,note,cand=False):
 z=(zs or [None])[0];ar=[None]*21
 if orig:
  for j in (0,1,5,7,9,11,13,15,17):ar[j]=orig[j]
 elif not orig:
  ar[0]='—';ar[1]='—'
 ar[4]=status
 if zs:
  for j,idx in [(2,5),(6,10),(8,11),(10,13),(12,14),(14,15),(16,16),(18,17),(19,20)]:
   vals=uniq(k['r'][idx]for k in zs)
   if len(vals)==1:ar[j]=vals[0]
   else:ar[j]=joins(vals,None)
  if cand:ar[19]='候选：'+ar[19]
  ar[3]=mainrefs(zs)
 ar[20]=note
 chrows.append((ar,zs))
chrows=[]
for i,o in sorted(hist.items()):
 zs=byh.get(i)
 if zs:
  z=zs[0]
  if i==27:status='对象拆分';note='生产地点拆为所在地、国家或地区代码和区域。国家或地区代码必填，其余两项至少提供一项。'
  elif z['f']==WASTE:status='内容合并';note='与其他废电池管理信息合并为一个多语言对象。原信息作为内容依据保留。'
  else:
   status='已映射' if z['r'][21]=='已核对' and tname(i)==z['k'] else '已映射／'+('名称调整'if z['r'][21]=='已核对'else z['r'][21])
   note=z['r'][12]+'\n'+z['summary']
  addchange(o,zs,status,note)
 else:
  keys,note=picknotes(i)
  addchange(o,[byname[k]for k in keys],'候选映射待确认' if keys else '旧表保留待确认',note,bool(keys))
for z in mains:
 if not z['hids']:
  addchange(None,[z],('2.0.0 新增'if z['f']==MV else 'v4 独立工程字段'),'原 3.4 表未建立直接映射。'+z['r'][12]+'\n'+z['summary'])
# Spreadsheet 5 shows every incoming row and its destination, even after a many-to-one conversion.
propnames={x.split('.')[-1]for x in NEW}
notations={str(o)for k,g in p2.voc.items()for o in g.objects(None,SKOS.notation)}
sources5=[];sourcerow={}
inv={i:z for z in mains for i in z['ids']}
assert set(inv)==set(range(2,94))
for rn in [*range(2,94),None]:
 z=inv[rn] if rn else byname[MV]
 row=legacy[rn-2]if rn else None
 r=z['r'];k=z['k'];f=z['f'];i=z['i']
 was=row[5] if rn else None
 h=(27 if f==MP else row[29])if rn else None
 hword=tname(h)if h else None
 why=r[8]
 if rn and len(z['ids'])>1:
  why='旧项合并';outcome='合并到 '+z['fid']+'，保留旧编号 '+row[0]+'。'
  if f==WASTE:outcome+='按语言整合文字，不再单独提交此旧键。'
  else:outcome+='核对计数口径后上传一个非负整数。'
 elif rn and was!=k:outcome='采用 2.0.0 的官方新名称。'
 elif rn and k.endswith('.valueRange'):outcome='区间保留独立工程行，按官方路径嵌入父项。'
 elif rn and f==SELF:outcome='移除旧外层对象，自放电率条目与记录时间逐项对应。'
 elif not rn:outcome='新增公开选填字段，按对象组织。'
 else:outcome='沿用工程名。以 U 列给出的 2.0.0 路径组装。'
 check=('原表第'+str(rn)+'行 · '+row[0]+'\n原路径 '+row[20]+'\n' if rn else '')+z['summary']
 if rn==75:check+='\n原路径缺少 []，已校正数组层级。'
 if f==MP:check+='\n对应 3.4 的生产地点父级，原值需按新版结构拆分。'
 o=[z['fid'],r[3],was,k,r[6],why,r[7],r[10],hword,h,('是'if was in propnames else'否')if was else'—',('是'if was in notations else'否')if was else'—','新增'if not rn else '合并'if len(z['ids'])>1 else '是' if was!=k else '否',r[20],r[28],outcome,check,'第'+str(i)+'行']
 sourcerow.setdefault(k,len(sources5)+2)
 sources5.append((o,z))
assert len(sources5)==93 and set(sourcerow)==set(byname)
if __name__=='__main__':
 print(len(chrows),Counter(x[0][4] for x in chrows).most_common(6),len(sources5),len(byh))
 print('overflow',[(n,max(len(str(c or '')) for r in ab for c in r))for n,ab in [('main',[z['r']for z in mains]),('ch',[k[0]for k in chrows]),('rules',[k[0]for k in ruleitems]),('sources',[k[0]for k in sources5])]])
 print('v4 hidden names',[(q[0],str(q[1])[:11])for q,z in chrows if q[0]!='—' and len(str(q[15]or''))>500])
 print('typical sample',[(k,v['r'][3])for k,v in byname.items() if not v['r'][3] or '\\n' in v['r'][3]])
