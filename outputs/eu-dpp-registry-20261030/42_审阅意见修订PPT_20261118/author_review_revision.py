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

API = [
    ['动态数据推送API', '调整动态数据结构\n例如：SOC采用直方图分布数据', '客户IT配合调整数据结构'],
    ['物料数据推送API', '无改动', '无需处理'],
    ['客户实体推送API', '无改动', '无需处理'],
    ['SN数据推送API', '涉及生产地址推送时\n调整对应数据结构', '涉及时：客户IT配合修改\n未涉及：无需处理'],
    ['供应商SN数据推送API', '涉及生产地址推送时\n调整对应数据结构', '涉及时：客户推动相关供应商配合修改\n未涉及：无需处理'],
    ['WMS激活数据推送API', '无改动', '无需处理'],
]
SYSTEM = [
    ['护照编辑器', '系统升级', '无需处理'],
    ['料号', '无改动，本次不涉及', '无需处理'],
    ['经济运营商', '唯一标识符等相关字段调整为选填\n由系统升级处理', '无需处理'],
    ['公司主体', '唯一标识符等相关字段调整为选填\n由系统升级处理', '无需处理'],
    ['工厂主体', '唯一标识符等相关字段调整为选填\n由系统升级处理', '无需处理'],
    ['变更功能', '同步调整静态字段录入\n由系统升级处理', '无需处理'],
    ['护照状态机', '系统升级', '无需处理'],
    ['期初数据导入', '系统升级\n提前提供最新导入模板', '使用最新导入模板，线下收集静态数据'],
]
REGISTRY = [
    ['注册模块\n（含自动化逻辑及Token逻辑）', '系统升级', '无需处理'],
    ['EU Registry凭证管理', '新增凭证管理功能\n随系统升级交付', '按复创提供的清单准备EU凭证\n并配合配置'],
    ['护照扫码页改动', '系统升级', '无需处理'],
    ['JTC24接口改动', '系统升级', '无需处理'],
    ['语义模型1.0转换逻辑', '系统升级', '无需处理'],
]
CUTOVER = [
    ['手动补数据', '提供最新系统功能\n支持护照数据重新创建', '使用最新系统功能\n重新创建护照数据'],
    ['系统割接方案', '提供数据补录功能\n通过页面交互完成存量数据迁移', '配合确认迁移数据\n手动补录部分新增字段'],
]
UPGRADE = [
    ['01 暂停新增创建', '停止创建新的采集和新的护照。\n动态接口的接收、暂存或补传及恢复安排，\n由复创与客户IT在升级前确认。'],
    ['02 模板准备数据', '复创提供最新语义模型导入模板，静态数据先按模板整理；\n待系统功能升级完成后一次性导入。'],
    ['03 完成存量割接', '系统功能升级完成后，按双方确认的割接策略完成全部存量数据割接，\n完成所有原有护照数据处理。'],
    ['04 导入新增数据', '导入升级期间累积的静态数据模板，\n系统自动创建新的护照。'],
    ['05 恢复正常创建', '确认割接及模板导入完成后，恢复新采集、新护照的正常创建；\n完成从模板准备到系统日常使用的过渡，整体升级完成。'],
]
CUSTOMER = [
    ['数据责任与收集计划\n明确变化数据项责任归属和数据收集截止时间', '客户业务负责人\n各数据责任部门', '模板数据准备前'],
    ['接口适配与供应商协调\n客户IT适配动态API及涉及生产地址的SN接口；\n协调相关供应商完成对应接口修改', '客户IT\n相关供应商', '接口切换前完成适配'],
    ['EU凭证准备\n按复创清单准备相关EU凭证并配合配置', '客户指定负责人', '注册联调前'],
    ['模板数据准备\n按最新模板准备期初及升级期间静态数据', '客户各数据责任部门', '模板导入前'],
    ['割接方案与数据确认\n确认割接路径、旧护照与已有二维码的衔接规则；\n核对迁移数据，并补录部分新增字段', '客户业务负责人\n客户IT', '割接前确认方案\n恢复创建前完成数据核对'],
]


def page(n, title, subtitle, focus, color='#EAF2FA'):
    source = E.parse(str(AUTH / f'slide_{n:02}.svg')).getroot()
    # Only planned pages are recomposed; retain every inherited object and the
    # original background while making authoring reruns replace local content.
    for child in list(source):
        if E.QName(child).localname == 'g' and not child.get('data-pptx-source-ref', '').startswith(('layout:', 'master:')):
            source.remove(child)
    return h.new_page(source, title, subtitle, focus, color)


def main():
    plan = {
        'source': '../41_最新PPT审阅_20261118/护照模型升级4.0_客户配合全环节细化版_20261118(1).pptx',
        'authorization': '用户明确要求先按照审阅方案实现；该授权覆盖前轮审阅意见中的内容和排版调整。',
        'output_roster': [
            {'pages': '1–17', 'action': 'referenced', 'reason': '保持原稿及第17页影响面总览'},
            {'page': 18, 'action': 'edited', 'reason': 'API标题明确化、WMS绿色状态及条件换行'},
            {'page': 19, 'action': 'edited', 'reason': '系统功能标题明确化、期初静态数据口径统一'},
            {'page': 20, 'action': 'edited', 'reason': '总览映射、凭证清单与新增功能的计划时态'},
            {'page': 21, 'action': 'edited', 'reason': '割接路径及旧护照/二维码衔接的共同确认责任'},
            {'page': 22, 'action': 'edited', 'reason': '动态接口过渡确认与恢复正常创建闭环'},
            {'page': 23, 'action': 'edited', 'reason': '客户行动清单、责任角色与完成节点统一表格'},
        ],
        'content_sources': ['用户本轮实施授权', '前轮审阅意见', '源PPT第17—23页', '本对话已确认内容'],
        'fact_boundary': '不指定尚未确认的动态接口技术方案；不承诺护照ID或二维码URL不变；不新增EU凭证类型或具体日历期限。',
        'modules': {'notes': 'preserve', 'narration': 'off', 'transitions': 'preserve', 'object_animation': 'preserve', 'native_tables': 'on'},
        'page_count': 23,
    }
    (OUT / '制作计划与授权.json').write_text(json.dumps(plan, ensure_ascii=False, indent=2))
    headers = ['功能项', '系统侧处理', '客户侧动作']

    p = page(18, '数据录入环节｜API对接', '区分动态、静态接口，按实际涉及范围明确客户责任。',
             '客户侧重点：动态数据由客户IT适配；供应商接口由客户推动相关供应商配合。')
    h.add_table(p, 'api-adaptation-table', headers, API, [282, 442, 480],
                [46, 68, 54, 54, 76, 82, 60], y=190, size=20, action_column=True)
    h.text(p, 'api-condition-note', 'SN相关接口仅在涉及生产地址推送时需要调整；未涉及则无需处理。', 38, 683, 17, '#556477')
    h.save(p, 'slide_18.svg')

    p = page(19, '数据录入环节｜系统功能', '平台功能由系统升级完成，客户按最新模板准备期初静态数据。',
             '客户侧重点：除期初静态数据准备外，本页其余项目无需客户处理。', '#EDF7F0')
    h.add_table(p, 'system-function-table', headers, SYSTEM, [282, 442, 480],
                [46, 44, 44, 64, 64, 64, 64, 44, 74], y=185, size=20, action_column=True)
    h.save(p, 'slide_19.svg')

    p = page(20, '护照注册、数据展示与欧盟对接', '系统侧完成相关功能升级，复创提供EU凭证准备清单。',
             '客户侧重点：按清单准备EU凭证并配合配置；其余项目由系统升级完成。')
    h.add_table(p, 'registry-display-eu-table', headers, REGISTRY, [370, 370, 464],
                [50, 84, 96, 78, 78, 82], y=190, size=21, action_column=True)
    h.save(p, 'slide_20.svg')

    p = page(21, '数据割接策略', '分别说明手动补数据和系统割接方案的处理方式与客户配合事项。',
             '实施前由复创与客户确认割接路径，并明确旧护照与已有二维码的衔接规则。')
    h.add_table(p, 'cutover-strategy-table', headers, CUTOVER, [235, 435, 534],
                [52, 188, 188], y=202, size=23, action_column=True)
    h.text(p, 'cutover-note', '系统尽可能完成存量数据迁移，客户需配合数据确认及新增字段补录。', 38, 683, 17, '#556477')
    h.save(p, 'slide_21.svg')

    p = page(22, '系统升级策略｜五步完成升级与数据过渡', '适用范围：SaaS及私有化客户均适用。',
             '暂停创建期间：产线不受影响；二维码可继续打印；SN接口及WMS对接保持正常。', '#EDF7F0')
    h.add_table(p, 'system-upgrade-table', ['实施步骤', '具体安排'], UPGRADE, [250, 954],
                [46, 108, 90, 90, 78, 98], y=185, size=20)
    h.save(p, 'slide_22.svg')

    p = page(23, '客户配合事项｜行动清单', '汇总客户需完成的工作，按实施节点落实责任。',
             '客户侧重点：明确责任角色、完成节点，并与复创共同确认接口及割接安排。')
    h.add_table(p, 'customer-action-checklist', ['客户配合事项', '责任角色', '完成节点'], CUSTOMER,
                [620, 240, 344], [46, 80, 98, 72, 76, 106], y=185, size=20)
    h.save(p, 'slide_23.svg')

    content = {'18': API, '19': SYSTEM, '20': REGISTRY, '21': CUTOVER, '22': UPGRADE, '23': CUSTOMER}
    (OUT / '修订内容核对.json').write_text(json.dumps(content, ensure_ascii=False, indent=2))
    print('已修订18—23页；总页数23页，第1—17页引用保留。')


if __name__ == '__main__':
    main()
