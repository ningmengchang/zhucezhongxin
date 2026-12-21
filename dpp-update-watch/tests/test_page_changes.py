"""Precise per-document page changes using catalogue evidence only."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from watchlib.monitor import compare_page_inventory


def card(title='Battery data point guide', date='19 October 2026', url='https://single-market-economy.ec.europa.eu/document/download/battery', description='Battery fields'):
    return dict(title=title, date=date, url=url, description=description)


class PageChangesTests(unittest.TestCase):
    def test_date_change_does_not_infer_unpublished_version(self):
        before = card()
        after = {**before, 'date': '19 November 2026'}
        result = compare_page_inventory([before], [after])
        self.assertTrue(result['changed'])
        self.assertIn(before['title'], result['summary'])
        self.assertIn('19 October 2026 → 19 November 2026', result['summary'])
        self.assertNotIn('V4', result['summary'])
        self.assertNotIn('4.0', result['summary'])
        self.assertEqual(result['changes'][0]['old'], '19 October 2026')
        self.assertEqual(result['changes'][0]['new'], '19 November 2026')

    def test_link_and_description_have_independent_true_before_after_values(self):
        before = card()
        after = {**before, 'url': before['url'] + '_updated', 'description': 'Updated battery fields'}
        result = compare_page_inventory([before], [after])
        self.assertEqual([change['field'] for change in result['changes']], ['url', 'description'])
        self.assertEqual(result['changes'][0]['old'], before['url'])
        self.assertEqual(result['changes'][0]['new'], after['url'])
        self.assertIn('下载链接变化', result['summary'])
        self.assertIn('文档说明变化', result['summary'])

    def test_title_rename_matches_unchanged_unique_download_link(self):
        before = card()
        after = {**before, 'title': 'Digital Batteries Passport – data points by category'}
        result = compare_page_inventory([before], [after])
        self.assertEqual(result['counts']['documents_modified'], 1)
        self.assertEqual(result['counts']['documents_added'], 0)
        self.assertEqual(result['counts']['documents_removed'], 0)
        self.assertEqual(result['changes'][0]['field'], 'title')
        self.assertEqual(result['changes'][0]['old'], before['title'])
        self.assertEqual(result['changes'][0]['new'], after['title'])

    def test_new_and_removed_documents_are_named_with_full_metadata(self):
        before = card()
        after = card(title='Completely new publication', date='27 November 2026', url='https://single-market-economy.ec.europa.eu/document/download/new')
        result = compare_page_inventory([before], [after])
        self.assertEqual(result['counts']['documents_added'], 1)
        self.assertEqual(result['counts']['documents_removed'], 1)
        added = next(change for change in result['changes'] if change['change_kind'] == 'added')
        removed = next(change for change in result['changes'] if change['change_kind'] == 'removed')
        self.assertEqual(added['new'], after)
        self.assertIsNone(added['old'])
        self.assertEqual(removed['old'], before)
        self.assertIsNone(removed['new'])
        self.assertIn('新增文档《Completely new publication》', result['summary'])
        self.assertIn('移除文档《Battery data point guide》', result['summary'])

    def test_reordering_whitespace_and_exact_duplicate_cards_do_not_fake_change(self):
        first = card()
        second = card(title='Semantic Data Artifacts', url='https://single-market-economy.ec.europa.eu/document/download/semantic')
        reordered = [{**second, 'description': 'Battery   fields'}, first, deepcopy(first)]
        result = compare_page_inventory([first, second], reordered)
        self.assertFalse(result['changed'])
        self.assertEqual(result['changes'], [])

    def test_ambiguous_duplicate_titles_are_not_guessed_as_one_release(self):
        title = 'Battery guide'
        before = [card(title=title, date='1 October 2026', url='https://single-market-economy.ec.europa.eu/document/download/a'),
                  card(title=title, date='2 October 2026', url='https://single-market-economy.ec.europa.eu/document/download/b')]
        after = [card(title=title, date='1 November 2026', url='https://single-market-economy.ec.europa.eu/document/download/c'),
                 card(title=title, date='2 November 2026', url='https://single-market-economy.ec.europa.eu/document/download/d')]
        result = compare_page_inventory(before, after)
        self.assertEqual(result['counts']['documents_added'], 2)
        self.assertEqual(result['counts']['documents_removed'], 2)
        self.assertEqual(result['counts']['documents_modified'], 0)

    def test_multiple_changes_sorted_stably_and_report_keeps_all_values(self):
        before = [card(title=f'Guide {n:02}', url=f'https://single-market-economy.ec.europa.eu/document/download/{n}', description='x' * 1800) for n in range(12)]
        after = [{**value, 'date': '19 November 2026', 'description': 'y' * 2000} for value in before]
        result = compare_page_inventory(before, after)
        reordered = compare_page_inventory(list(reversed(before)), list(reversed(after)))
        self.assertEqual(result, reordered)
        self.assertEqual(result['counts']['documents_changed'], 12)
        self.assertEqual(len(result['changes']), 24)
        self.assertIn('详见报告', result['summary'])
        self.assertLess(len(result['summary']), 1300)
        last = result['changes'][-1]
        self.assertEqual(last['old'], 'x' * 1800)
        self.assertEqual(last['new'], 'y' * 2000)

    def test_absent_date_is_labeled_not_guessed(self):
        before = card(date='')
        after = {**before, 'date': '19 November 2026'}
        result = compare_page_inventory([before], [after])
        self.assertIn('未标注 → 19 November 2026', result['summary'])
        self.assertEqual(result['changes'][0]['old'], '')


if __name__ == '__main__':
    unittest.main()
