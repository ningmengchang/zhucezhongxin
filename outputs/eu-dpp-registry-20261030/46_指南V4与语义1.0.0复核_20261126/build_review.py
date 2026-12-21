from pathlib import Path
import json
import os
import zipfile
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from jsonschema import Draft202012Validator, FormatChecker

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
BASE = ROOT / '03_语义资源'
GUIDE = 'https://single-market-economy.ec.europa.eu/document/download/cd1e5e6c-4a4a-4b99-995a-49eb6916187e_en'
PUB = 'product/batteries/1.0.0/schemas/pub-batteries.schema.json'
COMMON = 'core/1.0.0/schemas/common.schema.json'
RES3 = 'product/batteries/1.0.0/schemas/res3-batteries.schema.json'

rows = json.loads((ROOT / '45_官方指南V4与语义1.0.0比对_20261124/对照数据.json').read_text())
assert {r[0] for r in rows} == {8, 12, 17, 18, 19, 20, 21, 22, 23, 43, 45, 47, 48, 49, 50}
for r in rows:
    if r[0] in (17, 18, 19, 20, 21, 22, 23, 45):
        r[6] = '适用时间澄清；1.0.0未提供对应独立字段，属于暂不填/展示项目，不能据此声称技术包新增或删除字段。'
        r[7] = '按指南列明的适用日期管理业务需求；不将这些项目增设为2027-02-18首批必填。后续结合适用法规和官方技术资源更新处理。'
    elif r[0] == 12:
        r[7] = '业务系统可预留“其他说明”，与官方输出分开管理。现行1.0.0输出仍按已发布词表；其他化学体系的官方表达需取得澄清或新版结构。'
    elif r[0] in (43, 47, 48, 49, 50):
        r[7] = '业务系统可预留完整性信息' + ('和多附件' if r[0] != 43 else '') + '。官方1.0.0输出暂不能直接新增integrity或改数组；等待官方给出兼容结构。指南未规定算法、编码或JSON键名。'

extra = [
    ['版本关系', '封面及第3—4页', '业务指南V4与语义模型1.0.0采用独立版本；指南V4不等于语义4.0。', '已下载的官网现行语义ZIP与2026-10-30基线包逐字节一致。', '未观察到此次指南发布同步改变语义包；不代表未来资源不会再更新。', '官网现行文件核验.json'],
    ['业务项数与字段数', '第5—18页，第1—71项', '指南列71个业务数据点；语义还包含通用技术元数据。', 'Core额外定义digitalProductPassportId、granularity、dppStatus、lastUpdate、contentSpecificationIds并列为必填；UPI对应指南第1项。', '工程化模型不能只按71个业务条目逐行照搬；需要保留Core技术字段。', 'core/1.0.0/schemas/core.schema.json:8；required:43'],
    ['充放电循环次数', '第17页，第68项', '指南将充放电循环次数合为一个业务项，并概括为number。', 'numberOfChargingCycles、numberOfDischargingCycles分别为非负整数数组；没有多元素时间轴或按日历史定义。', '按官方数组类型对接；单元素累计值可作为本系统接口约定，不能说是官方规定maxItems=1。', RES3 + ':28、38'],
    ['SOC及环境直方图', '第17—18页，第70—71项', '指南已明确使用histogram，语义进一步规定工程结构。', 'SOC为histogram数组；common.histogram包含binRangeUnit、binValueUnit、bin，以及lowerBound/upperBound/binValue。', '分别处理横轴范围单位和分箱值单位；SOC横轴为百分比，不代表柱值必然也是百分比。', RES3 + ':54、88；' + COMMON + ':99'],
    ['开始使用后的条件校验', '第17—18页，第68—71项', '指南说明电池开始使用即适用。', 'res3-batteries的required仅batteryStatus；循环/事件/环境/SOC非无条件required，SHACL对应minCount为0。', '需应用层结合是否开始使用等状态补充业务校验；不能将Schema通过当成业务适用条件全部满足。', RES3 + ':100；product/batteries/1.0.0/shapes/res3-batteries-shapes.ttl:79、120'],
    ['工业电池的条件适用', '第14—17页，第51—66项', '工业电池有可充电、固定式储能且配BMS等不同适用条件。', 'res3-ind定义相关字段，但未根据这些业务条件提供对应的if/then必填逻辑。', '在业务层建立电池子类型与适用条件规则；不能将所有IND相关字段一律必填或一律可选。', 'product/batteries/subgroup/ind/1.0.0/schemas/res3-ind.schema.json:9'],
    ['动态不等于持续遥测', '第18页，备注A', '第51—60项动态维度是电池状态改变（如再用途、再制造）时参数可能需要更新。', '与语义词汇中的动态说明一致，没有在此定义全部字段的固定刷新频率。', '区分状态变化更新与持续BMS遥测；本指南不能作为“全部实时刷新”的依据。', 'product/batteries/1.0.0/vocabs/battery-vocabulary.ttl:827'],
    ['LMT where possible措辞', '第16—17页，第63—66项', '名称含where possible，但LMT列同时明确Mandatory。', 'res3-lmt的required包含remainingPowerCapability、remainingRoundTripEfficiency、selfDischargingRateSet、ohmicResistance。', '按现行技术文件保留必填校验；不能仅凭where possible就认定技术接口允许省略。确有无法取得的情况应请求官方澄清。', 'product/batteries/subgroup/lmt/1.0.0/schemas/res3-lmt.schema.json:123'],
    ['披露权限', '第12—18页，第43、47—71项', '43公开，47—49受限于合法利益相关方/NB/成员国主管机关/欧委会，50进一步受限，51—71为个体电池RES3信息。', '对应PUB、RES1、RES2、RES3文件组织；本次核对所涉及字段的权限分组一致。', '沿用各组访问控制，不能因准备扫码展示就把RES3改为公开。未对全部71项作独立逐项认证。', 'product/batteries/1.0.0/schemas/res1-batteries.schema.json:4；res2-batteries.schema.json:4；' + RES3 + ':4'],
]

pub = json.loads((BASE / PUB).read_text())
common = json.loads((BASE / COMMON).read_text())
res3 = json.loads((BASE / RES3).read_text())
tests = []
def check(name, schema, value, expected):
    errors = list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(value))
    valid = not errors
    assert valid == expected, name
    tests.append([name, json.dumps(value, ensure_ascii=False), '通过' if valid else '不通过', '符合预期', '; '.join(e.message for e in errors) or 'JSON Schema通过'])

resource = {'url': 'https://example.com/report.pdf', 'contentType': 'application/pdf'}
check('现行单文件对象', common['$defs']['relatedResource'], resource, True)
check('单文件对象直接新增integrity', common['$defs']['relatedResource'], {**resource, 'integrity': 'example-integrity-value'}, False)
check('单文件对象直接替换为数组', common['$defs']['relatedResource'], [resource], False)
check('化学体系直接填写自由文本', pub['properties']['batteryChemistry'], ['Other chemistry'], False)
check('伪造other URI仅检查JSON正则', pub['properties']['batteryChemistry'], ['https://repository.product-passport.ec.europa.eu/product/batteries/vocabs/battery-chemistry#other'], True)
tests[-1][4] += '；但官方词表无other，按原始SHACL成员规则不满足语义约束（未运行SHACL引擎）。'
check('用现有City字段记录具体地点', pub['properties']['manufacturingPlace'], {'manufacturingCity': 'Lingang', 'manufacturingCountry': 'CHN'}, True)
check('制造地点直接新增locality键', pub['properties']['manufacturingPlace'], {'manufacturingCity': 'Lingang', 'manufacturingCountry': 'CHN', 'locality': 'Lingang'}, False)
check('循环次数使用非负整数数组', res3['properties']['numberOfChargingCycles'], [120], True)
check('循环次数使用单个整数', res3['properties']['numberOfChargingCycles'], 120, False)

checks = []
paths = [PUB, COMMON, RES3, 'core/1.0.0/schemas/core.schema.json', 'product/batteries/1.0.0/vocabs/battery-chemistry.ttl', 'product/batteries/1.0.0/vocabs/battery-vocabulary.ttl', 'product/batteries/1.0.0/shapes/pub-batteries-shapes.ttl', 'product/batteries/1.0.0/schemas/res1-batteries.schema.json', 'product/batteries/1.0.0/schemas/res2-batteries.schema.json', 'product/batteries/subgroup/ind/1.0.0/schemas/res3-ind.schema.json', 'product/batteries/subgroup/lmt/1.0.0/schemas/res3-lmt.schema.json', 'product/batteries/1.0.0/shapes/res3-batteries-shapes.ttl']
with zipfile.ZipFile(ROOT / '01_官方原文/DPP Registry – Semantic Data Artifacts.zip') as z:
    for path in paths:
        entry = [n for n in z.namelist() if n.endswith(path)]
        assert len(entry) == 1
        same = z.read(entry[0]) == (BASE / path).read_bytes()
        assert same, path
        checks.append({'path': path, 'sameAsOriginalZip': same})

sources = json.loads((OUT / '来源记录.json').read_text())
live = json.loads((OUT / '官网现行文件核验.json').read_text())
summary = [
    ['核对日期', '2026-11-26'],
    ['用户提供文件', sources['fileName'] + '；钉钉发送时间2026-11-26 08:42:41'],
    ['指南版本', 'Version 4 – 19 November 2026；18页；官网文件与用户PDF逐字节一致'],
    ['语义基线', '官方Semantic Data Artifacts 1.0.0，发布于2026-10-30；现行官网ZIP与本地基线逐字节一致'],
    ['版本结论', '指南V4是业务说明版本；语义1.0.0是技术资源版本，二者不能按版本号互相替代。'],
    ['核对范围', '完整覆盖V4第4页声明的15个受影响数据点；补充9类工程化解释。不是全部71项的全量逐条一致性认证。'],
    ['主要结构缺口', 'batteryChemistry缺少其他说明；5个附件字段缺少integrity；其中47—50的4个字段不能直接表达多个附件。'],
    ['名称口径变化', '制造地点Town→Locality；现行官方JSON仍使用manufacturingCity等原键名。'],
    ['日期澄清', '17—23及45共8项明确暂不填/展示等适用日期，不是manufacturingDate格式改变。'],
    ['开发建议', '业务层预留新表达及条件规则；官方输出仍匹配现行1.0.0，对尚无兼容表达的项目保留澄清事项。'],
    ['指南定位', '该指南用于解释与准备实施，本身不新增法规义务；涉及实际适用日期时结合适用法规和后续法案。'],
    ['验证边界', '运行9个离线JSON边界用例；SHACL规则只读核对，未运行SHACL引擎；未向注册中心提交或验证服务端行为。'],
]

wb = Workbook()
wb.remove(wb.active)
def sheet(name, headers, data, widths):
    ws = wb.create_sheet(name)
    ws.append(headers)
    for row in data:
        ws.append(row)
    ws.freeze_panes = 'A2'
    ws.auto_filter.ref = ws.dimensions
    for cell in ws[1]:
        cell.fill = PatternFill('solid', fgColor='17365D')
        cell.font = Font(name='微软雅黑', bold=True, color='FFFFFF', size=11)
        cell.alignment = Alignment(vertical='center', wrap_text=True)
    ws.row_dimensions[1].height = 32
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.font = Font(name='微软雅黑', size=10)
            cell.alignment = Alignment(vertical='top', wrap_text=True)
            if cell.row % 2 == 0:
                cell.fill = PatternFill('solid', fgColor='EEF3F8')
        ws.row_dimensions[row[0].row].height = 90 if len(headers) >= 5 else 55
    for i, width in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = width
    ws.sheet_view.zoomScale = 85
    ws.print_options.horizontalCentered = True
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = 'landscape'
    ws.page_setup.paperSize = ws.PAPERSIZE_A3
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    return ws

sheet('版本与结论', ['项目', '核对结论'], summary, [27, 115])
ws = sheet('V4的15项变更对照', ['指南编号', '数据项', '指南PDF页码', '指南V4说明', '语义1.0.0字段', '语义1.0.0现状', '差异判断', '系统处理建议', '语义文件证据'], rows, [11, 24, 16, 47, 43, 49, 49, 59, 63])
page_map = {8: 5, 12: 6, 17: 7, 18: 7, 19: 7, 20: 8, 21: 8, 22: 8, 23: 8, 43: 12, 45: 12, 47: 12, 48: 13, 49: 13, 50: 13}
for row in ws.iter_rows(min_row=2):
    row[2].hyperlink = GUIDE + '#page=' + str(page_map[row[0].value])
sheet('工程化补充核对', ['核对事项', '指南证据', '指南含义', '语义1.0.0现状', '业务与系统处理', '语义文件证据'], extra, [27, 26, 65, 72, 70, 75])
sheet('JSON边界验证', ['验证项目', '输入示例', 'JSON结果', '断言', '结果说明'], tests, [42, 95, 16, 16, 95])
source_rows = [[k, str(v)] for k, v in sources.items()]
source_rows += [['官方指南下载', GUIDE], ['语义文件根目录', str(BASE)], ['官网现行包校验', json.dumps(live, ensure_ascii=False)], ['基线文件原包核对', json.dumps(checks, ensure_ascii=False)], ['范围', summary[5][1]], ['页码说明', '均为PDF阅读器第几页；指南编号指表格数据项编号。']]
sheet('来源与范围', ['项目', '证据'], source_rows, [30, 130])

filename = OUT / '指南V4与语义模型1.0.0_重点差异核对_20261126.xlsx'
wb.save(filename)
readback = load_workbook(filename, read_only=True)
assert readback['V4的15项变更对照'].max_row == 16
assert readback['工程化补充核对'].max_row == len(extra) + 1
assert readback['JSON边界验证'].max_row == len(tests) + 1
assert {r[0] for r in readback['V4的15项变更对照'].iter_rows(min_row=2, values_only=True)} == {r[0] for r in rows}
result = {'workbook': filename.name, 'sheets': readback.sheetnames, 'v4ChangedItemsChecked': len(rows), 'engineeringNotes': len(extra), 'jsonBoundaryCases': len(tests), 'jsonAssertionsPassed': True, 'baselineFilesChecked': checks, 'scope': summary[5][1], 'shaclEngineExecuted': False, 'liveRegistryValidationExecuted': False}
(OUT / '差异与核验结果.json').write_text(json.dumps({'summary': result, 'changedItems': rows, 'engineeringNotes': extra, 'tests': tests}, ensure_ascii=False, indent=2))
for f in OUT.iterdir():
    os.chown(f, 1000, 1000)
print(json.dumps(result, ensure_ascii=False, indent=2))
