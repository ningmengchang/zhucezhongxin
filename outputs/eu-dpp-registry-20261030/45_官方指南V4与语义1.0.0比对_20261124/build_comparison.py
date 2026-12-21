from pathlib import Path
import json, zipfile, hashlib, re
from copy import deepcopy
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from jsonschema import Draft202012Validator, FormatChecker

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
BASE = ROOT / '03_语义资源'
GUIDE = 'https://single-market-economy.ec.europa.eu/document/download/cd1e5e6c-4a4a-4b99-995a-49eb6916187e_en'
RESOURCES = 'https://single-market-economy.ec.europa.eu/single-market/digital-product-passport/resources-documentation_en'
PUB = 'product/batteries/1.0.0/schemas/pub-batteries.schema.json'
COMMON = 'core/1.0.0/schemas/common.schema.json'
CHEM = 'product/batteries/1.0.0/vocabs/battery-chemistry.ttl'
SHAPES = 'product/batteries/1.0.0/shapes/pub-batteries-shapes.ttl'
pub = json.loads((BASE / PUB).read_text())
common = json.loads((BASE / COMMON).read_text())

rows = [
 [8, '制造地点', '第5—6页', 'Town改为Locality；地点仍包含地区、国家/司法辖区信息。', 'manufacturingPlace.manufacturingCity / manufacturingRegion / manufacturingCountry', '国家必填，城市或地区至少一个；城市/地区均为非空字符串。', '名称/定义口径调整；现有字符串可记录具体地点，JSON字段名仍未改。', '可调整界面字段说明；输出仍使用1.0.0原键名，不擅自新增locality。', PUB + ':150；battery-vocabulary.ttl:245'],
 [12, '电池化学体系', '第6页', '受控代码表，并允许“其他＋自由文本”。', 'batteryChemistry', 'URI数组；官方词表10项；无other概念、无自由文本配套字段。', '明确的表达缺口；伪造#other虽可能通过JSON正则，仍不满足SHACL词表成员规则。', '业务库可预留“其他说明”；官方输出仍按1.0.0词表，等待官方扩展与映射。', PUB + ':206；' + CHEM + ':22；' + SHAPES + ':152'],
]
for number, name, policy in [
 (17, '碳足迹声明', '2027-02-18实施时暂不填/展示；格式待后续实施法案明确。'),
 (18, '碳足迹标签', '2027-02-18实施时暂不填/展示；格式待后续实施法案明确。'),
 (19, '负责任采购/尽职调查信息', '2027-02-18实施时暂不填/展示；指南注明自2028-08-18要求。'),
 (20, '再生钴份额', '2027-02-18实施时暂不填/展示；后续适用按Article 8。'),
 (21, '再生锂份额', '2027-02-18实施时暂不填/展示；后续适用按Article 8。'),
 (22, '再生镍份额', '2027-02-18实施时暂不填/展示；后续适用按Article 8。'),
 (23, '再生铅份额', '2027-02-18实施时暂不填/展示；后续适用按Article 8。'),
 (45, '使用说明', '2027-02-18实施时暂不填/展示；指南说明适用规定等待Omnibus通过。'),
]:
 rows.append([number, name, '第12页' if number == 45 else ('第7页' if number < 20 else '第8页'), policy, '1.0.0未提供对应数据项字段', '所有18个JSON Schema的properties与电池词表中未提供该数据项。', '适用时间/业务规则澄清，并非JSON日期字段或日期格式变更。', '首批上线不新增为必填；保留后续扩展计划，不解释为永久取消。', 'V4变更说明第4页；各数据项所在页；1.0.0全部schema/vocab检索'])
for number, name, field, schema, line, multiple in [
 (43, '欧盟符合性声明', 'euDeclarationOfConformity', PUB, 355, False),
 (47, '零部件编号及备件来源', 'sparePartReplacementDetails', 'product/batteries/1.0.0/schemas/res1-batteries.schema.json', 13, True),
 (48, '拆卸信息', 'dismantlingInformation', 'product/batteries/1.0.0/schemas/res1-batteries.schema.json', 19, True),
 (49, '安全措施', 'safetyMeasures', 'product/batteries/1.0.0/schemas/res1-batteries.schema.json', 25, True),
 (50, '合规测试报告结果', 'complianceTestReportResults', 'product/batteries/1.0.0/schemas/res2-batteries.schema.json', 7, True),
]:
 rows.append([number, name, {43:'第12页',47:'第12—13页',48:'第13页',49:'第13页',50:'第13—14页'}[number], ('单个或多个文档链接及对应完整性信息。' if multiple else '声明文档链接及对应完整性信息。') + '指南未指定完整性算法或JSON键名。', field, '单个relatedResource对象；仅contentType、url、resourceTitle、language；无integrity；禁止额外属性；SHACL最大基数1。', '完整性信息存在结构缺口。' + ('V4允许单个或多个文档，1.0.0只能直接表达一个资源，不能传数组；不是每项强制多文件。' if multiple else '文档链接已有字段，完整性信息尚无对应字段。'), '业务库可预留完整性信息' + ('和多附件' if multiple else '') + '；不得直接往1.0.0对象添加integrity或改数组，等待官方结构映射。', schema + ':' + str(line) + '；' + COMMON + ':15—35'])
rows.sort(key=lambda r:r[0])

tests = []
resource = {'contentType':'application/pdf','url':'https://example.com/report.pdf'}
def run(label, schema, value, expected):
 errors = list(Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(value))
 ok = not errors
 assert ok == expected, (label, ok, expected)
 tests.append({'case':label,'value':value,'valid':ok,'evidence':'; '.join(e.message for e in errors) or 'JSON Schema通过'})
run('原有文件资源对象', common['$defs']['relatedResource'], resource, True)
run('文件资源增加integrity', common['$defs']['relatedResource'], {**resource,'integrity':'example-digest'}, False)
run('文件资源改数组', common['$defs']['relatedResource'], [resource], False)
run('化学体系填自由文本', pub['properties']['batteryChemistry'], ['Other chemistry'], False)
run('化学体系拼接不存在的other代码：仅JSON检查', pub['properties']['batteryChemistry'], ['https://repository.product-passport.ec.europa.eu/product/batteries/vocabs/battery-chemistry#other'], True)
assert not re.search(r'batchem:other\s+a\s+skos:Concept', (BASE/CHEM).read_text())
tests[-1]['evidence'] += '；但词表无other，违反SHACL词表成员约束（本次未执行SHACL引擎）。'
run('用manufacturingCity记录地点', pub['properties']['manufacturingPlace'], {'manufacturingCity':'Lingang','manufacturingCountry':'CHN'}, True)
run('擅自新增locality字段', pub['properties']['manufacturingPlace'], {'manufacturingCity':'Lingang','manufacturingCountry':'CHN','locality':'Lingang'}, False)
(OUT/'离线JSON校验.json').write_text(json.dumps(tests,ensure_ascii=False,indent=2))

zip_path = ROOT/'01_官方原文'/'DPP Registry – Semantic Data Artifacts.zip'
paths = [PUB,COMMON,CHEM,SHAPES,'product/batteries/1.0.0/vocabs/battery-vocabulary.ttl']
paths += ['product/batteries/1.0.0/' + group + '/' + name + ext for group,ext in [('schemas','.schema.json'),('shapes','-shapes.ttl')] for name in ['res1-batteries','res2-batteries']]
identities = []
with zipfile.ZipFile(zip_path) as z:
 for path in paths:
  same = z.read(path) == (BASE/path).read_bytes()
  assert same, path
  identities.append({'path':path,'identicalToOriginalZip':same})
provenance = {'checkedAt':'2026-11-24','guideTitle':'Digital Batteries Passport – data points by category','guideVersion':'4','guideDate':'2026-11-19','guideUrl':GUIDE,'resourcesUrl':RESOURCES,'baselineSemanticVersion':'1.0.0','baselineZip':str(zip_path),'baselineZipSha256':hashlib.sha256(zip_path.read_bytes()).hexdigest(),'baselineByteChecks':identities,'currentSemanticZipDownload':'TLS连接关闭，未取得现行ZIP；无法确认现行ZIP与基线逐字节一致。官网资源页仍标2026-10-30 / 99.4KB，未标示新的语义版本。','scope':'依据V4第4页变更说明，核对15个受影响的数据点；不是对全部71项的全量逐条一致性认证。','shaclExecution':'未执行SHACL引擎；关于词表和基数的结论来自原始SHACL规则读取。'}
(OUT/'来源与核验范围.json').write_text(json.dumps(provenance,ensure_ascii=False,indent=2))
(OUT/'对照数据.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))

wb = Workbook(); ws=wb.active;ws.title='变更项对照_15项'
ws.append(['指南序号','业务项目','V4页码','V4内容','1.0.0字段','1.0.0现状','差异判断','工程处理建议','语义原文定位'])
for row in rows: ws.append(row)

notes=wb.create_sheet('结论与边界')
notes.append(['事项','结论'])
for row in [
 ('版本识别','Futris部门群孔瑞霞2026-11-24 14:26:55所说官方4.0，指11月19日更新的分类数据点指南V4；不是语义模型4.0。'),
 ('核心结论','指南V4与既有语义1.0.0有差异；主要结构缺口为化学体系“其他+文字”、文件完整性信息，以及多文件的直接表达。'),
 ('核对范围','V4第4页列出的15个变更数据点：8、12、17—23、43、45、47—50；本表不代表其他56项已完成全量一致性复核。'),
 ('制造地点','Town改Locality是表述变化；输出仍使用manufacturingCity/manufacturingRegion/manufacturingCountry。'),
 ('适用日期','17—23、45共8项：V4明确2027-02-18实施时暂不填/展示及后续条件；不是新增JSON日期字段。'),
 ('完整性格式','V4提到integrities，但未在该指南指定哈希算法、值格式或JSON键名；不能自行规定官方要求SHA-256。'),
 ('文件数量','47—50写link(s)/document(s)，允许单个或多个文件；不表示必须上传多个文件。43措辞为document单数。'),
 ('接口实现','现有1.0.0仍可作为已发布工程基线；业务侧可预留扩展，官方视图输出不能擅自增加未知字段或数组。'),
 ('当前官网状态','资源页语义资源仍标10月30日、99.4KB；现行ZIP下载受TLS关闭影响，未做新旧ZIP字节对比，不能声称官网包内容绝对未变。'),
 ('离线核验','7个有针对性的JSON字段用例均符合预期；关键语义文件与本地原始官方ZIP逐字节一致；没有执行远端注册或SHACL引擎。'),
 ('指南定位','指南为业务实施解释；机器约束由对应版本JSON Schema/SHACL/词表给出。本文区分两种口径，存在缺口需官方补充映射。'),
 ('来源日期','官方资源页：V4更新2026-11-19；PDF封面同日，手稿完成2026-11-13，电子签署2026-11-20。'),
]: notes.append(row)
checks=wb.create_sheet('离线JSON校验');checks.append(['校验用例','输入示例','JSON结果','说明'])
for t in tests: checks.append([t['case'],json.dumps(t['value'],ensure_ascii=False),'通过' if t['valid'] else '拒绝',t['evidence']])
source=wb.create_sheet('来源证据');source.append(['资料','地址/位置','说明'])
source.append(['官方资源页',RESOURCES,'当前指南V4发布信息；语义资料仍标10月30日。'])
source.append(['官方指南V4',GUIDE,'第4页变更说明；第5—8、12—14页涉及项。'])
source.append(['语义1.0.0原包',str(zip_path),'SHA256 '+provenance['baselineZipSha256']])
source.append(['本次完整网页解析',str(OUT/'官方指南V4_完整解析.txt'),'网页工具解析全部1483行，覆盖18页；不是下载的原始PDF。'])
source.append(['群消息',str(OUT/'群消息来源.json'),'孔瑞霞，Futris部门群，2026-11-24 14:26:55。'])
for t in identities: source.append(['原包身份核对',t['path'],'与本地原始官方ZIP逐字节一致'])
widths = {'变更项对照_15项':[12,24,16,54,54,64,68,64,72], '结论与边界':[24,132], '离线JSON校验':[45,80,16,100], '来源证据':[28,125,90]}
for sheet in wb:
 sheet.freeze_panes='A2'; sheet.auto_filter.ref=sheet.dimensions
 for cell in sheet[1]:
  cell.fill=PatternFill('solid',fgColor='17365D');cell.font=Font(name='Microsoft YaHei',bold=True,color='FFFFFF');cell.alignment=Alignment(vertical='center',wrap_text=True)
 sheet.row_dimensions[1].height=32
 for i,width in enumerate(widths[sheet.title],1): sheet.column_dimensions[get_column_letter(i)].width=width
 for row in sheet.iter_rows(min_row=2):
  for cell in row:
   cell.font=Font(name='Microsoft YaHei',size=10);cell.alignment=Alignment(vertical='top',wrap_text=True)
   if cell.row%2==0:cell.fill=PatternFill('solid',fgColor='EDF3F8')
  sheet.row_dimensions[row[0].row].height=84 if sheet==ws else 64
 sheet.sheet_view.zoomScale=80
 sheet.sheet_properties.pageSetUpPr.fitToPage=True
 sheet.page_setup.orientation='landscape';sheet.page_setup.paperSize=sheet.PAPERSIZE_A3
 sheet.page_setup.fitToWidth=1;sheet.page_setup.fitToHeight=0
 sheet.print_title_rows='1:1'
filename=OUT/'官方指南V4_与语义模型1.0.0_变更项对照.xlsx'
wb.save(filename)
check=load_workbook(filename,read_only=True,data_only=True)
assert check.worksheets[0].max_row==16
assert len(rows)==15 and len(tests)==7
print(json.dumps({'file':str(filename),'rows':len(rows),'targetedJsonChecks':len(tests),'originalZipIdentityChecks':len(identities),'sheets':check.sheetnames},ensure_ascii=False))
