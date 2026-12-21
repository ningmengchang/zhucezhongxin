from read_sheets import *
from vocab import *
with open("oldrows","w") as fh:
 for i,r in enumerate(legacy,2):
  print(i,'|'.join(str(r[j] or '-').replace('\n','/') for j in [0,3,5,6,11,14,17,20,29]), (r[4]or'').replace('\n',' ')[:70],file=fh)
with open("nodes","w") as fh:
 for f in fieldseq:
  print(f,view(f),'/'.join(p2.jreq(a,view(f),f)[0] for a in G),T.get(f,''),file=fh)
  for x,n in exp(p2,f).items():
   print(' ',x[len(f):],n.dtype, n.status,short(n.rule)[:500],file=fh)
with open("voc2","w") as fh:
 for k,u in p2.voc.items():
  print(k,len(u),file=fh)
  for f in fieldseq:
   for su in u.subjects(SKOS.notation,Literal(f)):
    print(f, u.value(su,SKOS.prefLabel), u.value(su,SKOS.definition),file=fh)
with open("vis","w") as fh:
 for sh in wb:
  print(sh.title,'styles',file=fh)
  print('header',[c.style_id for c in sh[1]],file=fh)
  print('cells',Counter(tuple(c.style_id for c in rr) for rr in list(sh.rows)[1:]).most_common(3),file=fh)
  print('first header comments',[(c.column_letter,c.comment.text[:72])for c in sh[1] if c.comment][:4],file=fh)
  for colc in range(1,sh.max_column+1):
   if sh==wb.worksheets[0] and colc in [8,9,10,14,22,23,24,25,27]:
    print(colc,Counter(c[0].value for c in sh.iter_rows(min_row=2,min_col=colc,max_col=colc)).most_common(8),file=fh)
 for i,t in enumerate(wb._cell_styles[:55]):
  print(i,t.fontId,t.fillId,t.borderId,t.alignmentId,file=fh)
