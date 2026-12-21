from fields import *
from openpyxl.utils import get_column_letter as col
from zipfile import ZipFile
import json,hashlib
def brief(s,limit=70):
 if s is None:return ''
 return str(s).replace('\n',' ').strip()[:limit]
q=qv4
wb=openpyxl.load_workbook(q)
if __name__=='__main__':
 print(q,hashlib.sha256(q.read_bytes()).hexdigest())
 print([x for x in ZipFile(q).namelist() if not (x.startswith('xl/worksheets/sheet') or x.endswith('rels'))][:34])
 for i,s in enumerate(wb):
  print(s.title,s.max_row,s.max_column,'Freeze',s.freeze_panes,'filter',s.auto_filter.ref,'tables',list(s.tables),'dv',len(s.data_validations.dataValidation),'conditional',len(s.conditional_formatting),'zoom',s.sheet_view.zoomScale)
  print('merges',str(s.merged_cells)[:90],len(s.merged_cells.ranges),'hidden',s.sheet_state,'rows',Counter(j.height for j in s.row_dimensions.values()).most_common(5))
  print('col dims',' '.join(x+(':'+str(d.max) if d.max!=d.min else '')+'='+str(round(d.width,2))+('*' if d.hidden else '') for x,d in s.column_dimensions.items()))
  for z,t in enumerate(s.iter_rows(min_row=1,max_row=3)):
   print('|'.join(f'{col(c.column)}:{brief(c.value,35)}' for c in t if c.value is not None)[:500])
  print('formula',sum(1 for c in s._cells.values() if c.data_type=='f'),'comments',sum(c.comment is not None for c in s._cells.values()),'links',sum(c.hyperlink is not None for c in s._cells.values()),'print',s.print_area)
  with open('sheet'+str(i+1)+'.json','w') as f:json.dump(list(s.values),f,ensure_ascii=False,default=str)
