from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import json
import re
import zipfile

from lxml import etree as E


OUT = Path(__file__).resolve().parent
TEMPLATE = OUT / '来源/15_DPP供应链数据范围清单.docx'
DEST = OUT / '复创电池护照语义模型4.0升级说明与实施计划_20261116.docx'
NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
W = '{' + NS['w'] + '}'
R = '{' + NS['r'] + '}'
REL = 'http://schemas.openxmlformats.org/package/2006/relationships'

TITLE_LINES = ['电池护照语义模型4.0', '升级说明与实施计划']
INTRO = [
    '复创已于2026年11月16日完成电池护照语义模型4.0定稿。本次升级以欧盟官方语义模型1.0.0为依据，将最新数据规范转化为客户可理解、业务可执行、系统可承载的实施要求，为后续数据准备、系统适配与护照对接提供统一基线。',
    '围绕本次变化，复创组织法律顾问、产品经理与技术研发协同开展解析，形成从法规梳理、工程化建模到差异分析和实施规划的工作成果，并持续结合公告机构（NB）交流与客户沟通完善业务解释。',
]
TIMELINE = [
    ['10月30日', '欧盟发布官方语义模型1.0.0及配套资源，为护照数据组织、解释与校验提供技术依据。'],
    ['10月31日', '复创获取最新语义资源，成立由法律顾问、产品经理和技术研发组成的专项响应小组，启动模型解析。'],
    ['11月4日', '形成第一版法规语义模型梳理成果，明确字段含义、适用范围及业务要求。'],
    ['11月7日', '形成第一版工程化语义模型4.0，完成第一版字段差异分析与后续升级计划。'],
    ['11月9日至13日', '持续跟进NB反馈进展，围绕SOC直方图等复杂数据结构开展沟通，并向关注本次变化的客户提供初步宣讲。'],
    ['11月16日', '完成模型4.0定稿，明确下一阶段客户宣贯、系统适配、数据准备及实施安排。'],
]
OVERVIEW = [
    '模型4.0覆盖产品标识与制造、材料组成与有害物质、性能与寿命、运行状态，以及安全、维修、拆解和回收信息。不同电池类别结合实际用途和适用条件，分别确认资料范围。',
    '模型将型号资料与具体电池实例信息分别组织，明确建档资料和使用后维护的信息，并统一数据类型、单位、语言及公开与受限访问要求，便于各业务部门分工准备资料，支持护照录入、业务校验和对外展示。',
]
CHANGES = [
    ['新增数据项', '13项', '补充内容规范、收集与处理设施信息，以及相关性能、寿命和参考测试信息。'],
    ['填写格式调整', '19项', '梳理文字、文件、结构化数据及单位的填写方式，使资料表达更明确。'],
    ['必填及适用规则调整', '9组', '结合电池类别、使用阶段和具体条件，确认数据准备与维护范围。'],
    ['数据拆分与合并', '3组', '1组合并、2组拆分，涉及备件信息、充放电循环记录和循环测试倍率。'],
    ['分阶段数据的本期范围说明', '14项', '对原V3.4中的相关碳足迹、尽调和回收含量数据明确本期处理范围。'],
    ['原清单不再独立列示的数据项', '13项', '对原V3.4的相应表项调整组织方式，并明确历史资料的保留与衔接。'],
]
IMPACTS = [
    ('使用记录更清晰', '荷电状态（SOC）和温度信息将按区间组织分布记录，帮助说明电池在不同电量与温度条件下的使用情况。充电循环与放电循环分别记录，相关数据来源和统计口径也将同步梳理。'),
    ('资料填写更明确', '部分指南由附件方式调整为直接填写业务说明；保留文件依据的内容则明确文件对象及访问方式。单位、语言和适用条件统一后，可减少资料准备、审核与系统录入中的反复确认。'),
    ('业务分工更容易落实', '通过明确适用字段、数据产生阶段及披露范围，客户可将资料责任落实到产品、合规、质量、生产、售后等部门，使首次建档与后续维护形成连续的工作流程。'),
]
PLANS = [
    ['11月16日至20日', '定稿后的客户专题宣贯', '提供模型变化说明、字段填写指引，集中澄清业务问题。'],
    ['11月18日', '系统影响面评估', '形成数据结构、接口接入、护照编辑及二维码展示等改造清单。'],
    ['11月20日', '升级需求与实施方案', '明确功能范围、业务流程、数据准备要求及验收事项。'],
    ['11月27日', '适配功能开发、验收与上线', '按确认范围推进数据录入、护照注册、展示及交互功能升级。'],
    ['11月30日至12月30日', '历史数据补充与系统切换', '分批补齐数据，执行迁移及切换方案，并核验新旧数据衔接。'],
]
COOP = [
    '复创将与客户共同确认实施的电池类别、型号范围及试点对象，明确各类资料的提供部门、现有保存位置和业务口径，形成数据责任与补充清单。',
    '客户可优先准备代表性电池样例及对应的制造、性能、合规和售后资料。双方将据此核对字段完整性与资料关联关系，区分已有数据、需要补充的信息及使用后产生的记录。',
    '在系统适配和数据切换阶段，双方共同组织业务验收，确定手工补充与系统迁移的范围、切换窗口及验证方式。先完成代表性样例验证，再逐步扩大实施范围，支持客户有序完成模型升级。',
]
SHORT = (
    '欧盟于2026年10月30日发布语义模型1.0.0及配套资源。复创于10月31日启动专项响应，组织法律顾问、产品经理和技术研发协同解析，11月4日形成法规梳理初稿，11月7日形成工程化模型4.0初稿及字段差异分析，并于11月9日至13日跟进公告机构交流、开展客户初步宣讲，11月16日完成模型定稿。\n'
    '相对原V3.4，本次整理涉及13项新增、19项格式调整、9组规则调整和3组结构重组，并明确14项分阶段范围及13项不再独立列示的表项，各类数量不作简单加总。\n'
    '下一阶段将推进客户专题宣贯、系统影响评估、升级需求确认与功能适配，目标于11月27日推进适配功能上线，11月30日至12月30日分批开展历史数据补充与系统切换。具体安排以双方项目确认为准，欧盟端到端联调随外部条件具备后推进。'
)


def element(tag, **attrs):
    node = E.Element(W + tag)
    for k, v in attrs.items():
        node.set(W + k, str(v))
    return node


def set_prop(parent, tag, **attrs):
    node = parent.find('w:' + tag, NS)
    if node is None:
        node = element(tag)
        parent.append(node)
    for key, value in attrs.items():
        node.set(W + key, str(value))
    return node


def build():
    with zipfile.ZipFile(TEMPLATE) as src:
        parts = {n: src.read(n) for n in src.namelist()}
    root = E.fromstring(parts['word/document.xml'])
    body = root.find('w:body', NS)
    sect = deepcopy(body.find('w:sectPr', NS))
    style_prototypes = {}
    for p in body.findall('w:p', NS):
        style = p.find('w:pPr/w:pStyle', NS)
        if style is not None:
            style_prototypes.setdefault(style.get(W + 'val'), p)
    tables = body.findall('w:tbl', NS)
    two_col = deepcopy(tables[1])
    three_col = deepcopy(tables[2])
    for child in list(body):
        body.remove(child)

    def paragraph(text='', style='Style12', page_before=False, keep_next=False, bold_lead=None):
        p = element('p')
        prototype = style_prototypes.get(style)
        if prototype is not None and prototype.find('w:pPr', NS) is not None:
            ppr = deepcopy(prototype.find('w:pPr', NS))
            for tag in ('pageBreakBefore', 'rPr', 'sectPr'):
                for node in ppr.findall('w:' + tag, NS):
                    ppr.remove(node)
        else:
            ppr = element('pPr')
            ppr.append(element('pStyle', val=style))
        if page_before:
            set_prop(ppr, 'pageBreakBefore')
        if keep_next:
            set_prop(ppr, 'keepNext')
        p.append(ppr)
        pieces = [(text, False)]
        if bold_lead and text.startswith(bold_lead):
            pieces = [(bold_lead, True), (text[len(bold_lead):], False)]
        for txt, bold in pieces:
            run = element('r')
            if bold:
                rpr = element('rPr');rpr.append(element('b'));rpr.append(element('bCs'));run.append(rpr)
            for i, line in enumerate(txt.split('\n')):
                if i:
                    run.append(element('br'))
                t = element('t');t.text = line
                t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
                run.append(t)
            p.append(run)
        body.append(p)
        return p

    def table(headers, rows, widths):
        prototype = two_col if len(headers) == 2 else three_col
        t = deepcopy(prototype)
        original_rows = t.findall('w:tr', NS)
        header = deepcopy(original_rows[0])
        data = deepcopy(original_rows[1])
        for row in original_rows:
            t.remove(row)
        grid = t.find('w:tblGrid', NS)
        for child in list(grid):grid.remove(child)
        for width in widths:grid.append(element('gridCol', w=width))
        set_prop(t.find('w:tblPr', NS), 'tblW', w=sum(widths), type='dxa')
        for i, values in enumerate([headers] + rows):
            row = deepcopy(header if i == 0 else data)
            trpr = row.find('w:trPr', NS)
            if trpr is None:trpr = element('trPr');row.insert(0,trpr)
            set_prop(trpr, 'cantSplit')
            if i == 0:set_prop(trpr, 'tblHeader')
            else:
                for x in trpr.findall('w:tblHeader', NS):trpr.remove(x)
            cells = row.findall('w:tc', NS)
            for j, value in enumerate(values):
                cell = cells[j]
                tcpr = cell.find('w:tcPr', NS)
                set_prop(tcpr, 'tcW', w=widths[j], type='dxa')
                set_prop(tcpr, 'vAlign', val='center')
                for tag in ('gridSpan', 'vMerge'):
                    for x in tcpr.findall('w:' + tag, NS):tcpr.remove(x)
                proto_p = cell.find('w:p', NS)
                ppr = deepcopy(proto_p.find('w:pPr', NS)) if proto_p is not None else element('pPr')
                set_prop(ppr, 'pStyle', val='Style17')
                set_prop(ppr, 'ind', firstLine='0')
                set_prop(ppr, 'widowControl')
                set_prop(ppr, 'keepLines')
                for x in ppr.findall('w:keepNext', NS):ppr.remove(x)
                if headers[0] == '目标时间' and i == len(rows)-1:
                    set_prop(ppr, 'keepNext')
                rpr = deepcopy(proto_p.find('w:r/w:rPr', NS)) if proto_p is not None else None
                for child in list(cell):
                    if child is not tcpr:cell.remove(child)
                p = element('p');p.append(ppr);run = element('r')
                if rpr is not None:run.append(rpr)
                for k, line in enumerate(str(value).split('\n')):
                    if k:run.append(element('br'))
                    text = element('t');text.text=line;run.append(text)
                p.append(run);cell.append(p)
            t.append(row)
        body.append(t)
        return t

    # Cover: preserve the template's centered hierarchy and font settings.
    paragraph('', 'Style14')
    paragraph('', 'Style14')
    for text in TITLE_LINES:paragraph(text, 'Title', keep_next=True)
    paragraph('', 'Style14')
    paragraph('客户沟通材料', 'Style14', keep_next=True)
    paragraph('南京复创大数据产业发展有限公司', 'Style14')
    paragraph('版本：V1.0', 'Style14')
    paragraph('日期：2026年11月16日', 'Style14')

    paragraph('一、升级背景与响应进展', 'Style21', page_before=True)
    for text in INTRO:paragraph(text)
    table(['时间', '关键动作与阶段成果'], TIMELINE, [1650, 7195])

    paragraph('二、模型4.0覆盖的业务信息', 'Style21')
    for text in OVERVIEW:paragraph(text)

    paragraph('三、字段变化及客户侧影响', 'Style21')
    paragraph('相对原V3.4，本次整理从数据补充、填写方式、适用规则和结构组织等维度形成以下变化清单。')
    table(['变化类型', '数量', '客户需关注的变化'], CHANGES, [2300, 900, 5645])
    paragraph('说明：上述类别可能涉及同一数据项，不作简单加总。范围调整仅说明模型组织及本期实施范围；相关法律与业务要求仍按实际适用条件执行。', 'Style18')
    for lead, text in IMPACTS:paragraph(lead + '。' + text, bold_lead=lead + '。')

    paragraph('四、下一步实施计划', 'Style21')
    paragraph('下一阶段将围绕资料录入与维护、护照注册、二维码展示、欧盟模型转换与交互、历史数据补充和系统切换，分阶段推进适配工作。')
    table(['目标时间', '工作安排', '预期成果'], PLANS, [1750, 2350, 4745])
    paragraph('以上日期为项目推进目标，具体安排以双方项目确认为准；涉及欧盟端到端联调及注册验证的工作，以服务账号、接口及在线校验条件具备为前提。')
    paragraph('五、客户配合与准备事项', 'Style21')
    for text in COOP:paragraph(text)
    paragraph('官方资料：欧盟委员会DPP资源与文档', 'Style18')
    linkp = body[-1]
    oldruns = linkp.findall('w:r', NS)
    for r in oldruns:linkp.remove(r)
    hyper = E.SubElement(linkp, W+'hyperlink', {R+'id':'rIdCustomerOfficialResources'})
    run=E.SubElement(hyper,W+'r');rp=E.SubElement(run,W+'rPr');E.SubElement(rp,W+'u',{W+'val':'single'})
    E.SubElement(run,W+'t').text='官方资料：欧盟委员会DPP资源与文档'

    paragraph('客户沟通简版', 'Style21', page_before=True)
    for text in SHORT.split('\n'):paragraph(text)
    body.append(sect)
    parts['word/document.xml'] = E.tostring(root, encoding='UTF-8', xml_declaration=True, standalone=True)

    # Retain every formatting, watermark, header, and font part. Remove obsolete body images.
    rels = E.fromstring(parts['word/_rels/document.xml.rels'])
    unused_images=[]
    for rel in list(rels):
        if rel.get('Type','').endswith('/image'):
            unused_images.append('word/'+rel.get('Target'))
            rels.remove(rel)
    E.SubElement(rels, '{'+REL+'}Relationship', Id='rIdCustomerOfficialResources',
                 Type=NS['r']+'/hyperlink', Target='https://single-market-economy.ec.europa.eu/single-market/digital-product-passport/resources-documentation_en', TargetMode='External')
    parts['word/_rels/document.xml.rels']=E.tostring(rels,encoding='UTF-8',xml_declaration=True,standalone=True)
    for name in unused_images:parts.pop(name,None)

    # Clear stale cached page numbers while preserving the PAGE field and its exact style.
    for name in ('word/footer2.xml','word/footer3.xml'):
        footer=E.fromstring(parts[name])
        for text in footer.findall('.//w:t',NS):
            if text.text and text.text.isdigit():text.text='1'
        for field in footer.findall('.//w:fldChar',NS):
            if field.get(W+'fldCharType')=='begin':field.set(W+'dirty','true')
        parts[name]=E.tostring(footer,encoding='UTF-8',xml_declaration=True,standalone=True)

    settings=E.fromstring(parts['word/settings.xml']);set_prop(settings,'updateFields',val='true')
    parts['word/settings.xml']=E.tostring(settings,encoding='UTF-8',xml_declaration=True,standalone=True)
    core=E.fromstring(parts['docProps/core.xml'])
    nsdc='http://purl.org/dc/elements/1.1/';nscp='http://schemas.openxmlformats.org/package/2006/metadata/core-properties'
    for namespace,tag,value in [(nsdc,'title','复创电池护照语义模型4.0升级说明与实施计划'),
                      (nsdc,'subject','客户业务说明与升级实施安排'),(nsdc,'creator','复创'),(nscp,'lastModifiedBy','复创')]:
        qname='{'+namespace+'}'+tag
        node=core.find(qname)
        if node is None:node=E.SubElement(core,qname)
        node.text=value
    for e in core:
        if E.QName(e).localname in ['created','modified']:e.text=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    parts['docProps/core.xml']=E.tostring(core,encoding='UTF-8',xml_declaration=True,standalone=True)

    with zipfile.ZipFile(DEST,'w',zipfile.ZIP_DEFLATED) as target:
        for name,data in parts.items():target.writestr(name,data)
    alltext='\n'.join(root.xpath('//w:t/text()',namespaces=NS))
    (OUT/'成稿文字核对.txt').write_text(alltext)
    (OUT/'文稿内容数据.json').write_text(json.dumps({'timeline':TIMELINE,'changes':CHANGES,'plans':PLANS,'short':SHORT},ensure_ascii=False,indent=2))
    print('已生成',DEST,'字节',DEST.stat().st_size,'文字字符数',len(alltext),'简版字符数',len(SHORT.replace('\n','')))


if __name__=='__main__':build()
