from matrix import *
chrows=[];sources5=[];sourcerow={}
byline={}
def points(zs):return '、'.join('第'+str(z['i'])+'行' for z in zs)
def joinfield(zs,j,sep='\n',ident=False):
 if not zs:return None
 vals=uniq(z['r'][j] for z in zs)
 if len(vals)==1:return vals[0]
 if ident:return sep.join(str(a)+'）'+str(z['r'][j]or'—')for a,z in enumerate(zs,1))
 return sep.join(str(q or'—')for q in vals)
def oldkind(n,zs):
 if not zs:
  if orows[n][7] in ('M1','V1'):return '原表预留项'
  return '未设独立路径'
 if len(zs)>1:return '原项拆分'
 f=zs[0]['f']
 if f in ('detailedComposition',DOCS[-1]):return '原表共用字段'
 return flag(zs[0])
def compproof(n,zs):
 if not zs:return emissing(n)
 if n==35:return '分类收集标识固定为 true。镉、铅化学符号另以字符串数组表示，按适用性提供。'
 if n==97:return '最低和最高电压各给一个计量对象。两个电压值均必填，两个温度范围均为选填。'
 if n==108:return '自放电率与记录时间按数组条目配对，单位 percentPerYear。原表零值建议不等同于真实测量值。'
 if n in (40,41,42,43,44):return '共用合规测试结果字段。该字段为三类必填，不表示本行所列报告单独必填。仅按实际适用性整理文件。'
 if n in (57,58,59,60,61,62):return '按语言整合正极、负极和电解液组成。整个详细组成对象必填，CAS 等单项不独立校验。'
 if n in (117,118):return '第 117、118 行合成一个非负整数，按电池启用后的统一循环口径取值，两个旧计数不能直接相加。'
 if n==112:return '按 E 列映射至 RES3 的 internalResistance。原表名称为初始内阻，与第 109、110 行的公开内阻分开。'
 if n==94:return '原表 H、P 列均为 M。EV 新电池的 SOCE 可暂缺，2.0.0 的 EV 机器校验选填，不能推定默认值。'
 if n in (90,100,106,113):return selectcond(zs[0]['f'])
 return zs[0]['summary']
def oldsrc(n):
 o=orows[n]
 return '\n'.join(uniq([getheading(o),*([o[4].splitlines()[0]]if o[4] and n!=35 else ['chemicalSymbol、separateCollectionSymbol']if n==35 else [])]))
def newrow(n,zs):
 o=orows.get(n)
 if o:
  status=oldkind(n,zs)
  note=compproof(n,zs)
  title=oldsrc(n)
  row=[n,title,None,None,status,o[6],None,o[7],None,o[8],None,o[9],None,o[10],None,o[11],None,o[14],None,None,note]
 else:
  z=zs[0]
  row=['—','原表未列出',None,None,z['r'][21],None,None,None,None,None,None,None,None,None,None,None,None,None,None,None,z['summary']]
 if zs:
  row[3]=points(zs)
  for destj,jj in ((2,5),(6,10),(8,11),(10,13),(12,14),(14,15),(16,16),(18,17),(19,20)):
   row[destj]=joinfield(zs,jj,ident=len(zs)>1)
  if n and (n,7)in inherited:row[20]+='\n原 H 列与第 '+str(inherited[n,7])+' 行合并，本处展开。'
  if n and orows[n][15]:row[20]+='\n在线出厂标记 '+orows[n][15].replace('\n','，')+'。'
 else:
  row[2]='无独立标准字段';row[19]='无独立路径'
 return row
propnames={x.split('.')[-1]for x in NEW}
notations={str(o)for k,g in p2.voc.items()for o in g.objects(None,SKOS.notation)}
def addproof(n,z):
 t=orows.get(n)
 if z:
  r=z['r'];k=z['k']
  token=oldpath[n,k] if n else None
  raw=token.split('.')[-1] if token else ''
  status=oldkind(n,mapped[n])if n else flag(z)
  if n and len(mapped[n])>1:src='按原表对象拆分'
  elif n and len(z['ids'])>1:src='多条映射到同一属性'
  elif not n:src='官方模型补充'
  else:src='原 E 列与官方路径核实'
  rename='新增' if not n else '结构拆分'if len(mapped[n])>1 else '内容合并' if len(z['ids'])>1 and z['f']in [WASTE,CYC]else '是' if raw!=k and raw!=r[6] and token!=z['x'] else '否'
  explanation=z['summary']
  if n and (n,4)in inherited:explanation+='\n原表 E 列合并，取自第 '+str(inherited[n,4])+' 行。'
  ar=[r[0],r[3],token,k,r[6],status,src,r[10],getheading(t)if t else None,n,'是'if raw in propnames else ('否'if raw else '—'),'是'if raw in notations else ('否'if raw else'—'),rename,r[20],r[28],explanation,r[12],points([z])]
  sourcerow.setdefault(k,len(sources5)+2)
 else:
  ar=[None,first(t[2]),None,None,None,oldkind(n,[]),'在线 E 列为空',t[6],getheading(t),n,'—','—','—',None,None,emissing(n),'原表业务项保留在对照页。未生成独立的标准字段。',None]
 sources5.append((ar,z,n))
for n,o in orows.items():
 zs=mapped[n]
 assert n==len(chrows)+2
 chrows.append((newrow(n,zs),zs,n))
 for z in (zs or [None]):addproof(n,z)
for z in brandnew:
 assert newid[z['k']]==len(chrows)+2
 chrows.append((newrow(None,[z]),[z],None))
 addproof(None,z)
assert set(sourcerow)==set(ordered)
assert len(chrows)==136 and len(sources5)==144
def titlelist():
 headings=[list(srcsheets[n][0])for n in range(5)]
 headings[0][4]='在线 V4.0 对照'
 headings[0][9]='在线语义字段'
 headings[0][-1]='在线4.0源行'
 headings[2][-2]='在线4.0源行'
 headings[3]=['在线4.0源行','在线 V4.0 工程字段及语义标识','2.0.0 工程化字段','新版主表定位','处理类型','原电池分类','新版电池分类','原必填','新版必填','原披露权限','新版披露权限','原数据格式','新版数据格式','原单位','新版单位','原枚举项','新版枚举项','原动静态','新版动静态','2.0.0 官方 JSON 路径','变更说明与核对建议']
 headings[4][2]='在线 E 列语义字段'
 headings[4][3]='2.0.0 工程化字段'
 headings[4][8]='在线工程字段名称'
 headings[4][9]='在线4.0源行'
 headings[4][10]='原属性名仍在新版 JSON 中'
 headings[4][11]='原名仍为 SKOS 代码'
 headings[4][12]='是否补充或更名'
 headings[4][13]='2.0.0 官方 JSON 路径'
 return headings
headers=titlelist()
if __name__=='__main__':
 print('stats',len(info),len(chrows),len(sources5),Counter(o[0][4]for o in chrows))
 for n in [35,44,88,97,108,133]:print(n,[str(c)[:50] for c in chrows[n-2][0][:11]])
 print('further',[(i+2,z['r'][5])for i,z in enumerate(mains)if len(z['r'][12])>88])
