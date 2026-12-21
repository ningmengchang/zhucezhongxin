from pathlib import Path
import struct,json,unicodedata,sys
from zipfile import ZipFile
from lxml import etree

def inspect_sfnt(p):
 b=Path(p).read_bytes();count=struct.unpack_from('>H',b,4)[0];tabs={}
 for i in range(count):
  tag,checksum,offset,length=struct.unpack_from('>4sIII',b,12+16*i);tabs[tag.decode()]=(offset,length)
 glyph_count=struct.unpack_from('>H',b,tabs['maxp'][0]+4)[0];cmap={};o=tabs['cmap'][0]
 for i in range(struct.unpack_from('>H',b,o+2)[0]):
  plat,enc,off=struct.unpack_from('>HHI',b,o+4+i*8);s=o+off;fmt=struct.unpack_from('>H',b,s)[0]
  if plat not in [0,3]:continue
  if fmt==4:
   seg=struct.unpack_from('>H',b,s+6)[0]//2
   ends=struct.unpack_from('>'+str(seg)+'H',b,s+14);starts=struct.unpack_from('>'+str(seg)+'H',b,s+16+seg*2)
   deltas=struct.unpack_from('>'+str(seg)+'h',b,s+16+seg*4);rngoff=s+16+seg*6;offs=struct.unpack_from('>'+str(seg)+'H',b,rngoff)
   for j in range(seg):
    for cp in range(starts[j],ends[j]+1):
     if cp==65535:continue
     gid=(cp+deltas[j])&65535
     if offs[j]:
      gid=struct.unpack_from('>H',b,rngoff+j*2+offs[j]+2*(cp-starts[j]))[0]
      if gid:gid=(gid+deltas[j])&65535
     if gid:cmap[cp]=gid
  elif fmt==12:
   groups=struct.unpack_from('>I',b,s+12)[0]
   for j in range(groups):
    start,end,gid=struct.unpack_from('>III',b,s+16+j*12)
    for cp in range(start,end+1):
     if gid+cp-start:cmap[cp]=gid+cp-start
 loca=None
 if 'loca' in tabs:
  fmt=struct.unpack_from('>h',b,tabs['head'][0]+50)[0]
  loca=list(struct.unpack_from('>'+('I' if fmt else 'H')*(glyph_count+1),b,tabs['loca'][0]))
 def supports(cp):
  gid=cmap.get(cp,0)
  if gid==0 or gid>=glyph_count:return False
  if loca and loca[gid+1]==loca[gid] and not chr(cp).isspace():return False
  return True
 info={'glyph_slots':glyph_count,'unicode_mapped_characters':len(cmap),'unicode_mapped_cjk':sum(0x3400<=x<=0x9fff for x in cmap),'nonempty_outline_glyphs':sum(loca[i+1]>loca[i] for i in range(glyph_count)) if loca else None,'fsType':struct.unpack_from('>H',b,tabs['OS/2'][0]+8)[0] if 'OS/2' in tabs else None}
 return info,supports

def text_from(path):
 p=Path(path)
 if p.suffix.lower()=='.docx':
  with ZipFile(p) as z:
   return '\n'.join(''.join(etree.fromstring(z.read(x)).itertext()) for x in z.namelist() if x.startswith('word/') and x.endswith('.xml') and any(y in x for y in ['document.xml','header','footer']))
 if p.suffix.lower()=='.json':
  def strings(x):
   if isinstance(x,str):return [x]
   if isinstance(x,list):return sum([strings(v) for v in x],[])
   if isinstance(x,dict):return sum([strings(v) for v in x.values()],[])
   return []
  return '\n'.join(strings(json.loads(p.read_text())))
 return p.read_text()

if __name__=='__main__':
 base=Path(__file__).resolve().parent
 info,supports=inspect_sfnt(base/'font10.ttf')
 for p in sys.argv[1:]:
  text=text_from(p);chars={c for c in text if not c.isspace()};cjk={c for c in chars if '\u3400'<=c<='\u9fff'}
  missing=sorted(c for c in chars if not supports(ord(c)));missing_cjk=sorted(c for c in cjk if not supports(ord(c)))
  print(json.dumps({'document':p,'font':str(base/'font10.ttf'),'font_info':info,'distinct_characters':len(chars),'distinct_cjk':len(cjk),'missing_character_count':len(missing),'missing_cjk_count':len(missing_cjk),'missing_cjk':''.join(missing_cjk),'missing_non_cjk':''.join(c for c in missing if c not in cjk)},ensure_ascii=False,indent=2))
