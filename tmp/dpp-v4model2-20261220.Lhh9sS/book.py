from cross import *
from openpyxl.worksheet.filters import AutoFilter
from openpyxl.worksheet.hyperlink import Hyperlink
from openpyxl.worksheet.views import Selection,SheetView,SheetViewList
from openpyxl.worksheet.dimensions import ColumnDimension
from openpyxl.worksheet.datavalidation import DataValidation, DataValidationList
from openpyxl.worksheet.page import PageMargins
from openpyxl.worksheet.properties import PageSetupProperties
from openpyxl.worksheet.pagebreak import RowBreak,ColBreak
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.utils import get_column_letter as cl
from openpyxl.comments import Comment
from copy import copy
from functools import lru_cache
from math import ceil
from datetime import datetime
from zipfile import ZipFile
import re,sys,time,os
def cmt(c,txt,w=365,h=None):
 if not txt:return
 note=Comment(txt,'工程化 V4.0')
 note.width=w;note.height=h or max(90,min(460,(sum(1+int(len(t)*13/(w-30))for t in txt.splitlines())+2)*19))
 c.comment=note
def rgb(c):return 'FF'+c.strip('#')
blue='173A52'
gold='85612A'
teal='246D70'
bg='F2F6F9'
dark='243848'
linkcolor='176E91'
@lru_cache(None)
def font(c=dark,bold=False,size=10,link=False):
 return Font(name='Noto Sans CJK SC',sz=size,color=rgb(c),bold=bold,underline='single'if link else None)
@lru_cache(None)
def fill(c):
 return PatternFill(patternType='solid',fgColor=rgb(c))
@lru_cache(None)
def align(mid=False,vert='center',indent=0):
 return Alignment(horizontal='center'if mid else 'left',vertical=vert,wrap_text=True,indent=indent)
# Row-height estimate takes both Chinese and long unbroken property names into account.
def weight(c):
 if unicodedata.east_asian_width(c) in ('W','F'):return 2.09
 if c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':return 1.34
 if c in 'ijlI .,/\\:_-[]|()':return .65
 if c in 'mMW@#':return 1.64
 return 1.08
@lru_cache(None)
def nlines(v,width):
 if not v:return 1
 width=max(5,width-2.5)
 ll=0
 for row in str(v).split('\n'):
  if not row:ll+=1;continue
  total=0;ll+=1
  for s in re.findall(r'[a-zA-Z0-9_]+[.\/-]?|.',row):
   ln=sum(weight(c)for c in s)
   if ln>width:
    if total>0:ll+=1;total=0
    ll+=int((ln-.01)//width);total=ln%width
   elif total+ln>width:ll+=1;total=ln
   else:total+=ln
 return ll
titles=['工程化v4.0','枚举字典','规则与映射','在线4.0变更对照','字段来源核对']
# Preserve the number/order of columns and the template's hide/show settings.
widths=[
 [15,25,27,25,21,36,33,26,25,48,24,23,55,35,27,29,50,15,53,63,62,22,25,32,26,82,30,77,107,29],
 [34,19,39,32,48,60,49,76,65,84],
 [18,22,43,14,72,24,22,76,72,65,86,98,26,18],
 [17,42,41,23,22,28,28,14,23,30,35,28,32,20,29,48,52,19,19,66,65],
 [15,29,49,37,34,22,29,30,36,18,24,22,19,61,98,64,64,18]]
hidden=[{1,2,3,8,9,10,*range(23,31)},set(),set(range(9,15)),set(range(12,20)),set()]
centers=[{1,11,12,14,17+1,22,23,25,27,30},{2},{1,2,4,6,7,13,14},{1,4,5,6,7,8,9,10,11,18,19},{1,6,8,10,11,12,13,18}]
rowmin=[53,44,44,50,50]
zoom=[85,85,80,80,80]
freeze=['G2','D2','E2','D2','D2']
def sheetsetup(si,sh):
 sh.title=titles[si]
 assert len(headers[si])==len(widths[si])==sh.max_column
 sh.delete_rows(2,sh.max_row-1)
 sh.row_dimensions.clear()
 sh.column_dimensions.clear()
 sh.data_validations=DataValidationList()
 sh.auto_filter=AutoFilter()
 sh.views=SheetViewList(sheetView=[SheetView(showGridLines=False, zoomScale=zoom[si],zoomScaleNormal=zoom[si],tabSelected=(si==0),workbookViewId=0)])
 sh.freeze_panes=freeze[si]
 for sel in sh.sheet_view.selection:
  if sel.pane=='bottomRight':sel.activeCell=freeze[si];sel.sqref=freeze[si]
 for j,w in enumerate(widths[si],1):
  sh.column_dimensions[cl(j)]=ColumnDimension(sh,index=cl(j),min=j,max=j,width=w,hidden=j in hidden[si],bestFit=False)
 sh.row_dimensions[1].height=43
 for j,t in enumerate(headers[si],1):
  c=sh.cell(1,j)
  c.comment=None;c.hyperlink=None;c.value=t
  c.font=font('FFFFFF',True,11)
  hue=gold if (si==0 and j in (12,13))or(si==2 and j in(7,8))or(si==3 and j in(8,9)) else teal if (si==0 and j in(15,16,17))or(si==2 and j in(9,10))or(si==3 and j in range(12,18))else blue
  c.fill=fill(hue)
  c.alignment=align(True)
 sh.sheet_properties.pageSetUpPr=PageSetupProperties(fitToPage=True,autoPageBreaks=False)
 sh.sheet_properties.tabColor=rgb([blue,teal,'386185',gold,'4C7286'][si])
 sh.page_setup.orientation='landscape'
 sh.page_setup.paperSize='8' # A3
 sh.page_setup.fitToWidth=1;sh.page_setup.fitToHeight=0;sh.page_setup.scale=None
 sh.page_margins=PageMargins(left=.24,right=.24,top=.52,bottom=.43,header=.2,footer=.2)
 sh.print_options.horizontalCentered=True
 sh.print_title_rows='1:1';sh.print_title_cols=None
 sh.row_breaks=RowBreak();sh.col_breaks=ColBreak()
 sh.oddHeader.left.text='电池护照  /  工程化 V4.0'
 sh.oddHeader.right.text='语义模型 2.0.0    |    '+sh.title
 sh.oddFooter.left.text='在线工程化4.0 对照     ·     2026-12-20'
 sh.oddFooter.right.text='&P / &N'
 for part in [sh.oddHeader.left,sh.oddHeader.right,sh.oddFooter.left,sh.oddFooter.right]:
  part.size=9;part.color=blue
def write(si,i,vals,info=False):
 sh=wb.worksheets[si]
 assert len(vals)==len(headers[si]),(si,i,len(vals))
 lim=1
 for j,v in enumerate(vals,1):
  if v=='':v=None
  c=sh.cell(i,j);c.value=v
  if isinstance(v,str):c.data_type='s'
  c._style=copy(wb._cell_styles[9 if info else 2 if i%2==0 else 5])
  c.alignment=align(j in centers[si])
  if j not in hidden[si] and v is not None:
   lim=max(lim,nlines(str(v),widths[si][j-1]))
 h=max(rowmin[si],ceil(16.0*lim+12.0))
 if h>397:print('height large',si,i,h)
 sh.row_dimensions[i].height=min(397,h)
 return None
def goto(c,sn,dest,desc=None,underline=False):
 assert c.value is not None
 tip=desc or ('打开'+titles[sn]+'的 '+dest)
 c.hyperlink=Hyperlink(ref=c.coordinate,location="'"+titles[sn]+"'!"+dest,tooltip=tip)
 c.font=font(linkcolor,False,10,underline)
def external(c,url):
 c.hyperlink=Hyperlink(ref=c.coordinate,target=url,tooltip='在浏览器中查看原始资料')
 c.font=font(linkcolor,False,10,True)
def accent(c,txt=None):
 val=txt or str(c.value)
 if '披露权限调整'in val:
  c.fill=fill('FDE7DB');c.font=font('983F22',True)
 elif any(x in val for x in ('新增','补齐','未列出')):
  c.fill=fill('DEF1EE');c.font=font('155F59',True)
 elif '原表预留'in val or '未设独立'in val:
  c.fill=fill('EFF1F5');c.font=font('5B6775',False)
 elif any(x in val for x in ('拆分','合并','更名','结构调整','原表共用')):
  c.fill=fill('E7EFF8');c.font=font('245578',True)
def markreq(c):
 t=str(c.value)
 if t in ('M','必填','父项内必填'):fg,b='244C3E','E2F0E8'
 elif t in ('V','选填'):fg,b='33577A','E7EFF8'
 elif t in ('禁填',):fg,b='983F22','FBE5DF'
 else:fg,b='604817','FFF0CA'
 c.fill=fill(b);c.font=font(fg,True)
def dv(sh,vs,cs):
 data=DataValidation(type='list',formula1='"'+','.join(vs)+'"',allow_blank=True,showDropDown=False,showErrorMessage=True,errorTitle='无效内容',error='请选择列表中的值。')
 sh.add_data_validation(data)
 for addr in cs:data.add(addr)
def update_headers():
 basecomments=[
 {'A':'原模板的工程字段编号延续使用。合并及新增项使用 V4-0200 至 V4-0202。',
 'D':'基于欧盟语义模型 2.0.0 的中文工程名称。原表名称请见在线4.0变更对照。',
 'E':'对照钉钉“工程化4.0”工作表的 E 列。点击跳转到相应的原始行。多行合并时跳转至第一行，其余原行见 AD 列。',
 'F':'83 个工程字段覆盖 68 个顶层属性。计量行展开到 value，配套单位和数组子项见“规则与映射”。',
 'G':'使用官方属性名。计量值和温度区间显示所属量名，完整路径见 U 列。',
 'H':'点击查看本字段逐条来源及在在线 4.0 中的位置。',
 'J':'在线表 E 列的语义字段。去除路径前的 $. 及填写说明，归一化前内容保留在对照页批注。',
 'K':'工程分类区分 EV、LMT、IND-other 和 IND-BESS。模型的 IND 子组涵盖容量超过 2 kWh 的工业电池。固定式储能的适用性见 M 列。',
 'L':'业务必填条件。M 必填，C 条件必填或组合必填，V 选填，N/A 业务不适用。IND 同时包含 IND-other 与 IND-BESS。机器规则见“规则与映射”。',
 'M':'按 2.0.0 校验规则和电池数据点指南 V5 区分业务适用条件与机器约束。指南封面为 2026-12-23，晚于本次核对日。',
 'N':'按实际语义视图归类。在线原值 Public、PLI 等与新版的对照见第 4 个工作表。',
 'O':'工程字段 U 所指位置的数据类型。顶层对象、数组和子项另列在“规则与映射”。',
 'P':'括号内或说明中的英文代码是 unit 实际提交值。直方图单位组合按官方样例说明。',
 'Q':'直接列出受控代码及 JSON 枚举。点击 O 或 Q 的蓝字进入相应字典。空白表示无固定业务枚举。',
 'R':'保留在线 O 列的 Static、Dynamic、BMS。BMS 表示工程采集分类，未将该标签推定为官方规定的数据来源或更新频率。',
 'S':'依据官方语义定义整理的英文简述。','T':'以业务填写为目的的中文释义。','U':'点击进入具体分类的 JSON 与 SHACL 规则。数组元素用 [] 表示。',
 'V':'在线 4.0 与 2.0.0 的主要核对事项。涉及多个变更的字段详见适用条件和对照页。','W':'按原表 M 列转写，0 为手动填报，2 为系统获取。','X':'原表明确标记 BMS 时沿用，其他来源为工程建议。','Y':'多语言对象和文件的 language 单独区分。','Z':'按 U 列路径给出 JSON 值。样例只说明结构，不可代替真实电池的数据。','AA':'取在线 4.0 的责任部门或岗位。多行映射时合并去重。','AB':'包括原表行号、组装示例、样例出处和原表的出厂值标记。','AC':'资源包内相对路径、JSON Pointer、SHACL 和词表出处。','AD':'唯一的原表是在线“工程化4.0”工作表，多行合并时列出全部来源。'},
 {'C':'官方代码或模型标识对应的层级。','F':'JSON 实际提交的短码、布尔值或完整标识。model 和 batch 仅用于通用词表说明。','J':'来源文件的行号或 JSON Pointer。'},
 {'G':'只表达 JSON Schema 的 required、not 或父对象内的条件。业务条件和 SHACL 见 H 列。','H':'对子项，应先判断其父对象是否存在。JSON 与 SHACL 不同时分别注明。','I':'显示隐藏的 I 至 N 列可以查看结构限制和来源。','M':'对应的在线工程化4.0行号。','N':'点击返回新版主表。'},
 {'A':'第 2–133 行与钉钉“工程化4.0”行号逐条对应，随后 4 行是新版补充。','B':'主值摘自在线 D、E 列，批注保留原名称和 E 列原文。','C':'遇到一个原字段对应多个工程项时，按相同编号对照右侧各列。','D':'蓝字定位到新版主表第一项。多项拆分时还可点击 A 列源行，进入逐项来源页。','E':'主处理类型。第 88、99、104 行按在线 E 列核对后从公开改为受限。','H':oheads[7],'I':'新版业务必填条件，详见主表 L、M 列。共用项的整体必填不能直接推导为每个原字段都必填。','L':'L 至 S 列沿用原模板默认隐藏，展开可查看格式、单位、枚举与动静态的逐项对照。'},
 {'A':'新版工程字段编号，多条原表记录合并时可重复。','C':'按在线 E 列拆分的原始语义标识。空白表示原表未填写或该项为新版补充。','J':'点击进入在线4.0变更对照。','K':'核对原属性末级名称是否出现在新版 JSON 中。路径是否保留以 N 列及处理结论为准。','L':'按原属性末级标识与 2.0.0 官方 SKOS notation 比对。','R':'点击返回新版主表。'}]
 for si,comments in enumerate(basecomments):
  for key,txt in comments.items():cmt(wb.worksheets[si][key+'1'],txt)
def construct():
 for si,sh in enumerate(wb.worksheets):sheetsetup(si,sh)
 sh,sd,sr,sc,sp=wb.worksheets
 for i,arr in enumerate(dictrows2,2):
  write(1,i,arr)
  sd['F'+str(i)].font=font(teal,True)
  if arr[2] in ('model','batch'):
   sd['F'+str(i)].fill=fill('F5EFE1');sd['F'+str(i)].font=font(gold)
  if arr[0]=='EU-CONTENT-SPEC':sd['F'+str(i)].fill=fill('E4F1EE')
 for i,(arr,u) in enumerate(info,2):
  write(2,i,arr,True)
  sr['C'+str(i)].font=font(blue,True)
  if u:external(sr['E'+str(i)],u)
  if arr[2]=='优先复核披露权限':
   goto(sr['E'+str(i)],3,'E88')
 for i,(arr,z,x,a,b,ban) in enumerate(ruleitems,len(info)+2):
  write(2,i,arr)
  goto(sr['N'+str(i)],0,'F'+str(z['i']))
  if x==root(x):
   sr['C'+str(i)].font=font(blue,True)
  markreq(sr['G'+str(i)])
  if ban:sr['A'+str(i)].fill=fill('FBE5DF')
  else:
   ek=z['ekey']
   if arr[9]:
    if x.endswith('.unit') and unitlabel(z['f'],x):ek='measurement-unit'
    if x.endswith('algorithm'):ek='checksum'
    if x.endswith('observedCharacteristic'):ek='observed-characteristic'
    if x.endswith(('binRangeUnit','binValueUnit')):ek='measurement-unit'
    if ek and nlines(arr[9],62)==1:goto(sr['J'+str(i)],1,'C'+str(dictstarts[ek]))
  cmt(sr['E'+str(i)],'对应新版主表第 '+str(z['i'])+' 行  '+z['k']+'\n'+arr[11],475)
  if arr[8] or arr[9]:cmt(sr['H'+str(i)],joins([arr[8],arr[9]]),470)
 for i,(arr,zs,n) in enumerate(chrows,2):
  write(3,i,arr)
  if n:
   old=orows[n]
   cmt(sc['B'+str(i)],'在线第 '+str(n)+' 行\nC 列数据项\n'+old[2]+'\nD 列工程字段\n'+old[3]+'\nE 列原始映射\n'+ (old[4]or'空白')+('\nE 列源自合并单元格第 '+str(inherited[n,4])+' 行。' if (n,4)in inherited else ''),470)
   if old[19]:cmt(sc['U'+str(i)],'在线 V4.0 的取值逻辑和建议（保留原文）\n'+old[19],435)
   if old[15]:cmt(sc['R'+str(i)],'在线第 '+str(n)+' 行 P 列出厂标记\n'+old[15])
  accent(sc['E'+str(i)])
  if zs:
   if len(zs)>1:
    goto(sc['A'+str(i)],4,'D'+str(next(k for k,(_,zz,nn)in enumerate(sources5,2) if n==nn and zz==zs[0])))
    if len(zs)==2:goto(sc['D'+str(i)],0,'F'+str(zs[0]['i']))
   else:
    goto(sc['D'+str(i)],0,'F'+str(zs[0]['i']))
    goto(sc['C'+str(i)],4,'D'+str(next(k for k,(_,zz,nn)in enumerate(sources5,2) if n==nn and zz==zs[0])))
   markreq(sc['I'+str(i)])
   if arr[4]=='披露权限调整':
    for cc in ('J','K'):
     sc[cc+str(i)].fill=fill('FDE7DB');sc[cc+str(i)].font=font('983F22',True)
   cmt(sc['I'+str(i)],joins([z['k']+'\n'+z['r'][12]for z in zs]),450)
   cmt(sc['C'+str(i)],'新版工程结构与原表逐项对应。\n'+joins([z['k']+'  →  主表第 '+str(z['i'])+' 行' for z in zs]))
 for i,(arr,z,n) in enumerate(sources5,2):
  write(4,i,arr)
  if n:goto(sp['J'+str(i)],3,'B'+str(n))
  if z:
   goto(sp['R'+str(i)],0,'F'+str(z['i']))
   goto(sp['D'+str(i)],0,'F'+str(z['i']))
  accent(sp['F'+str(i)])
 for z in mains:
  i=z['i'];r=z['r'];k=z['k'];x=z['x'];f=z['f']
  write(0,i,r)
  cells={cl(j):sh.cell(i,j) for j in range(1,31)}
  goto(cells['E'],3,'B'+str(z['comp']),'打开在线 V4.0 变更对照',True)
  goto(cells['H'],4,'D'+str(sourcerow[k]))
  goto(cells['U'],2,'E'+str(rulekeys[x]),'查看分类、结构与下级约束',True)
  if z['ekey']:
   tgt='Q' if r[16] and nlines(r[16],48)==1 else 'O'
   goto(cells[tgt],1,'C'+str(dictstarts[z['ekey']]),'查看本字段允许的提交代码')
  unitkey=unitlabel(f,x)
  if r[15]and unitkey:
   tgt='P' if nlines(r[15],27)==1 else 'O'
   if not cells[tgt].hyperlink:goto(cells[tgt],1,'C'+str(dictunit[unitkey.split(' / ')[0]]),'查看计量单位代码')
  elif f in (ENV,SOC) and not cells['O'].hyperlink:goto(cells['O'],1,'C'+str(dictstarts['measurement-unit']))
  if k.endswith('valueRange'):cells['F'].fill=fill('E2EFFA')
  else:
   if not z['ids'] or r[21] in ('结构调整','多项合并','分项核对','文件结构调整','字段更名','记录结构调整','多项共用'):cells['F'].fill=fill('DEF1EE')
  cells['F'].font=font(blue,True)
  if r[16] and not cells['Q'].hyperlink:cells['Q'].font=font('274E60',False,10)
  cells['D'].font=font(dark,True)
  markreq(cells['L']);accent(cells['V'])
  if r[21]=='披露权限调整':
   cells['N'].fill=fill('FDE7DB');cells['N'].font=font('983F22',True)
   cells['E'].fill=fill('FDE7DB')
  if r[17]=='BMS':cells['R'].fill=fill('E7EFF8');cells['R'].font=font('245578',True)
  cmt(cells['F'],r[3]+'  |  '+r[5]+'\n'+r[20]+'\n'+z['summary']+'\n'+('在线工程化4.0 第 '+rnums(z['ids'])+' 行' if z['ids'] else '在线表未单列')+'\n'+srcjson(f,x)+'\n'+(point(f)if point(f)=='Core'else '电池数据点指南 V5 '+point(f)),510)
  cmt(cells['E'],(('\n'.join('原表第 '+str(q)+' 行  '+getheading(orows[q])for q in z['ids'])+'\n')if z['ids']else '')+z['summary'],405)
  cmt(cells['O'],'示例取自'+('工程补充' if z['sample']=='工程示例'else '官方 '+z['sample'])+'。\n'+(r[27].split('组装示例 ')[1].splitlines()[0] if '组装示例 'in r[27] else r[25]),510)
  cmt(cells['Z'],r[27],445)
  if r[17]=='BMS':cmt(cells['R'],'在线 O 列为 BMS。原表 P 列出厂值要求为 '+str(bmsval(z))+'。\n'+r[12])
  if len(r[16]or'')>185:sh.row_dimensions[i].height=max(sh.row_dimensions[i].height,204 if f==CRM else 214 if f==CHEM else 174)
 dv(sh,['M','C','V','N/A','待确认'],['L'+str(z['i'])for z in mains if z['r'][11] in ('M','C','V','N/A')])
 dv(sh,['Static','Dynamic','BMS','待确认'],['R2:R'+str(sh.max_row)])
 update_headers()
 for si,s in enumerate(wb):
  s.auto_filter=AutoFilter(ref='A1:'+cl(s.max_column)+str(s.max_row))
  s.print_area='A1:'+cl(s.max_column)+str(s.max_row)
  if si==0:s.print_area='D1:V'+str(s.max_row)
 wb.active=0
 wb.views[0].firstSheet=0;wb.views[0].activeTab=0
 wb.properties.title='电池护照工程化字段表 V4.0 | 欧盟语义模型 2.0.0'
 wb.properties.subject='在线工程化4.0 · 电池语义模型映射及业务适用条件'
 wb.properties.description='工程化字段、字典、分类规则、在线 V4.0 对照及语义来源'
 wb.properties.creator='Codex';wb.properties.lastModifiedBy='Codex'
 wb.properties.keywords='DPP EVB LMT IND BMS 2.0.0'
 wb.properties.created=datetime(2026,12,20,7,0,0)
 out=work/targetname
 wb.save(out)
 print(out.name,out.stat().st_size,'bytes')
 for s in wb:
  print(s.title,s.max_row,s.max_column,'height',Counter(j.height for j in s.row_dimensions.values()).most_common(6),'max', max(j.height for j in s.row_dimensions.values()))
 return out
if __name__=='__main__':construct()
