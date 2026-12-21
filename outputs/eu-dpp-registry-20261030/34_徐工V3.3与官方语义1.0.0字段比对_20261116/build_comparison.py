from pathlib import Path
from copy import deepcopy
from collections import Counter
import json
import re
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUT = Path(__file__).resolve().parent
BASE = OUT.parent / '03_语义资源'
SCHEMAS = {}
FILES = {}
for file in BASE.rglob('*.schema.json'):
    data = json.loads(file.read_text())
    if '$id' in data:
        SCHEMAS[data['$id']] = data
        FILES[data['$id']] = file


def merge(a, b):
    result = deepcopy(a)
    for k, v in b.items():
        if k == 'properties':
            result.setdefault(k, {}).update(deepcopy(v))
        elif k == 'required':
            result[k] = list(dict.fromkeys(result.get(k, []) + v))
        else:
            result[k] = deepcopy(v)
    return result


def expand(node, doc):
    result = {}
    if '$ref' in node:
        uri, _, pointer = node['$ref'].partition('#')
        target_doc = SCHEMAS[uri] if uri else doc
        target = target_doc
        for key in pointer.strip('/').split('/') if pointer else []:
            target = target[key.replace('~1', '/').replace('~0', '~')]
        result = expand(target, target_doc)
    for branch in node.get('allOf', []):
        result = merge(result, expand(branch, doc))
    result = merge(result, {k: v for k, v in node.items() if k not in ('$ref', 'allOf')})
    if 'properties' in result:
        result['properties'] = {k: expand(v, doc) for k, v in result['properties'].items()}
    if isinstance(result.get('items'), dict):
        result['items'] = expand(result['items'], doc)
    return result


def shape_type(node):
    t = node.get('type', 'object' if 'properties' in node else '未指定')
    return f"array<{shape_type(node['items'])}>" if t == 'array' and 'items' in node else t


def required_detail(node):
    parts = []
    if node.get('required'):
        parts.append('必填子项：' + ', '.join(node['required']))
    for alt in ('anyOf', 'oneOf'):
        if alt in node:
            parts.append(alt + '：' + ' / '.join('+'.join(x.get('required', [])) for x in node[alt]))
    if node.get('dependentRequired'):
        parts.append('依赖：' + json.dumps(node['dependentRequired'], ensure_ascii=False))
    if node.get('items'):
        inner = required_detail(node['items'])
        if inner:
            parts.append('数组元素：' + inner)
    return '；'.join(parts)


def build_inventory():
    inventory = []
    models = {}
    for kind in ('evb', 'ind', 'lmt'):
        for view in ('pub', 'res1', 'res2', 'res3'):
            path = BASE / f'product/batteries/subgroup/{kind}/1.0.0/schemas/{view}-{kind}.schema.json'
            data = json.loads(path.read_text())
            full = expand(data, data)
            models[(kind, view.upper())] = full
            for field, node in full.get('properties', {}).items():
                inventory.append({
                    'category': kind.upper(), 'view': view.upper(), 'path': '$.' + field,
                    'field': field, 'type': shape_type(node),
                    'schema_required': field in full.get('required', []),
                    'child_constraints': required_detail(node),
                    'source': str(path.relative_to(BASE)),
                    'subproperties': ', '.join(node.get('properties', {})),
                })
    (OUT / '官方顶层字段目录.json').write_text(json.dumps(inventory, ensure_ascii=False, indent=2))
    return inventory, models


def ttl_concepts():
    result = {}
    for rel, prefix in [('product/batteries/1.0.0/vocabs/battery-vocabulary.ttl', 'bat'),
                        ('core/1.0.0/vocabs/core-vocabulary.ttl', 'dpp')]:
        content = (BASE / rel).read_text()
        starts = list(re.finditer(r'^' + prefix + r':(\w+) a skos:Concept;', content, re.M))
        for i, match in enumerate(starts):
            block = content[match.start():starts[i+1].start() if i+1 < len(starts) else len(content)]
            def prop(name):
                found = re.search(r'skos:' + name + r' "((?:[^"\\]|\\.)*)"@en', block)
                return found.group(1) if found else ''
            result[match.group(1)] = {'scope': prop('scopeNote'), 'definition': prop('definition'),
                                     'label': prop('prefLabel'),
                                     'evidence': rel + ':' + str(content[:match.start()].count('\n')+1)}
    return result


def normalize_path(value):
    m = re.fullmatch(r'(PUB|RES1|RES2|RES3|Core)(?::\$\.|\.)(.+)', value)
    if not m:
        raise ValueError('不支持的路径写法：' + value)
    view, path = m.groups()
    return ('PUB' if view == 'Core' else view), path


def lookup(model, path):
    node = model
    for part in path.replace('[]', '').split('.'):
        if node.get('type') == 'array':
            node = node['items']
        node = node.get('properties', {}).get(part)
        if node is None:
            return None
    return node


def make_sheet(wb, title, headers, rows, widths):
    ws = wb.create_sheet(title)
    ws.append(headers)
    for row in rows:
        ws.append(row)
    ws.freeze_panes = 'C2'
    ws.auto_filter.ref = ws.dimensions
    ws.sheet_view.zoomScale = 85
    for i, width in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = width
    for cell in ws[1]:
        cell.fill = PatternFill('solid', fgColor='17365D')
        cell.font = Font(name='微软雅黑', color='FFFFFF', bold=True, size=11)
        cell.alignment = Alignment(vertical='center', wrap_text=True)
    ws.row_dimensions[1].height = 34
    for row in ws.iter_rows(min_row=2):
        max_lines = 1
        for cell in row:
            cell.font = Font(name='微软雅黑', size=10, color='243447')
            cell.alignment = Alignment(vertical='top', wrap_text=True)
            if cell.row % 2 == 0:
                cell.fill = PatternFill('solid', fgColor='F0F5FA')
            value = str(cell.value or '')
            width = ws.column_dimensions[cell.column_letter].width
            # Chinese text generally occupies twice the width of Latin text.
            units = sum(2 if ord(c) > 255 else 1 for c in value)
            lines = max(value.count('\n') + 1, int(units / max(width - 3, 5)) + 1)
            max_lines = max(max_lines, lines)
            if cell.value in ('部分对应', '存在候选，需补充或确认'):
                cell.fill = PatternFill('solid', fgColor='FFF0CC')
            elif cell.value in ('无直接对应', '无对应来源字段'):
                cell.fill = PatternFill('solid', fgColor='FCE3E3')
            elif cell.value in ('可对应', '有对应来源，需转换'):
                cell.fill = PatternFill('solid', fgColor='E0F0E1')
        ws.row_dimensions[row[0].row].height = min(375, max(34, max_lines * 15))
    ws.print_options.horizontalCentered = True
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = 'landscape'
    ws.page_setup.paperSize = ws.PAPERSIZE_A3
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.print_title_rows = '1:1'
    return ws


def build_workbook(inventory, models):
    sources = json.loads((OUT / '接口72字段提取.json').read_text())
    samples = json.loads((OUT / '示例字段路径与值.json').read_text())
    by_sample = {r['path'].rsplit('.', 1)[-1]: r for r in samples}
    mappings = []
    for name in ('mapping_01_24.json', 'mapping_25_50.json', 'mapping_51_72.json'):
        mappings.extend(json.loads((OUT / name).read_text()))
    mappings.sort(key=lambda x: x['no'])
    assert [r['no'] for r in mappings] == list(range(1, 73))
    concepts = ttl_concepts()
    reverse = {}
    result_rows = []
    path_checks = []
    combined = []
    for src, row in zip(sources, mappings):
        assert src['no'] == row['no']
        row = deepcopy(row)
        row['conversion'] = row['conversion'].replace('单体电池', '具体电池实例').replace('单体参考条件', '具体电池实例参考条件')
        canonical = []
        applicability = []
        for original in row['official_paths']:
            view, path = normalize_path(original)
            canonical.append(view + ':$.' + path)
            valid_categories = []
            for kind in ('evb', 'ind', 'lmt'):
                node = lookup(models[(kind, view)], path)
                if node is not None:
                    root = path.split('.')[0].replace('[]', '')
                    required = root in models[(kind, view)].get('required', [])
                    valid_categories.append(kind.upper() + ('：顶层Schema必填' if required else '：非顶层无条件必填'))
            assert valid_categories, original
            path_checks.append({'source_no': row['no'], 'path': original, 'valid_categories': valid_categories})
            applicability.append(view + ':$.' + path + '\n' + '；'.join(valid_categories))
            root = path.split('.')[0].replace('[]', '')
            reverse.setdefault((view, root), []).append((src, row))
        sample = by_sample.get(src['name'])
        sample_value = json.dumps(sample['example'], ensure_ascii=False) if sample else '示例未出现'
        if isinstance(row['evidence'], list):
            row['evidence'] = '\n'.join(row['evidence'])
        result_rows.append([
            src['no'], src['chinese_name'], src['name'], src['page'], src['type'], src['length'],
            src['description'], sample['path'] if sample else '字段清单有定义，JSON示例未给出位置',
            sample_value, row['assessment'], '\n'.join(canonical) or '当前官方1.0.0无直接对应属性',
            row['official_type'], '\n\n'.join(applicability) or '—', row['conversion'], row['evidence']])
        combined.append({**src, **row, 'official_paths': canonical,
                         'sample_path': sample['path'] if sample else None,
                         'sample_value': sample['example'] if sample else None})
    counts = Counter(r['assessment'] for r in mappings)
    unmatched_source = [r['name'] for r in sources if r['name'] not in by_sample]
    wb = Workbook()
    wb.remove(wb.active)
    notes = [
        ['总体结论', '72项中，19项有明确语义对应（仍需结构/类型转换），34项部分对应、须补充或确认；19项当前官方1.0.0无直接对应。该推送接口可作为数据来源，不能原样作为官方1.0.0护照。'],
        ['接口文档', 'Battery Passport System Data Push Interface Specification V3.3.pdf；146页；字段清单第5–15页；JSON示例第15–65页；本次未修改原PDF。'],
        ['对照依据', '本地03_语义资源中的官方Core、Batteries、EVB/IND/LMT子组1.0.0 JSON Schema、TTL词表及SHACL；未以工程化表或自建Apifox Schema替代官方定义。'],
        ['可对应', '有明确的官方概念；接收系统仍需按规则更名、嵌套、拆单位、映射URI或转换语言文本。“可对应”不表示原值可直接提交。'],
        ['部分对应', '存在候选官方字段，但来源的含义、范围、测试阶段、单位或内容不全，必须补充数据或核实；不能只按字段名进行自动映射。'],
        ['无直接对应', '当前官方1.0.0没有对应独立属性，或所表达指标与现有官方字段不相同。保留原始数据/平台扩展；不代表该业务信息永远不需要。'],
        ['双向核对', '72字段对照逐项从接口查官方；官方字段反查覆盖EVB/IND/LMT四种视图的全部顶层属性（含继承Core），说明是否有来源候选。顶层有候选不代表内部子项已完整，需同时查看嵌套约束与主要缺口。'],
        ['必填口径', 'Schema必填按allOf继承后的required统计；嵌套required、anyOf、dependentRequired另列。TTL的电池类别、可充电、循环应用、BMS、投入使用等适用条件另行核对。Schema非required不代表业务可省略，Schema通过不等于语义完整。'],
        ['视图', 'PUB=公开；RES1=具有合法利益的人员、公告机构、成员国主管部门和欧盟委员会；RES2=公告机构、主管部门和欧盟委员会；RES3=对具体电池具有合法利益的人员。接收后应按官方视图分别授权。'],
        ['电池类别', '本次同时核对EVB、IND和LMT。须确认实际电池用途后选择子组，不能仅按车辆厂名称决定；capacityExhaustionThreshold只适用于EVB。'],
        ['示例覆盖问题', f'清单72字段，JSON示例只出现51个业务叶字段，21个未出现。未出现不等于可选；第15页55项原值/17项null统计也不能替代逐字段必填与传输位置定义。缺例字段：{", ".join(unmatched_source)}'],
        ['PDF示例恢复', '为提取路径，将PDF的排版换行及页脚去掉，使用第15页起始花括号，并补齐示例末尾2个右花括号后解析。恢复副本只用于识别字段路径和示例值，不代表原文示例可直接执行或通过官方校验；原PDF保持原样。'],
        ['数值处理', '所有带单位/±/测试条件的字符串先核实物理量和声明值；禁止单纯正则取首个数字后直接映射。保留原始值及测试条件，官方单位按SHACL受控URI转换。'],
        ['动态与初始值', '具体电池实例状态参数需要对应其状态与测量口径；统一90%SOH耐久试验结果不能自动作为所有在役电池的当前值。初始/设计值只有满足相应口径时才可初始化。'],
        ['建议对接链路', '接收V3.3原始数据 → 原值存储与接口校验 → 官方字段转换与资料补齐 → 按PUB/RES1/RES2/RES3组织 → JSON Schema、SHACL及业务适用性校验。此报告未调用或验证欧盟线上注册接口。'],
    ]
    make_sheet(wb, '结论与口径', ['事项', '说明'], notes, [25, 132])
    make_sheet(wb, '72字段对照',
               ['接口序号', '接口中文名称', '接口字段名', 'PDF清单页', '接口类型', '接口长度', '接口原文说明',
                'JSON示例路径', 'JSON示例值', '对应结论', '官方字段路径', '官方数据类型', '分类及顶层Schema必填', '转换及补充要求', '官方证据位置'],
               result_rows, [9, 25, 34, 12, 17, 11, 44, 54, 44, 16, 57, 49, 58, 100, 85])
    inv_rows = []
    missing_required = []
    for item in inventory:
        related = reverse.get((item['view'], item['field']), [])
        # Filter candidates by whether the candidate path exists in this category.
        related = [(s, m) for s, m in related if any(
            normalize_path(p)[0] == item['view'] and
            normalize_path(p)[1].split('.')[0].replace('[]', '') == item['field'] and
            lookup(models[(item['category'].lower(), item['view'])], normalize_path(p)[1]) is not None
            for p in m['official_paths'])]
        if not related:
            coverage = '无对应来源字段'
        elif any(m['assessment'] == '部分对应' for s, m in related):
            coverage = '存在候选，需补充或确认'
        else:
            coverage = '有对应来源，需转换'
        concept = concepts.get(item['field'], {})
        line = [item['category'], item['view'], item['path'], '是' if item['schema_required'] else '否（另看适用条件）',
                item['type'], coverage, '\n'.join(f"{s['no']} {s['name']}" for s, m in related) or '无',
                item['child_constraints'], item['subproperties'], concept.get('scope', ''),
                concept.get('definition', ''), item['source'] + '\n' + concept.get('evidence', '')]
        inv_rows.append(line)
        if item['schema_required'] and not related:
            missing_required.append({'category': item['category'], 'view': item['view'], 'field': item['field']})
    make_sheet(wb, '官方字段反查',
               ['电池分类', '披露视图', '官方顶层路径', '顶层Schema必填', '展开类型', '来源覆盖判断', '接口候选字段',
                '嵌套约束', '对象直接子字段', 'TTL适用条件原文', 'TTL定义原文', '官方文件位置'],
               inv_rows, [12, 12, 50, 24, 27, 27, 49, 85, 65, 105, 100, 85])
    issues = [
        ['核心标识', 'Core六项', '72项没有digitalProductPassportId、uniqueProductIdentifier、granularity、dppStatus、lastUpdate、contentSpecificationIds。', '由护照平台生成/管理；batteryBarcode仅可提供序列号，不能直接替代UPI或护照ID。', 'Core；PUB继承'],
        ['负责主体', 'registrantIdentity', 'responsibleEconomicOperatorId描述为海关编号，示例15又像内部ID；不等于负责主体身份名称。', '另提供真实注册/负责主体身份内容，并将内部ID/EORI独立保留。', 'PUB'],
        ['容量量纲', 'ratedCapacity → batteryCapacity / ratedCapacity', '示例75MWh为能量，官方Ah/mAh为电荷量。', '补充真实Ah容量，不从75MWh直接截数或无依据折算；区分公开设计口径和具体电池实例数据。', 'PUB / RES3'],
        ['制造地点', 'manufacturingPlace', '只有地址字符串，没有独立国家代码及结构化城市/地区。', '补真实三位国家代码，城市/地区至少一项，准确区分生产地与通讯地址。', 'PUB'],
        ['电压条件', 'minimalVoltage / nominalVoltage / maximumVoltage', '仅给电压和25℃测试点，缺三者各自必填的温度范围valueRange。', '补确实适用的范围；不把静置温度范围或单点条件擅自当工作范围。', 'PUB'],
        ['静置温度试验', 'notInUseTemperatureRangeTest', '有上下温度值，缺非使用温度范围的参考测试说明。', '补实际测试标准/方法/条件的多语言说明；不能借用循环寿命试验条件。', 'PUB'],
        ['循环寿命', 'expectedLifetimeCycles / expectedLifetimeCyclesRest', 'expectedLifetime把循环/日历寿命合并，示例只有10years。', '补参考条件下的循环次数；年数不能推导循环数。', 'PUB / RES3'],
        ['状态数据', 'powerCapability / internalResistance / stateOfCertifiedEnergy', '接口未单列这些当前官方EV RES3 Schema必填状态字段。', '从BMS/试验或其他可信来源获取适用数据；初始功率、电芯/包初始内阻不能直接替代，SOCE需独立来源。', 'RES3；分类按反查表'],
        ['投入使用后的记录', '充放电次数、负面事件、环境直方图、SOC直方图', '接口72项没有对应字段。JSON非无条件必填，TTL规定开始使用后适用。', '由运行数据/BMS或运营记录补充；不以Schema可缺省作为长期无需采集的依据。', 'RES3'],
        ['废电池信息', 'wasteBatteryPreventionManagementInfo十个子项', '只有3个泛化手册URL、标签释义和物质影响候选，缺子项完整内容证明。', '逐项补用户职责、分类/接收点、再使用/改用准备设施、处理设施、安全说明、符号含义、环境健康安全影响等真实多语言内容。', 'PUB'],
        ['资源元数据', 'euDeclarationOfConformity / RES1三资源 / complianceTestReportResults', '接口多为URL，未给实际contentType；试验大纲不等于测试结果。', '包装真实url+contentType，按内容核对完整性；resourceTitle/language可选；不额外塞业务键。', 'PUB / RES1 / RES2'],
        ['详细成分与有害物质', 'detailedComposition / hazardousSubstances', '元素>1%清单或附件URL、SVHC超规格对象数组均与官方要求范围/结构不同。', '补正极、负极、电解液材料文本；明确有害物质对象结构及筛选范围后转换字符串数组。', 'RES1 / PUB'],
        ['往返效率命名冲突', 'remainingRoundTripEfficiency', '接口中文是效率衰减，官方同名字段表示剩余效率且EV不适用。', '按实际衰减含义候选映射roundTripEnergyEfficiencyFade；确认测试阶段及比例口径。', 'RES3'],
        ['半寿命效率', 'roundTripEfficiencyAt50Percent', '定义为半循环寿命，示例却标@BOL。', '补真实半寿命试验值；50%是循环寿命比例，不是50次循环或50%SOC。', 'PUB'],
        ['初始功率', 'originalPowerCapability', '中文写10秒能量且提20%/80%多SOC值，官方只容纳一个W功率值。', '确认物理量和正式声明口径；不能任意选SOC、取均值或把能量原值当功率。', 'PUB'],
        ['再生与可再生', 'renewableContentShare', '接口中文指“再生料比例”，可能是recycled；官方指renewable。', '先核实指标定义；不得把回收金属比例求和或仅按同名映射。', 'PUB'],
        ['质保单位', 'warrantyPeriod → commercialWarrantyPeriod', '接口质保年限，官方整数月份。', '确认10表示10年且为商业日历保修时才填120个月。', 'PUB'],
        ['未建模数据', '19项无直接对应', '包含碳足迹相关8项、尽调相关3项、镍钴锂铅回收比例4项，以及运营商ID、DoC编号、试验大纲、功率能量比4项。', '保留原值或平台扩展；不自行构造官方属性。以未来正式语义版本再评估。', '当前1.0.0边界'],
        ['接口契约缺项', '21个清单字段未给JSON位置', '示例未覆盖21字段；hazardousSubstances对象内部键及逐字段必填/空值规则未定义。', '对接前补齐完整请求JSON路径、对象结构、必填性、null/空串语义、单位与样例。', '接口V3.3'],
    ]
    make_sheet(wb, '主要缺口与待确认', ['问题类别', '涉及字段', '现状', '补齐或处理要求', '范围'], issues, [24, 67, 92, 106, 32])
    filename = OUT / '徐工V3.3接口与官方语义1.0.0_72字段对应与缺口.xlsx'
    wb.save(filename)
    reopened = load_workbook(filename, read_only=True)
    assert reopened['72字段对照'].max_row == 73
    assert len(reopened.sheetnames) == 4
    reopened.close()
    (OUT / '72字段完整对应.json').write_text(json.dumps(combined, ensure_ascii=False, indent=2))
    summary = {'source_fields': 72, 'assessment_counts': dict(counts), 'sample_fields': len(samples),
               'source_fields_absent_from_sample': unmatched_source, 'official_inventory_rows': len(inventory),
               'official_path_checks': path_checks, 'unmapped_schema_required_top_level': missing_required,
               'workbook': str(filename), 'workbook_roundtrip': 'passed',
               'note': '只读分析原文件；未调用欧盟线上接口；未生成数据转换程序或完整护照。'}
    (OUT / '最终核对结果.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2))
    print('已保存', filename)
    print('分类统计', dict(counts), '示例', len(samples), '官方路径检查', len(path_checks), '未映射的顶层Schema必填', len(missing_required))
    print('EV未映射顶层必填', [r for r in missing_required if r['category']=='EVB'])


if __name__ == '__main__':
    inventory, models = build_inventory()
    print('官方顶层字段数（按分类、视图分别计数）：', dict(Counter((r['category'], r['view']) for r in inventory)))
    build_workbook(inventory, models)
