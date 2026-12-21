import fitz, pathlib,collections,sys
p=fitz.open(next(pathlib.Path('rendered').glob('*.pdf')))
b={}
for idx,pg in enumerate(p):
 t=pg.get_text()
 k=next((v for v in ['工程化v4.0','枚举字典','规则与映射','在线4.0变更对照','字段来源核对'] if v in t[:175]),'?')
 b.setdefault(k,[]).append(idx)
print(b)
print(p[0].get_text()[:330])
for n,pg in enumerate(p):
 if n in [0,1] or any(n==c[0]for c in b.values()):
  pg.get_pixmap(matrix=fitz.Matrix(1.45,1.45),clip=fitz.Rect(0,0,pg.rect.width,min(420,pg.rect.height))).save('rendered/part'+str(n)+'.png')
