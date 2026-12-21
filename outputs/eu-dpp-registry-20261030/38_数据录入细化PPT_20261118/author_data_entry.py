from pathlib import Path
from copy import deepcopy
import json
from lxml import etree as E

OUT=Path(__file__).resolve().parent
WS=OUT/'ppt_workspace'
AUTH=WS/'authoring-svg-flat'
SVG='http://www.w3.org/2000/svg'
NS={'s':SVG}
FONT='微软雅黑'

API_ROWS=[
 ['动态数据推送API','调整动态数据结构\n例如：SOC采用直方图分布数据','客户IT配合调整数据结构'],
 ['物料数据推送API\n（静态数据）','无改动','无需处理'],
 ['客户实体推送API\n（静态数据）','无改动','无需处理'],
 ['客户SN数据推送API\n（静态数据）','涉及生产地址推送时\n调整对应数据结构','涉及时：客户IT配合修改\n未涉及：无需处理'],
 ['供应商SN数据推送API\n（静态数据）','涉及生产地址推送时\n调整对应数据结构','涉及时：客户推动相关供应商配合修改\n未涉及：无需处理'],
]
SYSTEM_ROWS=[
 ['护照编辑器','系统升级','无需处理'],
 ['实体｜料号','无改动，本次不涉及','无需处理'],
 ['实体｜经济运营商','相关字段调整为选填\n由系统升级处理','无需处理'],
 ['实体｜公司主体','相关字段调整为选填\n由系统升级处理','无需处理'],
 ['变更功能','同步调整静态字段录入\n由系统升级处理','无需处理'],
 ['护照状态机','系统升级','无需处理'],
 ['期初数据导入','系统升级\n提前提供最新导入模板','使用最新导入模板\n线下准备动态数据'],
]
OTHER_ROWS=[
 ['02  护照注册','注册模块、自动化逻辑\nToken逻辑、EU Registry凭证管理'],
 ['03  数据展示环节','二维码展示页改动'],
 ['04  欧盟注册中心交互','语义模型1.0转换逻辑、JTC24接口改动'],
 ['05  数据割接策略','手动补数据、系统割接方案'],
]

def node(tag,**attrs):
 return E.Element('{'+SVG+'}'+tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})

def atom(parent,id,tag,**attrs):
 g=node('g',id=id);x=node(tag,**attrs);g.append(x);parent.append(g);return x

def text(parent,id,content,x,y,size=21,color='#243447',bold=False,line_height=28):
 t=atom(parent,id,'text',x=x,y=y,font_family=FONT,font_size=size,fill=color,font_weight='bold' if bold else 'normal')
 for i,line in enumerate(content.split('\n')):
  value=line+(' ' if i<len(content.split('\n'))-1 else '')
  if i==0:t.text=value
  else:
   span=node('tspan',x=x,dy=line_height);span.text=value;t.append(span)
 return t

def new_page(source,title,subtitle,focus=None,focus_color='#EAF2FA'):
 root=deepcopy(source)
 for child in list(root):
  if child.get('data-pptx-source-ref','').startswith('slide:'):root.remove(child)
 text(root,'page-title',title,38,48,32,'#000000',True)
 text(root,'page-subtitle',subtitle,38,112,20,'#556477')
 if focus:
  atom(root,'customer-focus-bg','rect',x=38,y=132,width=1204,height=38,fill=focus_color)
  text(root,'customer-focus-text',focus,52,158,19,'#234C6D',True)
 return root

def add_table(root,key,headers,rows,widths,heights,y=190,size=21,action_column=False):
 x=38;total_w=sum(widths);height=sum(heights)
 group=node('g',id=key);group.set('data-pptx-replace-with','table')
 resolved=[]
 raw=[headers]+rows
 for ri,vals in enumerate(raw):
  cells=[]
  for ci,val in enumerate(vals):
   fill='#2D638D' if ri==0 else ('#F1F6FB' if ci==0 else '#FFFFFF')
   color='#FFFFFF' if ri==0 else ('#234C6D' if ci==0 else '#243447')
   bold=ri==0 or ci==0
   if ri>0 and action_column and ci==2:
    if val=='无需处理':fill='#EEF7F0';color='#257149';bold=True
    else:fill='#FFF6E6';color='#8A5912';bold=True
   cells.append({'text':val,'fill':fill,'color':color,'bold':bold,'align':'l','valign':'middle','font_size':size,'padding':{'left':14,'right':12,'top':8,'bottom':8}})
  resolved.append(cells)
 payload={'schema':'ppt-master.semantic-table.v2','name':key,'x':x,'y':y,'width':total_w,'height':height,
          'columns':resolved[0],'rows':resolved[1:],'column_widths':widths,'row_heights':heights,'strict_grid':True,
          'style':{'font_family':FONT,'font_size':size,'header_font_size':size,'band_row':False,'border_color':'#D5E0EC','border_width':1,
                   'header_fill':'#2D638D','header_text':'#FFFFFF','body_fill':'#FFFFFF','body_text':'#243447','valign':'middle'}}
 meta=node('metadata',type='application/json');meta.text=json.dumps(payload,ensure_ascii=False);group.append(meta)
 yy=y
 for ri,cells in enumerate(resolved):
  xx=x
  for ci,cell in enumerate(cells):
   atom(group,f'{key}-r{ri}c{ci}-fill','rect',x=xx,y=yy,width=widths[ci],height=heights[ri],fill=cell['fill'],stroke='#D5E0EC',stroke_width=1)
   lines=cell['text'].split('\n');lh=28
   baseline=yy+(heights[ri]-len(lines)*lh)/2+size+2
   text(group,f'{key}-r{ri}c{ci}-text',cell['text'],xx+14,baseline,size,cell['color'],cell['bold'],lh)
   xx+=widths[ci]
  yy+=heights[ri]
 root.append(group)

def save(root,name):
 (AUTH/name).write_bytes(E.tostring(root,encoding='UTF-8',xml_declaration=True))

def main():
 # User explicitly delegated table layout and paging; this records the concrete approved scope.
 plan={'source':'37_模型4.0_PPT第17页定位_20261118/护照模型升级4.0详情说明及下一步安排-20261118(1).pptx',
       'authorization':'用户逐项提供01数据录入内容，并明确允许table格式和自行酌情处理页样式。',
       'content_mapping':{'17':'本轮用户原文：接口5项','18':'本轮用户原文：平台及数据准备7项','19':'原第17页02–05四环节原文','20':'原第18页客户配合事项'},
       'modules':{'notes':'preserve','narration':'off','transitions':'preserve','object_animation':'preserve','native_tables':'on'},
       'unchanged_pages':'原第1–16页、原第18页的内容及原生对象不改；Master/Layout保持原样。'}
 (OUT/'制作计划与授权.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2))
 source=E.parse(str(AUTH/'slide_17.svg')).getroot()
 one=new_page(source,'01 数据录入｜API调整与客户配合','区分动态、静态接口，按实际涉及范围明确客户责任。',
              '客户侧重点：动态数据由客户IT适配；供应商接口由客户推动相关供应商配合。')
 add_table(one,'data-entry-api-table',['功能项','系统侧处理','客户侧动作'],API_ROWS,[282,442,480],[50,82,66,66,86,90],action_column=True)
 text(one,'page-footnote','SN相关接口仅在涉及生产地址推送时需要调整；未涉及则无需处理。',38,683,17,'#556477')
 save(one,'slide_17.svg')
 two=new_page(source,'01 数据录入｜系统升级与数据准备','平台功能由系统升级完成，客户按最新模板准备期初动态数据。',
              '客户侧重点：除期初动态数据准备外，本页其余项目无需客户处理。','#EDF7F0')
 add_table(two,'data-entry-system-table',['功能项','系统侧处理','客户侧动作'],SYSTEM_ROWS,[282,442,480],[46,54,50,60,60,70,50,82],y=185,size=20,action_column=True)
 save(two,'data_entry_system.svg')
 other=new_page(source,'工程化4.0系统功能项识别','护照注册、数据展示、欧盟交互与数据割接。')
 add_table(other,'other-workstreams-table',['实施环节','项目清单'],OTHER_ROWS,[325,879],[52,118,92,104,104],y=158,size=22)
 save(other,'remaining_workstreams.svg')
 pages=[{'source_slide':i} for i in range(1,17)]+[
  {'source_slide':17},{'source_slide':17,'svg':'data_entry_system.svg'},
  {'source_slide':17,'svg':'remaining_workstreams.svg'},{'source_slide':18}]
 (WS/'page_plan.json').write_text(json.dumps({'schema':'ppt-master.roundtrip-page-plan.v1','pages':pages},ensure_ascii=False,indent=2))
 (OUT/'表格内容核对.json').write_text(json.dumps({'api':API_ROWS,'system':SYSTEM_ROWS,'other':OTHER_ROWS},ensure_ascii=False,indent=2))
 print('已写入20页顺序方案及第17–19页原生表格；前16页和原第18页引用不改。')

if __name__=='__main__':main()
