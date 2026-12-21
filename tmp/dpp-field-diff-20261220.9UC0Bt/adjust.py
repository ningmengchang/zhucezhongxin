from pathlib import Path
def rep(file,before,after):
 q=Path(file)
 s=q.read_text()
 assert before in s,before
 q.write_text(s.replace(before,after))
rep('sources.py',"  if f in DOCS:note=","""  if f in (SOCE,*LMT5) and x.endswith('.value'):
   kind='必填与单位';note=('EVB' if f==SOCE else 'LMT')+' 从必填改为选填。单位用 '+T[f]+'。'+D[f][3]
  if f==SELF and x.endswith('.selfDischargingRate'):
   note='移除外层 Set。每条记录带 value、unit、recordedTime，单位 percentPerYear 需确认年化口径。LMT 由必填改选填。'
  if f in DOCS:note=""")
rep('sources.py',"  if f=='registrantIdentity':note=","""  if f=='manufacturingPlace' and x.endswith('manufacturingCity'):note='manufacturingCity 改为 manufacturingLocality。与 manufacturingRegion 至少给一项。'
  if f=='registrantIdentity':note=""")
rep('make.py',"fmtLink=fmt(wb,font_size=10,bold=True,font_color=WHITE,bg_color=ac,align='center')","fmtLink=fmt(wb,font_size=10,bold=True,font_color=ac,bg_color=light,align='center',underline=1)")
rep('make.py',"if isurl:write_l(sh,j,ci,a,a,ft)","if isurl:write_l(sh,j,ci,'打开'+str(row[1])+'  ↗',a,ft)")
rep('make.py','01    变更怎么数','01    字段变更统计')
rep('make.py','02    各类电池的机器校验要求    /    同一类别内按顶层字段去重，数量均按 1.0.0 → 2.0.0 展示','02    各类电池的机器校验要求    /    可用字段中，EVB 有 51 项变更，LMT 和 IND 各有 54 项变更')
rep('make.py','旧版拆分后合并的内容仍需保留。','下表和明细中的箭头表示旧版到新版。')
rep('make.py','下表和明细中的箭头','各页中的箭头')
rep('make.py',"'author':'电池护照产品与研发'","'author':'DPP 字段对照'")
rep('tables.py','51 项同名 JSON 规则变化、4 项改名或重组或新增、1 项仅 SHACL 放宽。','51 项同名 JSON 规则变化，4 项涉及改名、重组或新增，另有 1 项仅 SHACL 放宽。')
rep('tables.py','fieldseq and main_rows()','main_rows()')
rep('tables.py','5 个 manifest.json','5 个 manifest.json')
rep('tables.py','不能简单理解为 JSON 的 minItems=maxItems=3。','JSON 没有写死 minItems=maxItems=3。')
rep('vocab.py','  a,b,path,name,tests,note=case','  a,b,path,name,tests,note=case\n  if i==92:name="沿用旧化学体系字符串数组"')
rep('vocab.py',"r'\\b[a-z][a-zA-Z]+\\b',x+' '+y", "r'\\b[a-z][a-zA-Z]+\\b',x+' '+y")
