from pathlib import Path
import importlib.util
import json
from lxml import etree as E

OUT = Path(__file__).resolve().parent
WS = OUT / 'ppt_workspace'
AUTH = WS / 'authoring-svg-flat'
HELPER = OUT.parent / '38_数据录入细化PPT_20261118' / 'author_data_entry.py'
spec = importlib.util.spec_from_file_location('table_helpers', HELPER)
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
h.AUTH = AUTH

ROWS = [
    ['01 暂停新增创建', '停止创建新的采集和新的护照。'],
    ['02 模板准备数据', '复创提供最新语义模型导入模板，静态数据先按模板整理；\n待系统功能升级完成后一次性导入。'],
    ['03 完成存量割接', '系统功能升级完成后，按数据割接策略完成全部存量数据割接，\n完成所有原有护照数据处理。'],
    ['04 导入新增数据', '导入升级期间累积的静态数据模板，\n系统自动创建新的护照。'],
    ['05 完成使用过渡', '完成从静态数据导入模板到系统使用的过渡，\n至此整体系统升级完成。'],
]
FOCUS = '第一步业务影响：产线不受影响；二维码可继续打印；SN接口、WMS数据对接保持正常。'


def main():
    plan = {
        'authorization': '用户明确要求再补充一页，并提供五步策略；沿用此前授权的可编辑表格及酌情分页。',
        'source': '../39_注册展示交互割接细化PPT_20261118/护照模型升级4.0_客户配合全环节细化版_20261118.pptx',
        'output_roster': [
            {'output_pages': '1–20', 'source_pages': '1–20', 'action': 'referenced', 'reason': '保留已有页面'},
            {'output_page': 21, 'source_slide': 20, 'svg': 'system_upgrade_strategy.svg', 'action': 'new copy', 'reason': '数据割接策略后增加五步升级策略'},
            {'output_page': 22, 'source_slide': 21, 'action': 'referenced', 'reason': '原客户配合事项顺延'},
        ],
        'content_source': '本轮用户全部五步原文及SaaS/私有化适用范围',
        'modules': {'notes': 'preserve', 'narration': 'off', 'transitions': 'preserve', 'object_animation': 'preserve', 'native_tables': 'on'},
    }
    (OUT / '制作计划与授权.json').write_text(json.dumps(plan, ensure_ascii=False, indent=2))
    source = E.parse(str(AUTH / 'slide_20.svg')).getroot()
    page = h.new_page(source, '系统升级策略｜五步完成升级与数据过渡',
                      '适用范围：SaaS及私有化客户均适用。', FOCUS, '#EDF7F0')
    h.add_table(page, 'system-upgrade-strategy-table', ['实施步骤', '具体安排'], ROWS,
                [250, 954], [50, 68, 100, 88, 88, 88], y=190, size=21)
    h.save(page, 'system_upgrade_strategy.svg')
    pages = [{'source_slide': i} for i in range(1, 21)] + [
        {'source_slide': 20, 'svg': 'system_upgrade_strategy.svg'}, {'source_slide': 21},
    ]
    (WS / 'page_plan.json').write_text(json.dumps({'schema': 'ppt-master.roundtrip-page-plan.v1', 'pages': pages},
                                                ensure_ascii=False, indent=2))
    (OUT / '新增页面内容核对.json').write_text(json.dumps({
        'title': '系统升级策略｜五步完成升级与数据过渡',
        'scope': 'SaaS及私有化客户均适用', 'business_impact': FOCUS, 'steps': ROWS,
    }, ensure_ascii=False, indent=2))
    print('新增第21页：系统升级策略；输出共22页，既有21页内容均引用保留。')


if __name__ == '__main__':
    main()
