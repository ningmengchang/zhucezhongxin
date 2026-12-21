"""DCAT fixtures are synthetic parser cases, never claims about the live site."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from watchlib.repository import RepositoryError, inspect_repository, compare_repository

URL = 'https://repository.product-passport.ec.europa.eu/'
CHILD = URL + 'product/batteries'
RELEASE = URL + 'product/batteries/releases/1.1.0'
DOWNLOAD = URL + 'assets/batteries.schema.json'
DCAT = 'http://www.w3.org/ns/dcat#'
DCT = 'http://purl.org/dc/terms/'
OWL = 'http://www.w3.org/2002/07/owl#'
CONTEXT = {'dcat': DCAT, 'dct': DCT, 'owl': OWL}
SPEC = {'key': 'repository', 'title': 'Official semantic repository', 'kind': 'repository_catalog', 'source_url': URL}


class Fetch:
    def __init__(self, entries):
        self.entries = entries
        self.calls = []

    def __call__(self, url, **kwargs):
        self.calls.append((url, kwargs))
        value = self.entries[url]
        if isinstance(value, BaseException):
            raise value
        content, content_type = value
        body = content if isinstance(content, bytes) else json.dumps(content).encode() if isinstance(content, (list, dict)) else content.encode()
        return body, {'Content-Type': content_type}, url


def inspect(body, typ='application/ld+json', **options):
    fetch = Fetch({URL: (body, typ)})
    result = inspect_repository(fetch, SPEC, options)
    return result, fetch


def inline_catalogue(version='1.0.0'):
    return {'@context': CONTEXT, '@id': URL, '@type': 'dcat:Catalog',
            'dcat:dataset': {'@id': CHILD, '@type': 'dcat:Dataset', 'owl:versionInfo': version,
                             'dcat:distribution': {'@id': '_:distribution', 'dcat:downloadURL': {'@id': DOWNLOAD}}}}


class RepositoryTests(unittest.TestCase):
    def test_jsonld_catalogue_retains_versions_distribution_and_original_bytes(self):
        result, fetch = inspect(inline_catalogue())
        self.assertEqual(result['versions'], ['1.0.0'])
        self.assertEqual(len(fetch.calls), 1)
        self.assertEqual(len(result['documents']), 1)
        self.assertIsInstance(result['documents'][0]['body'], bytes)
        self.assertEqual(result['documents'][0]['format'], 'jsonld')
        self.assertTrue(any(t['predicate'] == DCAT + 'downloadURL' and t['object']['value'] == DOWNLOAD for t in result['inventory']['triples']))

    def test_jsonld_key_order_and_blank_node_label_do_not_make_false_update(self):
        first = inline_catalogue()
        second = {key: first[key] for key in reversed(list(first))}
        second = deepcopy(second)
        second['dcat:dataset']['dcat:distribution']['@id'] = '_:different-label'
        a, _ = inspect(first)
        b, _ = inspect(second)
        self.assertEqual(a['signature'], b['signature'])
        self.assertFalse(compare_repository(a['inventory'], b['inventory'])['changed'])

    def test_turtle_prefix_and_triple_order_normalization(self):
        one = f'''@prefix dcat: <{DCAT}> .
@prefix dct: <{DCT}> .
@prefix owl: <{OWL}> .
<{URL}> a dcat:Catalog; dcat:dataset <{CHILD}> .
<{CHILD}> a dcat:Dataset; owl:versionInfo "1.0.0"; dcat:distribution [ dcat:downloadURL <{DOWNLOAD}> ] .'''
        two = f'''PREFIX c: <{DCAT}>
PREFIX o: <{OWL}>
<{CHILD}> c:distribution _:other; o:versionInfo "1.0.0"; a c:Dataset .
_:other c:downloadURL <{DOWNLOAD}> .
<{URL}> c:dataset <{CHILD}>; a c:Catalog .'''
        a, _ = inspect(one, 'text/turtle')
        b, _ = inspect(two, 'text/turtle')
        self.assertEqual(a['signature'], b['signature'])
        self.assertEqual(a['versions'], ['1.0.0'])

    def test_rdfxml_named_nodes_and_nested_distribution(self):
        body = f'''<?xml version="1.0"?><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns:dcat="{DCAT}" xmlns:owl="{OWL}" xmlns:dct="{DCT}">
<dcat:Catalog rdf:about="{URL}"><dcat:dataset><dcat:Dataset rdf:about="{CHILD}"><owl:versionInfo>1.0.0</owl:versionInfo><dct:modified rdf:datatype="http://www.w3.org/2001/XMLSchema#date">2026-11-13</dct:modified><dcat:distribution rdf:parseType="Resource"><dcat:downloadURL rdf:resource="{DOWNLOAD}"/></dcat:distribution></dcat:Dataset></dcat:dataset></dcat:Catalog></rdf:RDF>'''
        result, fetch = inspect(body, 'application/rdf+xml')
        self.assertEqual(result['versions'], ['1.0.0'])
        self.assertEqual(len(fetch.calls), 1)
        self.assertEqual(result['documents'][0]['format'], 'rdfxml')
        modified = next(t for t in result['inventory']['triples'] if t['predicate'] == DCT + 'modified')
        self.assertEqual(modified['object']['value'], '2026-11-13')
        self.assertEqual(modified['object']['datatype'], 'http://www.w3.org/2001/XMLSchema#date')

    def test_expanded_jsonld_graph_with_language_values(self):
        data = {'@graph': [{'@id': URL, '@type': [DCAT + 'Catalog'], DCT + 'title': [{'@value': '目录', '@language': 'zh-CN'}],
                            DCAT + 'distribution': [{'@id': '_:d'}]},
                           {'@id': '_:d', DCAT + 'accessURL': [{'@id': DOWNLOAD}]}]}
        result, _ = inspect(data)
        literal = next(t['object'] for t in result['inventory']['triples'] if t['predicate'] == DCT + 'title')
        self.assertEqual(literal['language'], 'zh-cn')

    def test_graph_included_dataset_assertions_are_not_silently_dropped(self):
        data = {'@context': CONTEXT,
                '@graph': [{'@id': URL, '@type': 'dcat:Catalog'}],
                '@included': [{'@id': CHILD, '@type': 'dcat:Dataset', 'owl:versionInfo': '1.1.0',
                               'dcat:downloadURL': {'@id': DOWNLOAD}}]}
        result, _ = inspect(data)
        self.assertEqual(result['versions'], ['1.1.0'])
        self.assertTrue(any(t['subject'] == CHILD and t['predicate'] == OWL + 'versionInfo'
                            for t in result['inventory']['triples']))

    def test_blank_labels_are_document_local_and_renaming_does_not_change_inventory(self):
        def snapshots(root_label, child_label):
            root = {'@context': CONTEXT, '@id': URL, '@type': 'dcat:Catalog',
                    'dcat:dataset': {'@id': CHILD},
                    'dcat:distribution': {'@id': root_label, 'dcat:downloadURL': {'@id': URL + 'assets/root.json'}}}
            child = {'@context': CONTEXT, '@id': CHILD, '@type': 'dcat:Dataset',
                     'dcat:distribution': {'@id': child_label, 'dcat:downloadURL': {'@id': URL + 'assets/child.json'}}}
            fetch = Fetch({URL: (root, 'application/ld+json'), CHILD: (child, 'application/ld+json')})
            return inspect_repository(fetch, SPEC)
        shared = snapshots('_:b0', '_:b0')
        renamed = snapshots('_:root0', '_:child0')
        self.assertEqual(shared['signature'], renamed['signature'])
        self.assertFalse(compare_repository(shared['inventory'], renamed['inventory'])['changed'])
        distributions = [t['object']['value'] for t in shared['inventory']['triples'] if t['predicate'] == DCAT + 'distribution']
        self.assertEqual(len(set(distributions)), 2)

    def test_declared_version_link_followed_with_limits_and_accept_header(self):
        root = {'@context': CONTEXT, '@id': URL, '@type': 'dcat:Catalog', 'dcat:hasVersion': {'@id': RELEASE}}
        child = {'@context': CONTEXT, '@id': RELEASE, '@type': 'dcat:Dataset', 'owl:versionInfo': '1.1.0',
                 'dcat:distribution': {'dcat:downloadURL': {'@id': DOWNLOAD}}}
        fetch = Fetch({URL: (root, 'application/ld+json'), RELEASE: (child, 'application/ld+json')})
        result = inspect_repository(fetch, SPEC, {'timeout': 4, 'attempts': 1})
        self.assertEqual([url for url, _ in fetch.calls], [URL, RELEASE])
        self.assertEqual(result['versions'], ['1.1.0'])
        self.assertEqual(fetch.calls[1][1]['timeout'], 4)
        self.assertIn('application/ld+json', fetch.calls[1][1]['accept'])
        self.assertNotIn(DOWNLOAD, [url for url, _ in fetch.calls])

    def test_title_only_inline_summary_does_not_hide_dataset_version_catalogue(self):
        root = {'@context': CONTEXT, '@id': URL, '@type': 'dcat:Catalog',
                'dcat:dataset': {'@id': CHILD, '@type': 'dcat:Dataset', 'dct:title': 'Battery summary'}}
        child = {'@context': CONTEXT, '@id': CHILD, '@type': 'dcat:Dataset', 'dcat:hasVersion': {'@id': RELEASE}}
        release = {'@context': CONTEXT, '@id': RELEASE, 'owl:versionInfo': '1.1.0', 'dcat:downloadURL': {'@id': DOWNLOAD}}
        fetch = Fetch({URL: (root, 'application/ld+json'), CHILD: (child, 'application/ld+json'), RELEASE: (release, 'application/ld+json')})
        result = inspect_repository(fetch, SPEC)
        self.assertEqual([u for u, _ in fetch.calls], [URL, CHILD, RELEASE])
        self.assertEqual(result['versions'], ['1.1.0'])

    def test_title_and_parent_link_shell_still_reads_forward_version_catalogue(self):
        root = {'@context': CONTEXT, '@id': URL, '@type': 'dcat:Catalog',
                'dcat:dataset': {'@id': CHILD, '@type': 'dcat:Dataset', 'dct:title': 'Battery summary',
                                  'dct:isPartOf': {'@id': URL}, 'dct:related': {'@id': URL}}}
        child = {'@context': CONTEXT, '@id': CHILD, 'dcat:hasVersion': {'@id': RELEASE}}
        release = {'@context': CONTEXT, '@id': RELEASE, 'owl:versionInfo': '1.1.0', 'dcat:downloadURL': {'@id': DOWNLOAD}}
        fetch = Fetch({URL: (root, 'application/ld+json'), CHILD: (child, 'application/ld+json'), RELEASE: (release, 'application/ld+json')})
        result = inspect_repository(fetch, SPEC)
        self.assertEqual([u for u, _ in fetch.calls], [URL, CHILD, RELEASE])
        self.assertEqual(result['versions'], ['1.1.0'])

    def test_description_version_examples_do_not_become_catalogue_release_versions(self):
        data = inline_catalogue()
        data['dct:description'] = 'Example release 9.9.9, printed on 2026.10.30'
        result, _ = inspect(data)
        self.assertEqual(result['versions'], ['1.0.0'])

    def test_html_explicit_machine_alternate_is_discovered_without_guessing(self):
        alt = URL + 'catalog.jsonld'
        html = f'<!doctype html><html><head><link rel="alternate" type="application/ld+json" href="{alt}"></head></html>'
        fetch = Fetch({URL: (html, 'text/html'), alt: (inline_catalogue(), 'application/ld+json')})
        result = inspect_repository(fetch, SPEC)
        self.assertEqual([u for u, _ in fetch.calls], [URL, alt])
        self.assertEqual(result['documents'][0]['format'], 'html')
        self.assertEqual(result['versions'], ['1.0.0'])

    def test_html_embedded_jsonld_supported_but_html_without_catalogue_rejected(self):
        html = '<html><script type="application/ld+json">' + json.dumps(inline_catalogue()) + '</script></html>'
        result, _ = inspect(html, 'text/html')
        self.assertEqual(result['versions'], ['1.0.0'])
        with self.assertRaisesRegex(RepositoryError, '没有明确'):
            inspect('<html><h1>Registry launching soon</h1></html>', 'text/html')

    def test_remote_context_only_follows_explicit_official_https_link(self):
        ctxurl = URL + 'context.jsonld'
        data = inline_catalogue(); data['@context'] = ctxurl
        fetch = Fetch({URL: (data, 'application/ld+json'), ctxurl: ({'@context': CONTEXT}, 'application/ld+json')})
        result = inspect_repository(fetch, SPEC)
        self.assertEqual(result['versions'], ['1.0.0'])
        self.assertEqual(len(fetch.calls), 2)

    def test_non_official_links_and_insecure_redirects_are_rejected(self):
        for target in ['https://attacker.example/catalog', 'http://repository.product-passport.ec.europa.eu/catalog', 'https://ec.europa.eu.evil.example/catalog']:
            root = {'@context': CONTEXT, '@id': URL, '@type': 'dcat:Catalog', 'dcat:hasVersion': {'@id': target}}
            fetch = Fetch({URL: (root, 'application/ld+json')})
            with self.subTest(target=target), self.assertRaises(ValueError):
                inspect_repository(fetch, SPEC)
            self.assertEqual(len(fetch.calls), 1)
        def redirect(url, **kwargs):
            return b'{}', {'Content-Type': 'application/ld+json'}, 'https://attacker.example/catalog'
        self.assertRaises(ValueError, inspect_repository, redirect, SPEC)

    def test_depth_document_and_byte_limits_fail_instead_of_partial_baseline(self):
        root = {'@context': CONTEXT, '@id': URL, '@type': 'dcat:Catalog', 'dcat:hasVersion': {'@id': RELEASE}}
        child = inline_catalogue()
        for options in [{'max_documents': 1}, {'max_document_bytes': 20}, {'max_total_bytes': 20}]:
            fetch = Fetch({URL: (root, 'application/ld+json'), RELEASE: (child, 'application/ld+json')})
            with self.subTest(options=options), self.assertRaises(RepositoryError):
                inspect_repository(fetch, SPEC, options)
        root2 = deepcopy(root)
        child2 = {'@context': CONTEXT, '@id': RELEASE, 'dcat:hasVersion': {'@id': CHILD}}
        fetch = Fetch({URL: (root2, 'application/ld+json'), RELEASE: (child2, 'application/ld+json')})
        self.assertRaises(RepositoryError, inspect_repository, fetch, SPEC, {'max_depth': 1})

    def test_child_download_failure_propagates_and_never_returns_partial_inventory(self):
        root = {'@context': CONTEXT, '@id': URL, '@type': 'dcat:Catalog', 'dcat:hasVersion': {'@id': RELEASE}}
        fetch = Fetch({URL: (root, 'application/ld+json'), RELEASE: TimeoutError('TLS timeout fixture')})
        self.assertRaises(TimeoutError, inspect_repository, fetch, SPEC)

    def test_child_http_200_plain_json_error_cannot_become_successful_catalogue(self):
        turtle = f'@prefix dcat: <{DCAT}> . <{URL}> a dcat:Catalog; dcat:dataset <{CHILD}> .'
        fetch = Fetch({URL: (turtle, 'text/turtle'),
                       CHILD: ({'error': 'Service temporarily unavailable', 'code': 503}, 'application/json')})
        with self.assertRaisesRegex(RepositoryError, '未映射'):
            inspect_repository(fetch, SPEC)
        self.assertEqual([url for url, _ in fetch.calls], [URL, CHILD])

    def test_unsupported_turtle_jsonld_and_dtd_raise_explicit_errors(self):
        cases = [('GRAPH <x> { <a> <b> <c> . }', 'text/turtle'),
                 ({'@context': CONTEXT, '@id': URL, '@reverse': {'dcat:dataset': {'@id': CHILD}}}, 'application/ld+json'),
                 ('<!DOCTYPE rdf:RDF [<!ENTITY x "expanded">]><rdf:RDF/>', 'application/rdf+xml')]
        for body, typ in cases:
            with self.subTest(typ=typ), self.assertRaises(RepositoryError):
                inspect(body, typ)

    def test_prefixes_are_required_and_invalid_json_cannot_be_a_catalogue(self):
        self.assertRaises(RepositoryError, inspect, '<https://example.org/> a dcat:Catalog .', 'text/turtle')
        self.assertRaises(RepositoryError, inspect, b'{"@graph":', 'application/ld+json')
        self.assertRaises(RepositoryError, inspect, {'message': 'access denied'}, 'application/json')

    def test_dcat_version_change_is_reported_with_before_after_values(self):
        a, _ = inspect(inline_catalogue('1.0.0'))
        b, _ = inspect(inline_catalogue('1.1.0'))
        diff = compare_repository(a['inventory'], b['inventory'])
        self.assertTrue(diff['changed'])
        self.assertEqual(diff['versions_before'], ['1.0.0'])
        self.assertEqual(diff['versions_after'], ['1.1.0'])
        self.assertTrue(any(c['rule'] == '版本信息变化' for c in diff['changes']))
        self.assertEqual(diff['severity'], 'medium')

    def test_same_document_fragment_and_catalogue_cycle_do_not_repeat_requests(self):
        data = {'@context': CONTEXT, '@id': URL, '@type': 'dcat:Catalog',
                'dcat:dataset': {'@id': URL + '#dataset', '@type': 'dcat:Dataset',
                                  'dct:isPartOf': {'@id': URL}, 'owl:versionInfo': '1.0.0'}}
        result, fetch = inspect(data)
        self.assertEqual(result['versions'], ['1.0.0'])
        self.assertEqual(len(fetch.calls), 1)

    def test_jsonld_language_map_and_turtle_collections_are_preserved(self):
        data = {'@context': {**CONTEXT, 'title': {'@id': 'dct:title', '@container': '@language'}},
                '@id': URL, '@type': 'dcat:Catalog', 'title': {'en': 'Catalogue', 'zh': '目录'}}
        result, _ = inspect(data)
        self.assertEqual(len([t for t in result['inventory']['triples'] if t['predicate'] == DCT + 'title']), 2)
        turtle = f'@prefix dcat: <{DCAT}> . <{URL}> a dcat:Catalog; dcat:version ("1.0.0" "1.1.0") .'
        result, _ = inspect(turtle, 'text/turtle')
        self.assertTrue(any(t['predicate'].endswith('#first') for t in result['inventory']['triples']))


if __name__ == '__main__':
    unittest.main()
