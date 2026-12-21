from make import *
import fitz
fitz.TOOLS.mupdf_display_errors(False)
def norm(s):
 return re.sub(r'[\s·\u00ad\u200b]','',ud.normalize('NFKC',s))
def audit():
 doc=fitz.open(next(Path('render').glob('*.pdf')));st=defaultdict(list);fac=defaultdict(str)
 for j,pg in enumerate(doc):
  txt=pg.get_text()
  title=txt.splitlines()[1]
  st[title].append(j+1);fac[title]+=norm(txt)
 for name,t in WT.items():
  errors=[]
  assert name in fac,name
  for i,r in enumerate(t['data'],5):
   for j,txt in enumerate(r):
    if (len(str(txt))>5 and norm(str(txt)) not in fac[name]):
     errors.append((i,j+1,str(txt).replace('\n',' | ')[:85]))
  print(name,st[name],len(errors),str(errors[:2])[:180])
if __name__=='__main__':audit()
