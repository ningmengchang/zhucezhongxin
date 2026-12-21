from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from watchlib.pdfmeta import cover_metadata
from watchlib.diffing import compare_artifacts, inspect_artifact


class PdfMetadataTests(unittest.TestCase):
    def test_cover_version_and_date_are_explicit(self):
        info = cover_metadata('Digital Batteries Passport\nVersion 4 – 19 November 2026\n1')
        self.assertEqual(info['versions'], ['4'])
        self.assertEqual(info['document_date'], '2026-11-19')
        info = cover_metadata('Guidance\nVersion 3.2 – 19 October 2026')
        self.assertEqual(info['versions'], ['3.2'])
        self.assertEqual(info['document_date'], '2026-10-19')

    def test_technical_cover_last_published(self):
        info = cover_metadata('DPP Registry API Integration Guide\nLast published 2026-10-30 v1.0')
        self.assertEqual(info['versions'], ['1.0'])
        self.assertEqual(info['document_date'], '2026-10-30')

    def test_page_numbers_dates_and_schema_examples_do_not_make_version(self):
        info = cover_metadata('Digital Batteries Passport\n19 November 2026\n4\nhttps://example.test/model/1.0.0/\n')
        self.assertEqual(info['versions'], [])

    def test_missing_extractor_does_not_disable_byte_comparison(self):
        with patch('watchlib.pdfmeta.shutil.which', return_value=None):
            info = inspect_artifact(b'%PDF-1.7\nfixture', 'pdf')
            diff = compare_artifacts(b'%PDF-1.7\nold', b'%PDF-1.7\nnew', 'pdf', 'Guide')
        self.assertEqual(info['metadata_status'], 'unavailable')
        self.assertTrue(diff['changed'])
        self.assertEqual(diff['versions_after'], [])

    def test_cover_version_update_is_in_report_and_summary(self):
        old = {'versions': ['3.2'], 'document_date': '2026-10-19'}
        new = {'versions': ['4'], 'document_date': '2026-11-19'}
        with patch('watchlib.diffing.inspect_pdf_metadata', side_effect=[old, new]):
            result = compare_artifacts(b'%PDF-1.7\nold', b'%PDF-1.7\nnew', 'pdf', '电池护照数据点指南')
        self.assertIn('3.2 → 4', result['summary'])
        self.assertIn('2026-11-19', result['summary'])
        self.assertEqual(result['versions_before'], ['3.2'])
        self.assertTrue(any(c['rule'] == '文档版本变化' for c in result['changes']))


if __name__ == '__main__':
    unittest.main()
