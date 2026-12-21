from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import zipfile

from lxml import etree as E

OUT = Path(__file__).resolve().parent
SOURCE = OUT.parent / '35_语义模型4.0客户宣发稿_20261116/复创电池护照语义模型4.0升级说明与实施计划_20261116.docx'
DEST = OUT / '复创电池护照语义模型4.0升级告知函_客户精简版_20261117.docx'
NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
W = '{' + NS['w'] + '}'

TITLE = '电池护照语义模型4.0升级告知函'
PARAGRAPHS = [
    '复创已于2026年11月16日完成电池护照语义模型4.0定稿。本次升级对齐欧盟官方语义模型1.0.0，统一数据范围、填写要求和适用规则，为客户资料准备与系统适配提供依据。',
    '自10月31日启动响应以来，复创组织法律顾问、产品和研发团队协同解析，完成法规梳理、工程化建模及字段差异分析，并结合公告机构（NB）交流和客户宣讲完善实施安排。',
    '本次升级重点涉及数据补充、填写格式及业务规则优化。相对原V3.4，主要包括13项数据补充、19项格式调整、9组规则调整和3组结构优化，相关变化将通过客户宣贯及项目沟通具体说明。',
    '后续目标安排：11月16日至20日开展客户宣贯；11月18日完成系统影响评估、11月20日形成升级方案；11月27日推进平台适配功能上线，11月30日至12月30日分批开展数据补充与系统切换。',
    '以上为项目目标日期，具体以双方确认为准；欧盟注册联调以相关条件具备为前提。',
    '复创将结合贵司项目情况沟通具体准备事项，并提供相应实施支持。如需了解本次升级，请联系对应项目团队。',
]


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
    for k, v in attrs.items():
        node.set(W + k, str(v))
    return node


def build():
    with zipfile.ZipFile(SOURCE) as z:
        parts = {n: z.read(n) for n in z.namelist()}
    document = E.fromstring(parts['word/document.xml'])
    body = document.find('w:body', NS)
    section = deepcopy(body.find('w:sectPr', NS))
    prototypes = {}
    for p in body.findall('w:p', NS):
        s = p.find('w:pPr/w:pStyle', NS)
        if s is not None:
            prototypes.setdefault(s.get(W+'val'), p)
    for child in list(body):
        body.remove(child)

    def paragraph(text, style='Style12', *, align=None, indent=None, keep_next=False, bold_prefix=None):
        p = element('p')
        pr = deepcopy(prototypes[style].find('w:pPr', NS))
        for tag in ['pageBreakBefore', 'keepNext', 'sectPr', 'rPr']:
            for child in pr.findall('w:'+tag, NS):
                pr.remove(child)
        if align is not None:
            set_prop(pr, 'jc', val=align)
        if indent is not None:
            node = set_prop(pr, 'ind', firstLine=indent)
            node.attrib.pop(W+'hanging', None)
        set_prop(pr, 'widowControl')
        if keep_next:
            set_prop(pr, 'keepNext')
        p.append(pr)
        pieces = [(text, False)]
        if bold_prefix and text.startswith(bold_prefix):
            pieces = [(bold_prefix, True), (text[len(bold_prefix):], False)]
        for value, bold in pieces:
            r = element('r')
            if bold:
                rp = element('rPr');rp.append(element('b'));rp.append(element('bCs'));r.append(rp)
            t = element('t');t.text=value;t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve');r.append(t);p.append(r)
        body.append(p)

    paragraph(TITLE, 'Title', keep_next=True)
    paragraph('尊敬的客户：', align='left', indent=0, keep_next=True)
    for p in PARAGRAPHS:
        paragraph(p, bold_prefix='后续目标安排：' if p.startswith('后续目标安排：') else None)
    paragraph('南京复创大数据产业发展有限公司', align='right', indent=0, keep_next=True)
    paragraph('2026年11月17日', align='right', indent=0)
    body.append(section)
    parts['word/document.xml'] = E.tostring(document, encoding='UTF-8', xml_declaration=True, standalone=True)

    # Keep the original template's styles, font resources, watermark, and headers/footers intact.
    rels = E.fromstring(parts['word/_rels/document.xml.rels'])
    for r in list(rels):
        if r.get('Type', '').endswith('/hyperlink'):
            rels.remove(r)
    parts['word/_rels/document.xml.rels'] = E.tostring(rels,encoding='UTF-8',xml_declaration=True,standalone=True)

    core = E.fromstring(parts['docProps/core.xml'])
    dc = '{http://purl.org/dc/elements/1.1/}'
    for tag, value in [('title', '复创电池护照语义模型4.0升级告知函'), ('subject', '面向客户的升级告知精简版')]:
        node = core.find(dc+tag)
        if node is None:node=E.SubElement(core,dc+tag)
        node.text=value
    for node in core:
        if E.QName(node).localname=='modified':node.text=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    parts['docProps/core.xml'] = E.tostring(core,encoding='UTF-8',xml_declaration=True,standalone=True)
    app=E.fromstring(parts['docProps/app.xml'])
    for node in app:
        if E.QName(node).localname=='Pages':node.text='1'
    parts['docProps/app.xml']=E.tostring(app,encoding='UTF-8',xml_declaration=True,standalone=True)

    with zipfile.ZipFile(DEST,'w',zipfile.ZIP_DEFLATED) as z:
        for name,data in parts.items():z.writestr(name,data)
    text='\n'.join(document.xpath('//w:t/text()',namespaces=NS))
    (OUT/'告知函文字核对.txt').write_text(text)
    (OUT/'来源记录.json').write_text(json.dumps({'source':str(SOURCE),'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'new_file':str(DEST),'body_visible_characters':sum(len(x) for x in PARAGRAPHS),'format':'沿用原模板；取消独立封面、变化详表及重复简版'},ensure_ascii=False,indent=2))
    print('输出',DEST)
    print('正文字符数',sum(len(x) for x in PARAGRAPHS),'全文字符数',len(text),'文件字节',DEST.stat().st_size)


if __name__=='__main__':build()
