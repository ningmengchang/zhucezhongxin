from pathlib import Path
import importlib.util
import json
from lxml import etree as E

OUT = Path(__file__).resolve().parent
WS = OUT / 'ppt_workspace'
AUTH = WS / 'authoring-svg-flat'
HELPER = OUT.parent / '38_数据录入细化PPT_20261118' / 'author_data_entry.py'
spec = importlib.util.spec_from_file_location('data_entry_helpers', HELPER)
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
h.AUTH = AUTH

PROCESS_ROWS = [
    ['02 护照注册\n注册模块', '系统升级', '无需处理'],
    ['02 护照注册\nEU Registry凭证管理', '全新功能\n由系统升级完成', '提供相关EU凭证'],
    ['03 数据展示环节\n护照扫码页改动', '系统升级', '无需处理'],
    ['04 欧盟注册中心交互\nJTC 24接口改动', '系统升级', '无需处理'],
    ['04 欧盟注册中心交互\n语义模型1.0转换逻辑', '系统升级', '无需处理'],
]
MIGRATION_ROWS = [
    ['手动补数据', '提供最新系统功能\n支持护照数据重新创建',
     '使用最新系统功能\n重新创建护照数据\n原有护照数据可由IT删除'],
    ['系统割接方案', '提供数据补录功能\n尽可能完成存量数据迁移',
     '配合确认迁移数据\n手动补录部分新增字段'],
]


def main():
    plan = {
        'source': '../38_数据录入细化PPT_20261118/护照模型升级4.0_数据录入客户配合细化版_20261118.pptx',
        'authorization': '本轮用户明确要求修改02—05环节；沿用用户已授权的三列表格和酌情分页方式，直接完成。',
        'output_roster': [
            {'output_pages': '1–18', 'source_pages': '1–18', 'action': 'referenced', 'reason': '保留已完成内容'},
            {'output_page': 19, 'source_slide': 19, 'action': 'edited', 'reason': '02—04环节细化为系统/客户对照表'},
            {'output_page': 20, 'source_slide': 19, 'svg': 'data_migration.svg', 'action': 'new copy', 'reason': '05数据割接策略单独成页'},
            {'output_page': 21, 'source_slide': 20, 'action': 'referenced', 'reason': '原客户配合事项顺延'},
        ],
        'content_mapping': {'19': '本轮用户02、03、04原文，5项', '20': '本轮用户05原文，2项'},
        'modules': {'notes': 'preserve', 'narration': 'off', 'transitions': 'preserve', 'object_animation': 'preserve', 'native_tables': 'on'},
        'scope': '仅文档编辑；旧数据可由IT删除是方案表述，不执行任何业务数据操作。',
    }
    (OUT / '制作计划与授权.json').write_text(json.dumps(plan, ensure_ascii=False, indent=2))
    source = E.parse(str(AUTH / 'slide_19.svg')).getroot()
    page = h.new_page(
        source,
        '02—04 护照注册、数据展示与欧盟交互',
        '系统侧完成相关功能升级，客户提供EU Registry所需凭证。',
        '客户侧重点：提供相关EU凭证；其余项目由系统升级完成，无需客户处理。',
    )
    h.add_table(page, 'registry-display-eu-table', ['功能项', '系统侧处理', '客户侧动作'],
                PROCESS_ROWS, [370, 370, 464], [50, 78, 90, 78, 78, 82], y=190, size=21,
                action_column=True)
    h.save(page, 'slide_19.svg')

    migration = h.new_page(
        source,
        '05 数据割接策略｜系统处理与客户配合',
        '分别说明手动补数据和系统割接方案的处理方式与客户配合事项。',
        '客户侧重点：重新创建护照数据，或确认迁移数据并手动补录部分新增字段。',
    )
    h.add_table(migration, 'data-migration-table', ['功能项', '系统侧处理', '客户侧动作'],
                MIGRATION_ROWS, [235, 435, 534], [52, 188, 188], y=202, size=23,
                action_column=True)
    h.text(migration, 'migration-note', '系统尽可能完成存量数据迁移，客户需配合数据确认及新增字段补录。',
           38, 683, 17, '#556477')
    h.save(migration, 'data_migration.svg')

    pages = [{'source_slide': i} for i in range(1, 20)] + [
        {'source_slide': 19, 'svg': 'data_migration.svg'}, {'source_slide': 20},
    ]
    (WS / 'page_plan.json').write_text(json.dumps({
        'schema': 'ppt-master.roundtrip-page-plan.v1', 'pages': pages,
    }, ensure_ascii=False, indent=2))
    (OUT / '表格内容核对.json').write_text(json.dumps({
        '02_03_04': PROCESS_ROWS, '05': MIGRATION_ROWS,
    }, ensure_ascii=False, indent=2))
    print('已生成第19/20页；输出21页，原1–18页及客户配合事项引用保留。')


if __name__ == '__main__':
    main()
