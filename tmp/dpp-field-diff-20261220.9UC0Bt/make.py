from tables import *
import xlsxwriter,unicodedata as ud,datetime,textwrap,sys,math
from xlsxwriter.utility import xl_col_to_name
OUT='欧盟电池护照_语义模型1.0.0与2.0.0_全类别字段差异清单_20261220.xlsx'
W=Path.cwd()
NAVY='#102942';NAVYM='#1B3B59';BLUE='#235575';INK='#1D3448';FG='#142D45';SLATE='#486277';LINE='#DCE5EB';PALE='#EFF5F9'
TEAL='#096A66';AMBER='#86531B';WHITE='#FFFFFF'
PALL={'blue':(BLUE,'#E9F1F9'),'teal':(TEAL,'#E7F5F1'),'gold':('#635436','#F7F2E9')}
FN='Microsoft YaHei'
def fmt(wb,**kw):
 x={'font_name':FN,'font_size':10,'font_color':INK,'valign':'vcenter','text_wrap':True}
 x.update(kw);return wb.add_format(x)
def write_l(s,r,c,text,link,style):
 s.write_url(r,c,link,style,string=text)
def wide(s):
 return sum(1.0 if ud.east_asian_width(z) in 'WFA' else .62 if z in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789' else .52 if z in 'abcdefghijklmnopqrstuvwxyz' else .45 if z in '-+[] ()#._ =,:/' else .69 for z in s)
def lines(s,w,pt,mono=False):
 usable=(w*7-13)/(pt*4/3)
 if mono:usable*=.94
 return sum(max(1,math.ceil(wide(x)/(usable*.87)))+(1 if len(x)>58 and (' ' in x or '，' in x) and wide(x)>1.6*usable and w<50 else 0) for x in str(s).split('\n'))
def rowheight(t,row):
 n=max(lines(a,col,t['fs'],i in t['mono']) for i,(a,col) in enumerate(zip(row,t['widths'])))
 return min(397,max(33,math.ceil(n*1.62*t['fs']+11)))
def tone(x):
 if x in ['拒绝','均拒绝','禁填','移除','补充禁填','优先改造','必填 → 选填','层级调整','对象改数组','文档改数组','数组改单对象','两项合并','十项合并','合并','调整','层级与单位','子项改名与格式','数组元素重构','数值改对象','并入父字段','下移至每项','格式变更']:return ('#8B3626','#FBEDE6')
 if x in ['新增','新增代码','新增枚举','新增选填','新增必填','新增条件项','通过','均通过','选填','按需新增','必填放宽','仅 SHACL 放宽','仅 SHACL','子项不变','必填未变','沿用','未变','范围仍选填','规则未变','保留','同名一致','编码变化']:return ('#0D655A','#E7F5F0')
 if x in ['未声明','无此字段','—']:return ('#6D7D8A','#F1F4F7')
 if x in ['必填','PUB','调整规则','同名有变','更新编码','计量单位','单位编码','词表编码','文案变化']:return ('#214D75','#E8F1FA')
 return ('#77541F','#FCF4DF')
def layout(sh,name,land=True):
 sh.hide_gridlines(2)
 if land:sh.set_landscape()
 sh.set_paper(8 if name!='总览' else 9)
 sh.fit_to_pages(1,0 if name!='总览' else 1)
 sh.center_horizontally();sh.set_margins(.26,.26,.42,.42)
 sh.set_footer('&L&8EU   /   BATTERY PASSPORT      1.0.0  →  2.0.0&C&8'+name+'&R&8&P  /  &N',{'margin':.2})
def datasheet(wb,sh,t,idx):
 name=t['name'];hdr=t['cols'];N=len(hdr);last=N-1
 ac,light=PALL[t['color']];lastrow=len(t['data'])+3
 layout(sh,name);sh.set_zoom(85 if sum(t['widths'])<255 else 80)
 sh.set_tab_color(ac);sh.freeze_panes(4,t['freeze']);sh.repeat_rows(0,3)
 sh.print_area(0,0,lastrow,last);sh.set_selection(4,t['freeze'],4,t['freeze'])
 for i,w in enumerate(t['widths']):sh.set_column(i,i,w)
 fmt1=fmt(wb,bold=True,font_size=15,font_color=WHITE,bg_color=NAVY,align='left',indent=1)
 fmt2=fmt(wb,font_size=10,font_color=SLATE,bg_color=PALE,align='left',indent=1)
 fmt3=fmt(wb,font_size=10,font_color=ac,bg_color=light,align='left',indent=1)
 fmtLink=fmt(wb,font_size=10,bold=True,font_color=ac,bg_color=light,align='center',underline=1)
 head=fmt(wb,bold=True,bg_color=NAVYM,font_color=WHITE,right=1,right_color='#476580',align='center',font_size=10)
 headHi=fmt(wb,bold=True,bg_color=ac,font_color=WHITE,right=1,right_color='#5D7F91',align='center',font_size=10)
 sh.set_row(0,36);sh.set_row(1,34);sh.set_row(2,23);sh.set_row(3,34)
 sh.merge_range(0,0,0,last,f'{idx:02}    /    '+t['title'],fmt1)
 sh.merge_range(1,0,1,last,t['desc'],fmt2)
 c=1 if t['widths'][0]<19 else 0
 if c:sh.merge_range(2,0,2,c,'',fmtLink)
 write_l(sh,2,0,'‹  返回总览',"internal:'总览'!A1",fmtLink)
 sh.merge_range(2,c+1,2,last,'共 '+str(len(t['data']))+' 行    ·    1.0.0 → 2.0.0    /    '+{'字段差异':'优先查看新版字段、新规则和建议处理。仅示例或业务说明变动见「全量及必填」。','工程化4.0':'筛选「调整」和「复核」查看受影响的原表行。','全量及必填':'每列仅在有变化时显示箭头。全部表示四个视图。','分类校验':'筛选单一类别后，再按顶层要求变化或视图定位。','报文样例':'单元格为示例片段，省略处不用于报文提交。','业务适用':'使用场景和 BMS 条件不由 IND 的单份 JSON Schema 自动区分。','校验实测':'两层结果不一致时，请同时查看输入和说明。'}.get(name,'可在下方按列筛选，或用字段名查找。'),fmt3)
 for i,col in enumerate(hdr):sh.write(3,i,col+'   ',headHi if i in t['key'] else head)
 sh.autofilter(3,0,lastrow,last)
 cache={}
 def sty(col,a,alt,link=False):
  ismark=col in t['mark']
  color,bg=tone(a) if ismark else (INK,WHITE if not alt else '#F4F8FB')
  center=col in t['cent'] or ismark
  bold=ismark or col in t['key']
  if col in t['key']:color=ac
  if a=='—':color='#8598A6';center=True;bold=False
  if link:color=TEAL
  mono=col in t['mono']
  key=(color,bg,center,bold,mono,link)
  if key not in cache:
   cache[key]=fmt(wb,font_name='Calibri' if mono else FN,font_size=(t['fs']+0.5 if mono else t['fs']),font_color=color,bg_color=bg,bold=bold,align='center' if center else 'left',bottom=1,bottom_color=LINE,right=1,right_color='#E3EBF1',underline=1 if link else 0,indent=0 if center else 1)
  return cache[key]
 for j,row in enumerate(t['data'],4):
  sh.set_row(j,rowheight(t,row))
  for ci,a in enumerate(row):
   isurl=(name=='来源与口径' and str(a).startswith('https://'))
   ft=sty(ci,a,j%2,isurl)
   if isurl:write_l(sh,j,ci,'打开'+str(row[1])+'  ↗',a,ft)
   elif isinstance(a,int):sh.write_number(j,ci,a,ft)
   else:sh.write_string(j,ci,a,ft)
def overview(wb,s):
 layout(s,'总览');s.set_tab_color(NAVY);s.set_zoom(90)
 s.set_column(0,11,12.7)
 s.print_area(0,0,26,11)
 def fm(font,bg,sz=10,bold=False,al='left',**k):
  return fmt(wb,font_size=sz,bold=bold,font_color=font,bg_color=bg,align=al,indent=int(al=='left'),**k)
 def cell(r,a,b,val,st):
  if a==b:s.write(r,a,val,st)
  else:s.merge_range(r,a,r,b,val,st)
 def full(r,val,st):cell(r,0,11,val,st)
 def h(r,p):s.set_row(r,p)
 def gap(r):h(r,7)
 band=fm(WHITE,NAVYM,11,True)
 top=fm(WHITE,NAVY,19,True)
 intro=fm('#D1E1EB',NAVY,10)
 h(0,39);h(1,25);full(0,'欧盟电池护照   /   语义模型字段差异清单',top);full(1,'1.0.0   →   2.0.0         EVB  ·  LMT  ·  IND        /        Core、Batteries 与三类电池子组        /        核查日期  2026-12-20',intro)
 gap(2);h(3,34);h(4,25)
 for i,(n,label) in enumerate([('68 → 68','顶层字段总量 · 三类合计去重'),('56','新版对应项有机器规则变化'),('92','工程化 v4.0 行已映射'),('96','边界场景 · 双层本地验证')]):
  bg=('#E9F1F9','#E2F3EE','#EDF2F6','#F9EFE1')[i];co=(BLUE,TEAL,NAVYM,AMBER)[i]
  cell(3,i*3,i*3+2,n,fm(co,bg,18,True,'center'))
  cell(4,i*3,i*3+2,label,fm(co,bg,10,True,'center'))
 gap(5)
 h(6,25);full(6,'01    字段变更统计',band)
 for j,(title,txt) in enumerate([
  ('同名字段','两版共有 64 个同名键。51 项的 JSON 约束有变，另有 1 项只调整 SHACL，即详细组成 detailedComposition 放宽多语言限制。'),
  ('新旧名称','另 4 项为最后更新时间改名、充放电次数合并、自放电率调整层级和新增 voluntaryData。两版字段总数相同。'),
  ('工程化表','建议调整 72 行、复核 3 行、沿用 17 行。原表 10 条废电池信息按语种归并，新版自愿数据无旧行，按需新增。')],7):
  h(j,30);cell(j,0,1,title,fm(TEAL,'#E9F4F1',10,True,'center'));cell(j,2,11,txt,fm(INK,'#F2F6FA' if j%2 else WHITE,10))
 gap(10)
 h(11,25);full(11,'02    各类电池的机器校验要求    /    可用字段中，EVB 有 51 项变更，LMT 和 IND 各有 54 项变更',band)
 sty=fm(SLATE,'#E4ECF3',10,True,'center');h(12,23)
 for a,b,title in [(0,1,'类别'),(2,2,'可用'),(3,3,'必填'),(4,4,'选填'),(5,5,'禁填'),(6,11,'原来必填、现在可省略的字段')]:cell(12,a,b,title,sty)
 for j,a in enumerate(G,13):
  x,y=fcount(p1,a),fcount(p2,a)
  h(j,33 if a=='lmt' else 26)
  bg=PALE if j%2 else WHITE
  cell(j,0,1,{'evb':'EVB  电动汽车','lmt':'LMT  轻型交通工具','ind':'IND  工业 >2 kWh'}[a],fm(NAVY,bg,10,True,'center'))
  for ci,k in enumerate(['可用','必填','选填','禁填'],2):
   vals=[68-z['禁填'] if k=='可用' else z[k] for z in (x,y)]
   cell(j,ci,ci,' → '.join(map(str,vals)),fm(TEAL if k=='必填' else INK,bg,11,k=='必填','center'))
  cell(j,6,11,{'evb':'有害物质、认证能量状态（SOCE）','lmt':'有害物质、剩余容量、剩余功率能力、剩余往返能效、自放电率、欧姆电阻','ind':'有害物质。固定式储能与其他工业电池共用同一份 IND 模型。'}[a],fm(INK,bg,10))
 h(16,27);full(16,'机器允许缺省时，仍需核对是否为新电池、是否配有 BMS 和实际用途。两版均要求三类电池分别提交电芯内阻和电池包内阻。',fm(AMBER,'#FAF1E4',10))
 gap(17)
 h(18,25);full(18,'03    点击工作表名称查看明细',band)
 info=['只看发生实质变化的字段','含未变项和各类必填条件','按本地字段 ID 找迁移方案','核对嵌套结构和每项必填','JSON 与 SHACL 依据行号','区分储能、其他 IND 和 BMS','受控值、单位及算法','新旧 JSON 并排比较','定位两层差异和例外','JSON-LD 与字段 IRI','错误码增删与文本变化','标识、视图、通用规则','发布链接、样本与口径']
 for ix,n in enumerate(WT):
  r=19+ix//3;c=4*(ix%3);h(r,30);ac,lt=PALL[WT[n]['color']]
  f=fm(ac,lt,10,True,'center',underline=1,bottom=1,bottom_color=WHITE)
  cell(r,c,c+1,'',f)
  write_l(s,r,c,n+'  ›',"internal:'"+n+"'!A1",f)
  cell(r,c+2,c+3,info[ix],fm(SLATE,'#F4F7F9',9,False,'center',bottom=1,bottom_color=WHITE))
 cell(23,4,11,'建议先看「字段差异」和「工程化4.0」，再按字段核对其余工作表。',fm(SLATE,'#F4F7F9',9))
 gap(24);h(25,27);h(26,24)
 full(25,'口径    公开和三个受限视图合并，同名只计一次。具名 JSON 路径 211 → 221，含父项和具名子项。各页中的箭头表示旧版到新版。',fm(INK,'#E7EEF4',9))
 full(26,'来源    欧委会两版语义资源包。指南 V5 仅辅助解释业务条件。本地校验结果不代表欧盟注册中心实际验收结果。',fm(WHITE,NAVYM,9))
def main():
 wb=xlsxwriter.Workbook(str(W/OUT),{'strings_to_urls':False,'strings_to_formulas':False})
 wb.set_properties({'title':'欧盟电池护照语义模型字段差异清单 1.0.0 → 2.0.0','subject':'EVB、LMT、IND 字段、适用条件和机器规则','author':'DPP 字段对照','comments':'2026-12-20 · 基于欧委会公开语义包的中文工程分析。'})
 home=wb.add_worksheet('总览');sheets={n:wb.add_worksheet(n) for n in WT}
 overview(wb,home)
 for idx,(n,t) in enumerate(WT.items(),1):
  datasheet(wb,sheets[n],t,idx)
  print(n,len(t['data']),max(rowheight(t,row) for row in t['data']))
 home.activate()
 wb.close()
 print((W/OUT).stat().st_size)
if __name__=='__main__':main()
