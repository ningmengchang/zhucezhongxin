import fitz,pathlib,re
doc=fitz.open(next(pathlib.Path('render').glob('*.pdf')))
print(len(doc));seen=set()
for j,p in enumerate(doc):
 txt=p.get_text().replace('\n',' ')
 hd=p.get_text(clip=fitz.Rect(0,0,p.rect.width,100)).replace('\
',' ')[:24].strip()
 if hd not in seen:
  print(j+1,hd,len(txt));seen.add(hd)
  s=1.4 if j==0 else 1.2
  p.get_pixmap(matrix=fitz.Matrix(s,s)).save('render/pg'+str(j+1)+'.png')
  if j>0:
   p.get_pixmap(matrix=fitz.Matrix(1.45,1.45),clip=fitz.Rect(0,0,p.rect.width,min(270,p.rect.height))).save('render/head'+str(j+1)+'.png')
