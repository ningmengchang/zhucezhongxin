"""Repository health, baseline safety and reporting across independent sources."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from test_monitor import CONFIG, FakeFetch, PAGE, page
from watchlib.monitor import check, source_states
from watchlib.storage import Store

REPO = 'https://repository.product-passport.ec.europa.eu/'


def catalog(version='1.0.0', indent=None):
    return json.dumps({'@context': {
        'dcat': 'http://www.w3.org/ns/dcat#',
        'owl': 'http://www.w3.org/2002/07/owl#'},
        '@id': REPO, '@type': 'dcat:Catalog', 'owl:versionInfo': version}, indent=indent).encode()


class RepositoryFetch(FakeFetch):
    def __init__(self):
        super().__init__()
        self.values[REPO] = catalog()

    def __call__(self, url, **kwargs):
        if url != REPO:
            return super().__call__(url, **kwargs)
        self.calls.append(url)
        value = self.values[url]
        if isinstance(value, BaseException):
            raise value
        return value, {'Content-Type': 'application/ld+json'}, url


class RepositoryMonitorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='dpp-repository-monitor-')
        self.store = Store(Path(self.temp.name) / 'data')
        self.config = deepcopy(CONFIG)
        self.config['repository'] = {'enabled': True, 'source_url': REPO}
        self.fetch = RepositoryFetch()

    def tearDown(self):
        self.temp.cleanup()

    def repository_state(self):
        return next(s for s in source_states(self.store, self.config)
                    if s['key'] == 'semantic_repository')

    def test_configured_source_is_pending_without_network_read(self):
        source = self.repository_state()
        self.assertEqual(source['status'], 'pending')
        self.assertFalse(source['has_baseline'])
        self.assertEqual(self.fetch.calls, [])

    def test_initial_failure_is_partial_not_no_updates_and_has_no_baseline(self):
        self.fetch.values[REPO] = ConnectionError('TLS EOF')
        run = check(self.store, self.config, self.fetch)
        source = self.repository_state()
        self.assertEqual(run['status'], 'partial')
        self.assertEqual(source['status'], 'error')
        self.assertFalse(source['has_baseline'])
        self.assertIn('TLS EOF', source['error'])
        self.assertIsNone(self.store.get('meta', 'repository:semantic_repository'))
        failures = [e for e in self.store.all('events') if e['kind'] == 'check_failed']
        self.assertEqual(len(failures), 1)
        self.assertIn(REPO, failures[0]['summary'])

    def test_first_success_builds_baseline_without_claiming_new_release(self):
        run = check(self.store, self.config, self.fetch)
        self.assertEqual(run['status'], 'baseline')
        source = self.repository_state()
        self.assertEqual(source['status'], 'baseline')
        self.assertTrue(source['has_baseline'])
        self.assertIn('1.0.0', source['versions'])
        self.assertEqual(source['document_count'], 1)
        event = next(e for e in self.store.all('events')
                     if e.get('artifact_key') == 'semantic_repository')
        self.assertEqual(event['kind'], 'new_resource')
        self.assertIn('不代表今天', event['summary'])
        snapshot = json.loads(self.store.read_blob(source['sha256']))
        self.assertEqual(self.store.read_blob(snapshot['documents'][0]['sha256']), catalog())

    def test_reformat_is_unchanged_but_version_change_creates_json_report(self):
        check(self.store, self.config, self.fetch)
        old_events = len(self.store.all('events'))
        self.fetch.values[REPO] = catalog(indent=2)
        check(self.store, self.config, self.fetch)
        self.assertEqual(self.repository_state()['status'], 'unchanged')
        self.assertEqual(len(self.store.all('events')), old_events)
        self.fetch.values[REPO] = catalog('1.1.0')
        run = check(self.store, self.config, self.fetch)
        self.assertEqual(run['status'], 'changed')
        source = self.repository_state()
        self.assertEqual(source['status'], 'changed')
        event = next(e for e in self.store.all('events')
                     if e.get('artifact_key') == 'semantic_repository' and e['kind'] == 'resource_changed')
        report = (self.store.directory / event['report_url'].lstrip('/')).read_text()
        self.assertIn(event['before_sha256'] + '.json', report)
        self.assertIn(event['after_sha256'] + '.json', report)
        self.assertNotIn(event['after_sha256'] + '.pdf', report)

    def test_failure_preserves_baseline_and_last_success_and_deduplicates(self):
        check(self.store, self.config, self.fetch)
        source = self.repository_state()
        baseline = self.store.get('meta', 'repository:semantic_repository')
        self.fetch.values[REPO] = ConnectionError('TLS EOF')
        check(self.store, self.config, self.fetch)
        check(self.store, self.config, self.fetch)
        failed = self.repository_state()
        self.assertEqual(failed['status'], 'error')
        self.assertEqual(failed['sha256'], source['sha256'])
        self.assertEqual(failed['last_success_at'], source['last_success_at'])
        self.assertTrue(failed['has_baseline'])
        self.assertEqual(self.store.get('meta', 'repository:semantic_repository'), baseline)
        self.assertEqual(len([e for e in self.store.all('events') if e['kind'] == 'check_failed']), 1)
        self.fetch.values[REPO] = catalog()
        check(self.store, self.config, self.fetch)
        self.assertEqual(self.repository_state()['status'], 'unchanged')
        self.assertIsNone(self.repository_state()['error'])

    def test_resource_page_failure_does_not_skip_repository(self):
        self.fetch.values[PAGE] = TimeoutError('page offline')
        run = check(self.store, self.config, self.fetch)
        self.assertEqual(run['status'], 'partial')
        self.assertIn(REPO, self.fetch.calls)
        self.assertEqual(self.repository_state()['status'], 'baseline')
        self.fetch.values[REPO] = TimeoutError('repository offline')
        run = check(self.store, self.config, self.fetch)
        self.assertEqual(run['status'], 'error')

    def test_catalog_parse_error_cannot_overwrite_previous_baseline(self):
        check(self.store, self.config, self.fetch)
        baseline = self.store.get('meta', 'repository:semantic_repository')
        self.fetch.values[REPO] = b'<html>Temporary gateway response</html>'
        run = check(self.store, self.config, self.fetch)
        self.assertEqual(run['status'], 'partial')
        self.assertEqual(self.store.get('meta', 'repository:semantic_repository'), baseline)

    def test_disabled_repository_makes_no_request_and_does_not_mask_status(self):
        self.config['repository']['enabled'] = False
        run = check(self.store, self.config, self.fetch)
        self.assertNotIn(REPO, self.fetch.calls)
        self.assertEqual([s['key'] for s in source_states(self.store, self.config)], ['resource_page'])
        self.assertNotEqual(run['status'], 'partial')


if __name__ == '__main__':
    unittest.main()
