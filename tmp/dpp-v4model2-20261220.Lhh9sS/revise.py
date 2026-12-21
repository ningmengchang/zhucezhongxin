from pathlib import Path
def patch(file,ls):
 p=Path(file)
 s=p.read_text()
 for a,b in ls:
  assert a in s, a
  s=s.replace(a,b)
 p.write_text(s)
patch('book.py',[
("""   goto(sc['D'+str(i)],0,'F'+str(zs[0]['i']))
   goto(sc['C'+str(i)],4,'D'+str(next(k for k,(_,zz,nn)in enumerate(sources5,2) if n==nn and zz==zs[0])))""","""   if len(zs)>1:
    goto(sc['A'+str(i)],4,'D'+str(next(k for k,(_,zz,nn)in enumerate(sources5,2) if n==nn and zz==zs[0])))
    if len(zs)==2:goto(sc['D'+str(i)],0,'F'+str(zs[0]['i']))
   else:
    goto(sc['D'+str(i)],0,'F'+str(zs[0]['i']))
    goto(sc['C'+str(i)],4,'D'+str(next(k for k,(_,zz,nn)in enumerate(sources5,2) if n==nn and zz==zs[0])))"""),
("""  if z['ekey']:goto(cells['Q'],1,'C'+str(dictstarts[z['ekey']]))
  unitkey=unitlabel(f,x)
  if r[15]and unitkey:
   goto(cells['P'],1,'C'+str(dictunit[unitkey.split(' / ')[0]]))
  elif f in (ENV,SOC):goto(cells['P'],1,'C'+str(dictstarts['measurement-unit']))""","""  if z['ekey']:
   tgt='Q' if r[16] and nlines(r[16],48)==1 else 'O'
   goto(cells[tgt],1,'C'+str(dictstarts[z['ekey']]),'查看本字段允许的提交代码')
  unitkey=unitlabel(f,x)
  if r[15]and unitkey:
   tgt='P' if nlines(r[15],27)==1 else 'O'
   if not cells[tgt].hyperlink:goto(cells[tgt],1,'C'+str(dictunit[unitkey.split(' / ')[0]]),'查看计量单位代码')
  elif f in (ENV,SOC) and not cells['O'].hyperlink:goto(cells['O'],1,'C'+str(dictstarts['measurement-unit']))"""),
('受控代码及 JSON 枚举。点击进入字典。空白表示无固定业务枚举，另有格式约束时请见规则页。','直接列出受控代码及 JSON 枚举。点击 O 或 Q 的蓝字进入相应字典。空白表示无固定业务枚举。'),
('点击到新版主表第一项，其他分项见同一单元格所列行号。','蓝字定位到新版主表第一项。多项拆分时还可点击 A 列源行，进入逐项来源页。'),
('  cells[\'F\'].font=font(blue,True)',"  cells['F'].font=font(blue,True)\n  if r[16] and not cells['Q'].hyperlink:cells['Q'].font=font('274E60',False,10)"),
('if ek:goto(sr[\'J\'+str(i)],1,\'C\'+str(dictstarts[ek]))',"if ek and nlines(arr[9],62)==1:goto(sr['J'+str(i)],1,'C'+str(dictstarts[ek]))"),
('wb.properties.creator=\'电池护照项目组\';wb.properties.lastModifiedBy=\'电池护照项目组\'',"wb.properties.creator='Codex';wb.properties.lastModifiedBy='Codex'"),
('DPP EVB LMT IND BMS 2.0.0','DPP EVB LMT IND BMS 2.0.0')
])
patch('onlinebase.py',[
(""" if f==MV:r[4]='新增自愿数据'
 elif not ids:r[4]='原表未列出'
 elif len(ids)>2:r[4]='原表 '+str(len(ids))+' 项\\n'+checks
 else:r[4]='第 '+rnums(ids)+' 行\\n'+checks""",""" if f==MV:r[4]='新增自愿数据'
 elif not ids:r[4]='原表未列出'
 elif len(ids)>2:r[4]='原表 '+str(len(ids))+' 行合并' if f==WASTE else '原表 '+str(len(ids))+' 行共用'
 else:r[4]='第 '+rnums(ids)+' 行'+(' · 权限' if checks=='披露权限调整' else ' · 拆分' if len(mapped[ids[0]])>1 else '')"""),
("""if f in (CYC,WASTE):vnote""","""if f in (CYC,WASTE):vnote""") if False else ('/ IND-other / IND-BESS','/ IND-other / IND-BESS')
])
