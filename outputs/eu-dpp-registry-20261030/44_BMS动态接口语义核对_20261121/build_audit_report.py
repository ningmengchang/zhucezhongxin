from pathlib import Path
import json
import hashlib
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent / '03_语义资源'

FINDINGS = [
    ['F01', '需明确接口边界', '范围说明', '完整RES3字段覆盖',
     '当前BMS接口没有ratedCapacity、capacityFade、powerCapability、powerFade、internalResistance、internalResistanceIncrease、expectedLifetimeCyclesRest、expectedLifetimeYears；也无batteryStatus及两项往返能效字段。',
     '可以定位为健康状态及使用数据采集子集；若要由本接口覆盖全部RES3则不足。缺失字段不必每次由BMS推送，但最终护照应有其他维护来源。',
     '列出本接口覆盖范围、其他接口/模块的维护责任及最终护照组装校验位置。',
     'res3-evb.schema.json required；res3-lmt.schema.json required；res3-batteries.schema.json required'],
    ['F02', '高', '入站与完整护照约束差异', 'LMT四项可取得时省略',
     '文档允许remainingPowerCapability、remainingRoundTripEfficiency、selfDischargingRateSet、ohmicResistance确实不可取得时省略；官方LMT JSON required及SHACL minCount 1仍要求它们。',
     '业务词表存在where possible措辞，但当前1.0.0机器约束未给出同等缺省豁免。API接收成功不等于完整护照能通过官方校验。',
     '采集可暂缺与最终发布校验分开；明确数据补齐或适用性确认机制，不编造0值，不承诺缺省即可通过模型。',
     'product/batteries/subgroup/lmt/1.0.0/schemas/res3-lmt.schema.json:123；shapes/res3-lmt-shapes.ttl:159/174/189/216'],
    ['F03', '高', '语义校验待落实', '单位URI、词表及类别适用性',
     '所有unit均仅检查URI前缀和字符格式；静态Schema也不检查systemSn归属类别。离线反例remainingCapacity.unit=#watt可通过本接口Schema；EV记录可携带remainingCapacity。',
     '官方通用JSON Schema本身也只检查单位URI形式，但SHACL限定具体单位及类别禁用字段。不能只依赖通用格式检查宣称语义通过。',
     '按字段配置允许单位/词表；服务端按systemSn关联的类别及工业场景执行适用性检查，或在最终组装后进行相应SHACL校验。',
     'res3-lmt-shapes.ttl:141—154；res3-evb-shapes.ttl:149—176'],
    ['F04', '中', '与官方JSON约束明确差异', 'stateOfChargeHistogram.items',
     '本接口没有官方SOC items的unevaluatedProperties:false。给SOC直方图对象加unrecognisedField，接口Schema通过，官方对应字段Schema拒绝。',
     '已提供字段的子结构约束仍有漏项，不能说与官方字段约束完全等价。',
     '在兼容的Schema版本中补齐SOC直方图对象的额外属性限制；若使用OAS3.0，按其支持方式表达。',
     'product/batteries/1.0.0/schemas/res3-batteries.schema.json /properties/stateOfChargeHistogram/items'],
    ['F05', '高', 'OpenAPI规范兼容性', 'openapi=3.0.1与新版Schema关键词混用',
     '文档声明OpenAPI 3.0.1，却使用propertyNames及unevaluatedProperties；这些不属于OAS3.0.1支持的Schema关键词。',
     '文档能够在浏览器展示并不证明导入器、代码生成器或实际校验器会执行这些约束；可能拒绝或忽略，具体行为依赖工具。',
     '统一OpenAPI与JSON Schema版本，或保留3.0.1并重写相应约束；确认实际使用的校验器和工具支持。',
     '接口OpenAPI.json /openapi；OAS3.0.1 §4.7.24.1 https://spec.openapis.org/oas/v3.0.1.html#schema-object'],
    ['F06', '中', '语义校验待落实', 'negativeEvents多语言值类型',
     'negativeEvents只限制对象属性名形式和至少一个属性，没有约束每种语言对应的值必须为字符串。{"en-GB":123}可通过接口Schema。',
     '这一宽松点在官方common.multiLanguage JSON Schema中也存在；官方SHACL的rdf:langString更严格，不应误称仅接口与官方JSON结构不同。',
     '为采集接口明确语言值为string，并在语义层执行语言文本约束。',
     'core/1.0.0/schemas/common.schema.json $defs.multiLanguage；res3-batteries-shapes.ttl negativeEvents'],
    ['F07', '需明确接口边界', '增量接收与发布校验', 'BmsRecord.required只有systemSn',
     '文档明确只强制传输字段存在。只提供systemSn、不含任何BMS指标的记录可通过文档Schema。',
     '可作为增量/分批采集设计，但需要说明缺省字段是否保留原值、是否清空，以及何处执行完整性校验；本次未验证真实服务端行为。',
     '明确更新与覆盖规则，在护照组装/发布时按类别验证完整快照，而非强制每条增量消息都携带全部护照字段。',
     '接口OpenAPI.json /components/schemas/BmsRecord/required；API info.description'],
    ['F08', '中', '业务含义表述偏窄', 'negativeEvents中文含义',
     '接口将negativeEvents称为事故信息及多语言事故描述；官方词表定义为Negative events, such as accidents。',
     '事故是负面事件的示例，不应将该字段收集范围仅限为事故。',
     '中文统一为负面事件（如事故），保留多语言文本表达。',
     'product/batteries/1.0.0/vocabs/battery-vocabulary.ttl:1083'],
]

FIELD_INFO = {
    'stateOfCertifiedEnergy': ('EVB', 'unitValue对象', '%', '示例及字段结构通过；SOCE单位应由语义层限定'),
    'remainingCapacity': ('LMT；IND仅配备BMS的固定式储能场景', 'unitValue对象', 'Ah/mAh', '示例及字段结构通过；不能使用功率或能量单位替代容量'),
    'remainingPowerCapability': ('LMT；IND仅配备BMS的固定式储能场景', 'unitValue对象', 'W', '示例结构通过；LMT可取得时缺省与官方required有差异'),
    'remainingRoundTripEfficiency': ('LMT；IND仅配备BMS的固定式储能场景', 'unitValue对象', '%', '示例结构通过；LMT可取得时缺省与官方required有差异'),
    'selfDischargingRateSet': ('LMT；IND仅配备BMS的固定式储能场景', 'selfDischargingRate数组＋recordedTime', '%；date-time', '示例结构通过；文档已说明年度下降百分比与带时区时间'),
    'ohmicResistance': ('LMT；IND仅配备BMS的固定式储能场景', 'unitValue对象', 'Ω', '示例结构通过；区别于internalResistance以及初始公开内阻'),
    'stateOfChargeHistogram': ('EVB/LMT/IND', 'histogram数组；每项含区间、数值及单位', '区间%；示例时长h', '示例结构通过；接口遗漏官方SOC对象额外属性限制'),
    'numberOfChargingCycles': ('EVB/LMT/IND', '非负integer数组', '次数', '结构通过；数组元素不能据此解释为多个电池包'),
    'numberOfDischargingCycles': ('EVB/LMT/IND', '非负integer数组', '次数', '结构通过；充放电次数分别表达'),
    'environmentalConditionHistogramSet': ('EVB/LMT/IND', '对象内environmentalConditionHistogram数组；含observedCharacteristic', '温度区间°C；示例时长h', '示例结构通过；unevaluatedProperties需兼容的Schema版本'),
    'negativeEvents': ('EVB/LMT/IND', '语言标签到文本的对象', '无', '示例结构通过；语言值类型还需语义约束；中文应为负面事件（如事故）'),
}


def add_sheet(wb, title, headers, rows, widths):
    s = wb.create_sheet(title)
    s.append(headers)
    for row in rows:
        s.append(row)
    s.freeze_panes = 'A2'
    s.auto_filter.ref = s.dimensions
    for c, width in enumerate(widths, 1):
        s.column_dimensions[get_column_letter(c)].width = width
    for c in s[1]:
        c.font = Font(name='Microsoft YaHei', size=11, color='FFFFFF', bold=True)
        c.fill = PatternFill('solid', fgColor='2D638D')
        c.alignment = Alignment(wrap_text=True, vertical='center')
    s.row_dimensions[1].height = 32
    for row in s.iter_rows(min_row=2):
        for c in row:
            c.font = Font(name='Microsoft YaHei', size=10, color='243447')
            c.alignment = Alignment(wrap_text=True, vertical='top')
            if c.row % 2 == 0:
                c.fill = PatternFill('solid', fgColor='F1F6FB')
        length = max(len(str(c.value or '')) for c in row)
        s.row_dimensions[row[0].row].height = min(155, max(46, 16 * (length // 33 + 1)))
    return s


def main():
    doc = json.loads((OUT / '接口OpenAPI.json').read_text())
    checks = json.loads((OUT / '离线校验结果.json').read_text())
    source = json.loads((OUT / '来源记录.json').read_text())
    assert hashlib.sha256((OUT / source['filename']).read_bytes()).hexdigest() == source['sha256']
    summary = {
        'conclusion': '已覆盖BMS字段的结构及示例基本对齐官方1.0.0；作为严格语义验证合同仍有差异，不可据接口接收成功宣称完整护照语义通过。',
        'reviewed_source': source,
        'scope': '官方语义模型1.0.0；本接口定义的BMS健康状态和使用数据子集；静态文档与离线校验。',
        'validation': {'request_example_count': 4, 'official_field_subschema_checks': 31, 'passed': 31, 'live_server_tested': False, 'full_passport_shacl_validation_performed': False},
        'findings': [dict(zip(['id','priority','kind','topic','evidence','impact','recommendation','source'], row)) for row in FINDINGS],
        'boundary': ['bcInfo/itData/systemSn是内部传输封装，不要求与欧盟完整护照相同。', '初始internalCellResistance/internalPackResistance属于PUB，不因本动态接口未定义它们而判错。', '动态接口未覆盖全部RES3可属合理分工，但需明确其余字段的数据来源。'],
    }
    (OUT / '语义核对结论.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2))
    wb = Workbook()
    wb.remove(wb.active)
    add_sheet(wb, '结论与范围', ['项目', '核对结果'], [
        ['总体结论', summary['conclusion']],
        ['核对版本', '官方语义模型1.0.0，含JSON Schema、SHACL及词表'],
        ['原接口', source['filename']],
        ['接口路径', next(iter(doc['paths']))],
        ['示例核对', '4组示例；31处已提供BMS字段值全部通过对应官方字段JSON Schema'],
        ['校验边界', '逐字段JSON结构通过，不等于完整护照必填、类别、单位及SHACL全部通过；未调用真实接口'],
        ['三类分类', 'EVB SOCE；LMT SOH；IND的SOH限配备BMS的固定式储能；共同使用数据结构合理'],
        ['内部封装', summary['boundary'][0]],
        ['初始内阻', summary['boundary'][1]],
        ['资料保留', '原HTML及原语义资源未修改；仅生成审阅结果'],
    ], [25, 110])
    add_sheet(wb, '问题与建议', ['编号','优先级','性质','涉及内容','文档证据','影响与判断','修改建议','来源定位'], FINDINGS,
              [9,16,23,27,72,72,72,75])
    field_rows = []
    for k, (cats, kind, unit, note) in FIELD_INFO.items():
        hits = [r for r in checks['field_checks'] if r['field'] == k]
        field_rows.append([k, cats, kind, unit, len(hits), '全部通过' if all(r['official_field_schema_pass'] for r in hits) else '有差异', note])
    add_sheet(wb, '11项BMS字段', ['字段','适用类别或场景','结构','单位','示例出现次数','官方字段JSON校验','语义约束说明'],
              field_rows, [36,45,60,30,18,26,80])
    add_sheet(wb, '31处示例校验', ['示例','类别','字段','官方字段JSON校验','错误'],
              [[r['example'],r['category'],r['field'],'通过' if r['official_field_schema_pass'] else '失败',json.dumps(r['errors'],ensure_ascii=False)] for r in checks['field_checks']],
              [22,16,40,25,60])
    add_sheet(wb, '反例与边界', ['反例','接口文档Schema是否接受','说明'],
              [[r['case'],'是' if r['api_schema_accepts'] else '否',r.get('explanation') or ('官方对应字段JSON Schema拒绝：'+'；'.join(r['official_json_schema_errors']))] for r in checks['counterexamples']],
              [40,30,110])
    f = OUT / 'BMS动态接口_官方语义1.0.0核对结果.xlsx'
    wb.save(f)
    test = load_workbook(f, read_only=True)
    assert len(test.sheetnames) == 5 and test['31处示例校验'].max_row == 32
    print(f)
    print('31处字段校验通过；8项差异/边界说明；5张审阅表。')


if __name__ == '__main__':
    main()
