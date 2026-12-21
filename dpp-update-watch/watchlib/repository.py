"""Bounded DCAT catalogue discovery and deterministic comparison, stdlib only.

The parsers cover ordinary JSON-LD, RDF/XML and Turtle catalogues; unsupported
syntax raises RepositoryError rather than dropping data. This is a catalogue
reader, not a general-purpose RDF reasoner or a compatibility proof.
"""
from collections import defaultdict, deque
from html.parser import HTMLParser
import hashlib
import itertools
import json
import math
import re
from urllib.parse import urldefrag, urljoin
import xml.etree.ElementTree as ET

from .sources import checked_url

RDF = 'http://www.w3.org/1999/02/22-rdf-syntax-ns#'
DCAT = 'http://www.w3.org/ns/dcat#'
DCT = 'http://purl.org/dc/terms/'
OWL = 'http://www.w3.org/2002/07/owl#'
XSD = 'http://www.w3.org/2001/XMLSchema#'
XML = 'http://www.w3.org/XML/1998/namespace'
PREFIXES = {'rdf': RDF, 'dcat': DCAT, 'dct': DCT, 'dcterms': DCT, 'owl': OWL, 'xsd': XSD,
            'rdfs': 'http://www.w3.org/2000/01/rdf-schema#', 'skos': 'http://www.w3.org/2004/02/skos/core#',
            'foaf': 'http://xmlns.com/foaf/0.1/', 'adms': 'http://www.w3.org/ns/adms#'}
FOLLOW = {DCAT + 'dataset', DCAT + 'catalog', DCAT + 'hasVersion', DCT + 'hasVersion', DCT + 'hasPart', DCT + 'isPartOf', DCT + 'related'}
INTERESTING = FOLLOW | {DCAT + 'distribution', DCAT + 'downloadURL', DCAT + 'accessURL',
                      OWL + 'versionInfo', DCT + 'modified', DCAT + 'version'}
ACCEPT = 'application/ld+json, application/rdf+xml;q=0.9, text/turtle;q=0.8, application/json;q=0.7, text/html;q=0.2'
DEFAULTS = {'max_depth': 4, 'max_documents': 40, 'max_document_bytes': 2 * 1024 * 1024,
            'max_total_bytes': 12 * 1024 * 1024, 'max_triples': 30000}


class RepositoryError(ValueError):
    pass


def _dump(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False)


def _hash(data):
    return hashlib.sha256(data).hexdigest()


def _iri(value):
    return {'type': 'bnode' if str(value).startswith('_:') else 'iri', 'value': str(value)}


def _literal(value, datatype=None, language=None):
    item = {'type': 'literal', 'value': str(value)}
    if language:
        item['language'] = language.lower()
    elif datatype:
        item['datatype'] = str(datatype)
    return item


class Graph:
    def __init__(self, scope, max_triples=30000):
        self.scope = _hash(scope.encode())[:12]
        self.document_scope = self.scope
        self.n = 0
        self.triples = []
        self.max_triples = max_triples
        self.owned_blanks = set()

    def blank(self, label=None):
        if label is None:
            self.n += 1
            label = 'g' + str(self.n)
            scope = self.scope  # Anonymous nodes remain unique across every document.
        elif label in self.owned_blanks:
            return label
        else:
            label = 'l' + label.removeprefix('_:')
            scope = self.document_scope  # Explicit _:labels are local to their source.
        result = '_:' + scope + '_' + label
        self.owned_blanks.add(result)
        return result

    def add(self, subject, predicate, value):
        if len(self.triples) >= self.max_triples:
            raise RepositoryError('目录三元组超过数量上限。')
        if not subject or not predicate or predicate.startswith('_:'):
            raise RepositoryError('RDF 主语或属性名称无效。')
        self.triples.append({'subject': subject, 'predicate': predicate, 'object': value})

    def collection(self, values):
        if not values:
            return _iri(RDF + 'nil')
        nodes = [self.blank() for _ in values]
        for i, value in enumerate(values):
            self.add(nodes[i], RDF + 'first', value)
            self.add(nodes[i], RDF + 'rest', _iri(nodes[i + 1] if i + 1 < len(nodes) else RDF + 'nil'))
        return _iri(nodes[0])


def _expand(value, context, base, vocab=False):
    if not isinstance(value, str):
        raise RepositoryError('JSON-LD 标识必须是字符串。')
    if value.startswith('@'):
        return value
    if value.startswith('_:'):
        return value
    entry = context.get(value)
    if isinstance(entry, dict):
        entry = entry.get('@id', value)
    if isinstance(entry, str) and entry != value:
        return _expand(entry, context, base, vocab)
    if ':' in value:
        prefix, tail = value.split(':', 1)
        prefix_value = context.get(prefix)
        if isinstance(prefix_value, dict):
            prefix_value = prefix_value.get('@id')
        if isinstance(prefix_value, str):
            return prefix_value + tail
        return value
    if vocab and context.get('@vocab'):
        return str(context['@vocab']) + value
    if vocab:
        raise RepositoryError('JSON-LD 属性／类型使用未映射的裸词，可能是普通 JSON 错误页：' + value[:100])
    return urljoin(context.get('@base', base), value)


def _jsonld(data, url, graph, resolve_context):
    def merge_context(value, previous, base, trail=()):
        context = dict(previous)
        for part in value if isinstance(value, list) else [value]:
            if part is None:
                raise RepositoryError('暂不支持 JSON-LD 空上下文重置。')
            if isinstance(part, str):
                remote = urljoin(base, part)
                if remote in trail:
                    raise RepositoryError('JSON-LD 远程上下文循环引用。')
                remote_data = resolve_context(remote)
                if not isinstance(remote_data, dict) or '@context' not in remote_data:
                    raise RepositoryError('远程文件不是 JSON-LD 上下文。')
                context = merge_context(remote_data['@context'], context, remote, (*trail, remote))
            elif isinstance(part, dict):
                if '@import' in part:
                    remote = urljoin(base, part['@import'])
                    if remote in trail:
                        raise RepositoryError('JSON-LD 上下文 import 循环引用。')
                    imported = resolve_context(remote)
                    context = merge_context(imported.get('@context'), context, remote, (*trail, remote))
                for key, definition in part.items():
                    if key in {'@import', '@protected', '@version'}:
                        continue
                    if key.startswith('@') and key not in {'@base', '@vocab', '@language'}:
                        raise RepositoryError('暂不支持的 JSON-LD 上下文选项：' + key)
                    if definition is None:
                        raise RepositoryError('暂不支持 JSON-LD term null 映射。')
                    if isinstance(definition, dict):
                        unknown = set(definition) - {'@id', '@type', '@container', '@language', '@prefix', '@protected', '@context'}
                        if unknown:
                            raise RepositoryError('暂不支持 JSON-LD term 选项：' + ','.join(sorted(unknown)))
                        container = definition.get('@container')
                        if container not in {None, '@set', '@list', '@language', '@index'}:
                            raise RepositoryError('暂不支持 JSON-LD container：' + str(container))
                    context[key] = definition
            else:
                raise RepositoryError('JSON-LD @context 格式无效。')
        return context

    def identity(value, ctx, base):
        expanded = _expand(value, ctx, base)
        return graph.blank(expanded) if expanded.startswith('_:') else expanded

    def scalar(value, coercion, ctx, base, language=None):
        if coercion in {'@id', '@vocab'}:
            return _iri(identity(_expand(value, ctx, base, coercion == '@vocab'), ctx, base))
        if isinstance(value, bool):
            return _literal('true' if value else 'false', XSD + 'boolean')
        if isinstance(value, int):
            return _literal(value, XSD + 'integer')
        if isinstance(value, float):
            if not math.isfinite(value):
                raise RepositoryError('JSON-LD 非有限数值。')
            return _literal(value, XSD + 'double')
        if not isinstance(value, str):
            raise RepositoryError('JSON-LD 字面值类型无效。')
        return _literal(value, _expand(coercion, ctx, base, True) if coercion else None, language or ctx.get('@language'))

    def node(item, context, base, depth=0):
        if depth > 64:
            raise RepositoryError('JSON-LD 嵌套超过64层。')
        if not isinstance(item, dict):
            raise RepositoryError('JSON-LD 节点必须是对象。')
        ctx = merge_context(item['@context'], context, base) if '@context' in item else dict(context)
        base = ctx.get('@base', base)
        expanded = {_expand(key, ctx, base, True): value for key, value in item.items() if key != '@context'}
        if '@graph' in expanded:
            if '@id' in expanded or any(k not in {'@graph', '@included'} for k in expanded):
                raise RepositoryError('暂不支持带名称或混合属性的 JSON-LD named graph。')
            values = expanded['@graph']
            for child in values if isinstance(values, list) else [values]:
                node(child, ctx, base, depth + 1)
            if '@included' in expanded:
                included = expanded['@included']
                for child in included if isinstance(included, list) else [included]:
                    node(child, ctx, base, depth + 1)
            return None
        subject = identity(expanded['@id'], ctx, base) if '@id' in expanded else graph.blank()
        for key, value in item.items():
            if key == '@context':
                continue
            predicate = _expand(key, ctx, base, True)
            if predicate == '@id':
                continue
            if predicate == '@included':
                for child in value if isinstance(value, list) else [value]:
                    node(child, ctx, base, depth + 1)
                continue
            if predicate == '@type':
                for typ in value if isinstance(value, list) else [value]:
                    graph.add(subject, RDF + 'type', _iri(_expand(typ, ctx, base, True)))
                continue
            if predicate.startswith('@'):
                raise RepositoryError('暂不支持的 JSON-LD 节点关键字：' + predicate)
            definition = ctx.get(key, {})
            definition = definition if isinstance(definition, dict) else {}
            childctx = merge_context(definition['@context'], ctx, base) if '@context' in definition else ctx
            container = definition.get('@container')
            values = value if isinstance(value, list) else [value]
            if container in {'@language', '@index'}:
                if not isinstance(value, dict):
                    raise RepositoryError('JSON-LD map container 必须是对象。')
                values = []
                for label, entries in value.items():
                    for entry in entries if isinstance(entries, list) else [entries]:
                        values.append({'@value': entry, '@language': label} if container == '@language' else entry)
            objects = []
            for entry in values:
                if entry is None:
                    continue  # JSON-LD null has no RDF assertion.
                if isinstance(entry, dict):
                    if '@set' in entry:
                        if set(entry) != {'@set'}:
                            raise RepositoryError('JSON-LD @set 混合属性无效。')
                        nested = {key: entry['@set'], '@id': subject}
                        node(nested, childctx, base, depth + 1)
                        continue
                    if '@list' in entry:
                        if set(entry) != {'@list'}:
                            raise RepositoryError('JSON-LD @list 混合属性暂不支持。')
                        listed = []
                        for member in entry['@list']:
                            listed.append(_iri(node(member, childctx, base, depth + 1)) if isinstance(member, dict) and '@value' not in member else scalar(member.get('@value') if isinstance(member, dict) else member, definition.get('@type'), childctx, base))
                        objects.append(graph.collection(listed))
                    elif '@value' in entry:
                        if set(entry) - {'@value', '@type', '@language', '@index'}:
                            raise RepositoryError('JSON-LD value object 包含不支持的键。')
                        if entry.get('@value') is not None:
                            objects.append(scalar(entry['@value'], entry.get('@type', definition.get('@type')), childctx, base, entry.get('@language', definition.get('@language'))))
                    else:
                        objects.append(_iri(node(entry, childctx, base, depth + 1)))
                else:
                    objects.append(scalar(entry, definition.get('@type'), childctx, base, definition.get('@language')))
            if container == '@list':
                objects = [graph.collection(objects)]
            for obj in objects:
                graph.add(subject, predicate, obj)
        return subject

    if not isinstance(data, (dict, list)):
        raise RepositoryError('JSON-LD 根必须是对象或数组。')
    for entry in data if isinstance(data, list) else [data]:
        node(entry, {}, url)


class Turtle:
    """Ordinary Turtle triples, prefixes, [] and (); reject extensions explicitly."""
    def __init__(self, text, url, graph):
        self.tokens = self.tokenize(text)
        self.i = 0
        self.base = url
        self.prefixes = {}
        self.graph = graph

    @staticmethod
    def tokenize(text):
        tokens, i = [], 0
        while i < len(text):
            if text[i].isspace():
                i += 1
                continue
            if text[i] == '#':
                i = text.find('\n', i)
                if i < 0:
                    break
                continue
            if text.startswith('^^', i):
                tokens.append('^^'); i += 2; continue
            if text[i] in ';,.[]()':
                # Decimal literals are handled before the standalone period.
                number = re.match(r'[+-]?(?:\d+\.\d*|\.\d+)(?:[eE][+-]?\d+)?', text[i:])
                if number and text[i] == '.':
                    tokens.append(number[0]); i += len(number[0]); continue
                tokens.append(text[i]); i += 1; continue
            if text[i] == '<':
                match = re.match(r'<(?:[^<>"{}|^`\\\x00-\x20]|\\[uU][0-9a-fA-F]{4,8})*>', text[i:])
                if not match:
                    raise RepositoryError('Turtle IRI 或扩展语法暂不支持。')
                tokens.append(match[0]); i += len(match[0]); continue
            if text[i] in "\"'":
                mark = text[i] * (3 if text.startswith(text[i] * 3, i) else 1)
                end, cursor = None, i + len(mark)
                while cursor < len(text):
                    if text[cursor] == '\\':
                        cursor += 2; continue
                    if text.startswith(mark, cursor):
                        end = cursor + len(mark); break
                    if len(mark) == 1 and text[cursor] in '\r\n':
                        raise RepositoryError('Turtle 短字符串包含换行。')
                    cursor += 1
                if end is None:
                    raise RepositoryError('Turtle 字符串未结束。')
                tokens.append(text[i:end]); i = end; continue
            number = re.match(r'[+-]?(?:(?:\d+\.\d*|\.\d+|\d+)[eE][+-]?\d+|\d+\.\d+|\d+)(?=[\s;,\]\)]|\.(?:\s|$)|$)', text[i:])
            if number:
                tokens.append(number[0]); i += len(number[0]); continue
            match = re.match(r'[^\s;,\[\]()<>"\']+', text[i:])
            if not match:
                raise RepositoryError('Turtle 无法识别的符号。')
            token = match[0]
            clean = token.rstrip('.')
            if not clean:
                raise RepositoryError('Turtle 无效 token。')
            tokens.append(clean)
            i += len(clean)
        return tokens

    def peek(self):
        return self.tokens[self.i] if self.i < len(self.tokens) else None

    def take(self, expected=None):
        if self.i >= len(self.tokens):
            raise RepositoryError('Turtle 意外结束。')
        token = self.tokens[self.i]; self.i += 1
        if expected is not None and token != expected:
            raise RepositoryError('Turtle 预期 ' + expected + '，实际为 ' + token[:80])
        return token

    @staticmethod
    def unescape(text):
        escapes = {'t': '\t', 'b': '\b', 'n': '\n', 'r': '\r', 'f': '\f', '"': '"', "'": "'", '\\': '\\'}
        def replace(match):
            value = match[1]
            if value.startswith(('u', 'U')):
                try:
                    return chr(int(value[1:], 16))
                except ValueError as exc:
                    raise RepositoryError('Turtle Unicode 转义无效。') from exc
            if value not in escapes:
                raise RepositoryError('Turtle 不支持的字符串转义：\\' + value)
            return escapes[value]
        return re.sub(r'\\(u[0-9A-Fa-f]{4}|U[0-9A-Fa-f]{8}|.)', replace, text)

    def iri(self, token):
        if token.startswith('<'):
            return urljoin(self.base, self.unescape(token[1:-1]))
        if token.startswith('_:'):
            return self.graph.blank(token)
        if ':' not in token:
            raise RepositoryError('Turtle 标识不是 IRI／已声明前缀：' + token[:80])
        prefix, suffix = token.split(':', 1)
        if prefix not in self.prefixes:
            raise RepositoryError('Turtle 使用未声明的前缀：' + prefix)
        if '\\' in suffix:
            raise RepositoryError('暂不支持 Turtle 转义的局部名称。')
        return self.prefixes[prefix] + suffix

    def term(self, depth=0, subject=False):
        if depth > 64:
            raise RepositoryError('Turtle 嵌套超过64层。')
        token = self.take()
        if token == '[':
            node = self.graph.blank()
            if self.peek() != ']':
                self.predicates(node, depth + 1)
            self.take(']')
            return _iri(node)
        if token == '(':
            values = []
            while self.peek() != ')':
                values.append(self.term(depth + 1))
            self.take(')')
            return self.graph.collection(values)
        if token.startswith(('"', "'")):
            if subject:
                raise RepositoryError('Turtle 主语不能是字面值。')
            quote = token[0] * (3 if token.startswith(token[0] * 3) else 1)
            text = self.unescape(token[len(quote):-len(quote)])
            datatype = language = None
            if self.peek() and self.peek().startswith('@'):
                language = self.take()[1:]
                if not re.fullmatch(r'[A-Za-z]+(?:-[A-Za-z0-9]+)*', language):
                    raise RepositoryError('Turtle 语言标签无效。')
            elif self.peek() == '^^':
                self.take(); datatype = self.iri(self.take())
            return _literal(text, datatype, language)
        if token in {'true', 'false'}:
            return _literal(token, XSD + 'boolean')
        if re.fullmatch(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?', token):
            return _literal(token, XSD + ('double' if re.search('[eE]', token) else 'decimal' if '.' in token else 'integer'))
        return _iri(self.iri(token))

    def predicates(self, subject, depth=0):
        while True:
            predicate_token = self.take()
            predicate = RDF + 'type' if predicate_token == 'a' else self.iri(predicate_token)
            while True:
                self.graph.add(subject, predicate, self.term(depth + 1))
                if self.peek() != ',':
                    break
                self.take(',')
            if self.peek() != ';':
                return
            self.take(';')
            if self.peek() in {'.', ']'}:
                return

    def parse(self):
        while self.peek() is not None:
            token = self.peek()
            if token.lower() in {'@prefix', 'prefix'}:
                directive = self.take()
                name = self.take()
                if not name.endswith(':'):
                    raise RepositoryError('Turtle 前缀声明无效。')
                value = self.take()
                if not value.startswith('<'):
                    raise RepositoryError('Turtle 前缀必须是 IRI。')
                self.prefixes[name[:-1]] = self.iri(value)
                if directive.startswith('@'):
                    self.take('.')
            elif token.lower() in {'@base', 'base'}:
                directive = self.take(); self.base = self.iri(self.take())
                if directive.startswith('@'):
                    self.take('.')
            else:
                subject = self.term(subject=True)
                if subject['type'] not in {'iri', 'bnode'}:
                    raise RepositoryError('Turtle 主语必须是资源。')
                if self.peek() != '.':
                    self.predicates(subject['value'])
                self.take('.')


def _rdfxml(data, url, graph):
    if re.search(br'<!\s*(?:DOCTYPE|ENTITY)', data, re.I):
        raise RepositoryError('RDF/XML 不接受 DTD 或外部实体。')
    try:
        root = ET.fromstring(data)
    except ET.ParseError as exc:
        raise RepositoryError('RDF/XML 无法解析：' + str(exc)) from exc

    def iri_tag(tag):
        if not tag.startswith('{'):
            raise RepositoryError('RDF/XML 元素缺少命名空间。')
        namespace, name = tag[1:].split('}', 1)
        return namespace + name

    def node(element, base, language=None, depth=0):
        if depth > 64:
            raise RepositoryError('RDF/XML 嵌套超过64层。')
        base = urljoin(base, element.get('{' + XML + '}base', ''))
        language = element.get('{' + XML + '}lang', language)
        identities = [name for name in ['about', 'ID', 'nodeID'] if element.get('{' + RDF + '}' + name) is not None]
        if len(identities) > 1:
            raise RepositoryError('RDF/XML 节点有多个身份属性。')
        if 'about' in identities:
            subject = urljoin(base, element.get('{' + RDF + '}about'))
        elif 'ID' in identities:
            subject = urldefrag(base)[0] + '#' + element.get('{' + RDF + '}ID')
        else:
            subject = graph.blank(element.get('{' + RDF + '}nodeID'))
        typ = iri_tag(element.tag)
        if typ != RDF + 'Description':
            graph.add(subject, RDF + 'type', _iri(typ))
        for attribute, value in element.attrib.items():
            if attribute.startswith('{' + XML + '}') or attribute in {'{' + RDF + '}' + k for k in ['about', 'ID', 'nodeID']}:
                continue
            if attribute == '{' + RDF + '}type':
                graph.add(subject, RDF + 'type', _iri(urljoin(base, value)))
            elif attribute.startswith('{' + RDF + '}'):
                raise RepositoryError('不支持的 RDF/XML 节点属性：' + attribute)
            else:
                graph.add(subject, iri_tag(attribute), _literal(value, language=language))
        properties(subject, element, base, language, depth)
        return subject

    def properties(subject, element, base, language, depth):
        sequence = 0
        for prop in element:
            propbase = urljoin(base, prop.get('{' + XML + '}base', ''))
            proplang = prop.get('{' + XML + '}lang', language)
            pred = iri_tag(prop.tag)
            if pred == RDF + 'li':
                sequence += 1; pred = RDF + '_' + str(sequence)
            attributes = set(prop.attrib) - {'{' + XML + '}base', '{' + XML + '}lang', '{' + RDF + '}resource', '{' + RDF + '}nodeID', '{' + RDF + '}parseType', '{' + RDF + '}datatype'}
            if attributes:
                raise RepositoryError('暂不支持 RDF/XML property 属性：' + ','.join(sorted(attributes)))
            mode = prop.get('{' + RDF + '}parseType')
            if mode == 'Resource':
                obj = graph.blank(); graph.add(subject, pred, _iri(obj))
                properties(obj, prop, propbase, proplang, depth + 1)
            elif mode == 'Collection':
                graph.add(subject, pred, graph.collection([_iri(node(child, propbase, proplang, depth + 1)) for child in prop]))
            elif mode:
                raise RepositoryError('暂不支持 RDF/XML parseType=' + mode)
            elif prop.get('{' + RDF + '}resource') is not None:
                if len(prop) or (prop.text or '').strip():
                    raise RepositoryError('RDF/XML resource 属性不能同时带内容。')
                graph.add(subject, pred, _iri(urljoin(propbase, prop.get('{' + RDF + '}resource'))))
            elif prop.get('{' + RDF + '}nodeID') is not None:
                graph.add(subject, pred, _iri(graph.blank(prop.get('{' + RDF + '}nodeID'))))
            elif len(prop):
                if len(prop) != 1 or (prop.text or '').strip() or (prop[0].tail or '').strip():
                    raise RepositoryError('RDF/XML property 包含不支持的混合内容。')
                graph.add(subject, pred, _iri(node(prop[0], propbase, proplang, depth + 1)))
            else:
                graph.add(subject, pred, _literal(prop.text or '', prop.get('{' + RDF + '}datatype'), proplang))
    base = urljoin(url, root.get('{' + XML + '}base', ''))
    language = root.get('{' + XML + '}lang')
    if iri_tag(root.tag) == RDF + 'RDF':
        for child in root:
            node(child, base, language)
    else:
        node(root, base, language)


class HtmlCatalogue(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.scripts, self.links, self.current = [], [], None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'script' and attrs.get('type', '').lower().split(';')[0] == 'application/ld+json':
            self.current = []
        if tag in {'link', 'a'} and 'alternate' in attrs.get('rel', '').lower().split() and attrs.get('type', '').lower().split(';')[0] in {'application/ld+json', 'application/rdf+xml', 'text/turtle', 'application/json'}:
            if attrs.get('href'):
                self.links.append(attrs['href'])

    def handle_data(self, data):
        if self.current is not None:
            self.current.append(data)

    def handle_endtag(self, tag):
        if tag == 'script' and self.current is not None:
            self.scripts.append(''.join(self.current)); self.current = None


def _canonical(triples):
    unique = {_dump(t): t for t in triples}
    triples = list(unique.values())
    blanks = {t['subject'] for t in triples if t['subject'].startswith('_:')} | {t['object']['value'] for t in triples if t['object']['type'] == 'bnode'}
    colors = {b: '' for b in blanks}
    adjacency = defaultdict(list)
    for t in triples:
        if t['subject'] in blanks:
            adjacency[t['subject']].append(('out', t['predicate'], t['object']))
        if t['object']['type'] == 'bnode':
            adjacency[t['object']['value']].append(('in', t['predicate'], _iri(t['subject'])))
    for _ in range(12):
        updated = {}
        for b in blanks:
            values = []
            for direction, pred, obj in adjacency[b]:
                ref = {'type': 'bnode', 'value': colors[obj['value']]} if obj['type'] == 'bnode' else obj
                values.append(_dump([direction, pred, ref]))
            updated[b] = _hash(_dump(sorted(values)).encode())
        colors = updated
    groups = defaultdict(list)
    for b, color in colors.items():
        groups[color].append(b)
    groups = [groups[c] for c in sorted(groups)]
    possibilities = math.prod(math.factorial(len(g)) for g in groups)
    if possibilities > 20000:
        # Large sets of indistinguishable leaf nodes are common and permutation
        # invariant. Any non-trivial unresolved graph is rejected, not misreported.
        for group in groups:
            if len(group) <= 1:
                continue
            descriptions = []
            for b in group:
                descriptions.append(sorted(_dump([d, p, o if o['type'] != 'bnode' else {'type': 'bnode', 'value': colors[o['value']] }]) for d, p, o in adjacency[b]))
            if any(d != descriptions[0] for d in descriptions) or any(o['type'] == 'bnode' for b in group for _, _, o in adjacency[b]):
                raise RepositoryError('目录包含无法在限制内规范化的复杂对称空节点；未静默忽略。')
        permutations = [iter([tuple(g)]) for g in groups]
    else:
        permutations = [itertools.permutations(g) for g in groups]
    best = None
    for arrangement in itertools.product(*permutations):
        labels = {b: '_:c' + colors[b] + '_' + str(i) for group in arrangement for i, b in enumerate(group)}
        output = []
        for t in triples:
            obj = dict(t['object'])
            if obj['type'] == 'bnode':
                obj['value'] = labels[obj['value']]
            output.append({'subject': labels.get(t['subject'], t['subject']), 'predicate': t['predicate'], 'object': obj})
        representation = _dump(sorted(output, key=_dump))
        if best is None or representation < best:
            best = representation
    return json.loads(best or '[]')


def _version_list(triples):
    versions = set()
    for t in triples:
        values = [t['subject']] if not t['subject'].startswith('_:') else []
        if t['object']['type'] == 'iri' or t['predicate'] in {OWL + 'versionInfo', DCAT + 'version', 'http://www.w3.org/2002/07/owl#versionIRI'}:
            values.append(t['object']['value'])
        for value in values:
            versions.update(re.findall(r'(?<![\w.])(\d+\.\d+\.\d+(?:[-+][A-Za-z0-9.-]+)?)(?![\w.])', value))
    return sorted(versions, key=lambda v: (tuple(int(x) for x in v.split('-', 1)[0].split('+', 1)[0].split('.')), v))


def inspect_repository(fetch, spec, opts=None):
    opts = dict(opts or {})
    limits = {k: int(spec.get(k, opts.get(k, v))) for k, v in DEFAULTS.items()}
    if any(v <= 0 for v in limits.values()):
        raise RepositoryError('目录抓取限制必须是正整数。')
    source = spec.get('source_url', spec.get('url'))
    if not source:
        raise RepositoryError('语义仓库未配置 source_url。')
    checked_url(source)
    documents, cache = [], {}
    total = 0
    graph = Graph(source, limits['max_triples'])
    queue = deque([(urldefrag(source)[0], 0, False)])
    visited = set()

    def load(url, depth, context_only=False):
        nonlocal total
        url = urldefrag(url)[0]
        checked_url(url)
        if url in cache:
            return cache[url]
        if depth > limits['max_depth']:
            raise RepositoryError('目录链接深度超过上限，未截断后当作完整目录。')
        if len(documents) >= limits['max_documents']:
            raise RepositoryError('目录文件数量超过上限，未截断后当作完整目录。')
        kwargs = {k: opts[k] for k in ['timeout', 'attempts'] if k in opts}
        body, headers, final = fetch(url, limit=limits['max_document_bytes'], accept=ACCEPT, **kwargs)
        checked_url(final)
        if not isinstance(body, bytes) or not body:
            raise RepositoryError('目录响应为空或不是二进制内容。')
        if len(body) > limits['max_document_bytes']:
            raise RepositoryError('单个目录文件超过大小上限。')
        total += len(body)
        if total > limits['max_total_bytes']:
            raise RepositoryError('目录响应累计超过大小上限。')
        content_type = next((v.split(';')[0].lower().strip() for k, v in headers.items() if k.lower() == 'content-type'), '')
        try:
            text = body.decode('utf-8-sig')
        except UnicodeDecodeError as exc:
            raise RepositoryError('目录文本不是受支持的 UTF-8 编码。') from exc
        entry = {'url': final, 'requested_url': url, 'sha256': _hash(body), 'body': body, 'format': ''}
        documents.append(entry)
        cache[url] = cache[urldefrag(final)[0]] = (body, content_type, final, entry)
        return cache[url]

    def parse(body, typ, url, entry, depth, context_only=False):
        if not context_only:
            graph.document_scope = _hash(urldefrag(url)[0].encode())[:12]
        text = body.decode('utf-8-sig')
        stripped = text.lstrip()
        if typ in {'text/html', 'application/xhtml+xml'} or stripped.lower().startswith(('<!doctype html', '<html')):
            if context_only:
                raise RepositoryError('远程 JSON-LD 上下文返回 HTML。')
            entry['format'] = 'html'
            parser = HtmlCatalogue(); parser.feed(text)
            if not parser.scripts and not parser.links:
                raise RepositoryError('仓库返回 HTML，但没有明确的 JSON-LD 数据或机器目录 alternate 链接。')
            for script in parser.scripts:
                try:
                    value = json.loads(script)
                except (ValueError, RecursionError) as exc:
                    raise RepositoryError('HTML 内嵌 JSON-LD 无法解析。') from exc
                _jsonld(value, url, graph, lambda remote: context(remote, depth + 1))
            for link in parser.links:
                queue.append((urljoin(url, link), depth + 1, False))
        elif typ in {'application/ld+json', 'application/json'} or stripped.startswith(('{', '[')):
            entry['format'] = 'jsonld'
            try:
                value = json.loads(text)
            except (ValueError, RecursionError) as exc:
                raise RepositoryError('目录 JSON-LD 无法解析。') from exc
            if context_only:
                return value
            _jsonld(value, url, graph, lambda remote: context(remote, depth + 1))
        elif typ in {'application/rdf+xml', 'application/xml', 'text/xml'} or stripped.startswith('<?xml') or re.match(r'<(?:rdf:)?RDF\b', stripped):
            if context_only:
                raise RepositoryError('远程 JSON-LD 上下文不是 JSON。')
            entry['format'] = 'rdfxml'; _rdfxml(body, url, graph)
        elif typ in {'text/turtle', 'application/x-turtle', 'application/turtle', 'application/n-triples', 'text/plain', ''}:
            if context_only:
                raise RepositoryError('远程 JSON-LD 上下文不是 JSON。')
            entry['format'] = 'turtle'; Turtle(text, url, graph).parse()
        else:
            raise RepositoryError('仓库返回不支持的目录格式：' + typ)
        return None

    def context(url, depth):
        body, typ, final, entry = load(url, depth, True)
        return parse(body, typ, final, entry, depth, True)

    while queue:
        requested, depth, _ = queue.popleft()
        checked_url(requested)
        requested = urldefrag(requested)[0]
        if requested in visited:
            continue
        body, typ, final, entry = load(requested, depth)
        visited.add(requested); visited.add(urldefrag(final)[0])
        parse(body, typ, final, entry, depth)
        structural = (FOLLOW - {DCT + 'isPartOf', DCT + 'related'}) | {DCAT + 'distribution', DCAT + 'downloadURL', DCAT + 'accessURL'}
        described = {t['subject'] for t in graph.triples if t['predicate'] in structural}
        for t in graph.triples:
            if t['predicate'] not in FOLLOW or t['object']['type'] != 'iri':
                continue
            target = t['object']['value']
            if target in described:
                continue
            target = urldefrag(target)[0]
            checked_url(target)
            if target not in visited and not any(q[0] == target for q in queue):
                queue.append((target, depth + 1, False))
    if not any(t['predicate'] in INTERESTING or (t['predicate'] == RDF + 'type' and t['object']['value'] in {DCAT + 'Catalog', DCAT + 'Dataset'}) for t in graph.triples):
        raise RepositoryError('未识别到 DCAT 目录／数据集信息，不能当作有效仓库基线。')
    normalized = _canonical(graph.triples)
    inventory = {'triples': normalized, 'versions': _version_list(normalized),
                 'document_urls': sorted({d['url'] for d in documents})}
    return {'source_url': source, 'documents': documents, 'inventory': inventory,
            'versions': inventory['versions'], 'signature': _hash(_dump(inventory).encode()),
            'total_bytes': total, 'triple_count': len(normalized),
            'method': '标准库DCAT目录解析与受限显式链接跟进；不猜测地址，不证明模型兼容性。'}


def compare_repository(old_inventory, new_inventory):
    old = old_inventory.get('triples', [])
    new = new_inventory.get('triples', [])
    old_keys, new_keys = {_dump(t) for t in old}, {_dump(t) for t in new}
    changed = _dump(old_inventory) != _dump(new_inventory)
    groups = defaultdict(lambda: [[], []])
    for i, values in enumerate([old, new]):
        for t in values:
            groups[t['subject'], t['predicate']][i].append(t['object'])
    labels = {'hasVersion': '发布版本列表', 'hasPart': '资源组成', 'dataset': '数据集目录',
              'distribution': '分发资源', 'downloadURL': '下载地址', 'accessURL': '访问地址',
              'versionInfo': '版本信息', 'modified': '修改时间', 'isPartOf': '所属目录', 'related': '关联资源'}
    changes = []
    for (subject, predicate), pair in sorted(groups.items()):
        before, after = [sorted(values, key=_dump) for values in pair]
        if before == after:
            continue
        label = predicate.rsplit('#', 1)[-1].rsplit('/', 1)[-1]
        changes.append({'path': subject + ' / ' + label, 'rule': labels.get(label, label) + '变化',
                        'old': before, 'new': after,
                        'impact': '官方目录元数据变化；需结合对应发布资源核对实际模型影响。',
                        'severity': 'medium' if predicate in INTERESTING else 'info'})
    if old_inventory.get('document_urls') != new_inventory.get('document_urls'):
        changes.append({'path': '目录来源文档', 'rule': '显式目录链接变化',
                        'old': old_inventory.get('document_urls', []), 'new': new_inventory.get('document_urls', []),
                        'impact': '来源目录链接发生变化，不直接代表字段定义已改变。', 'severity': 'info'})
    total = len(changes)
    return {'changed': changed, 'summary': f'官方语义仓库目录发现{total}项元数据变化。' if changed else '官方语义仓库目录未发现变化。',
            'severity': 'medium' if any(c['severity'] == 'medium' for c in changes) else 'info',
            'changes': changes[:500], 'versions_before': old_inventory.get('versions', []),
            'versions_after': new_inventory.get('versions', []),
            'counts': {'triples_added': len(new_keys - old_keys), 'triples_removed': len(old_keys - new_keys),
                       'total_changes': total, 'truncated_changes': max(0, total - 500)}}
