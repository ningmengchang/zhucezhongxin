"""Optional cover metadata; file comparison still works without pdftotext."""
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


def cover_metadata(text):
    """Read an explicit cover version/date, never a page number or example."""
    for line in text.splitlines()[:100]:
        line = ' '.join(line.split())
        version = re.search(r'\bVersion\s*[:.]?\s*(\d{1,3}(?:\.\d{1,3}){0,3})\b', line, re.I)
        if not version and re.search(r'\bLast\s+published\b', line, re.I):
            version = re.search(r'\bv(\d{1,3}(?:\.\d{1,3}){0,3})\b', line, re.I)
        if not version:
            continue
        date = None
        iso = re.search(r'\b(20\d{2}-\d{2}-\d{2})\b', line)
        english = re.search(r'\b(\d{1,2})\s+(January|February|March|April|May|June|July|August|September|October|November|December)\s+(20\d{2})\b', line, re.I)
        if iso:
            date = iso[1]
        elif english:
            months = ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december']
            date = f'{english[3]}-{months.index(english[2].lower()) + 1:02d}-{int(english[1]):02d}'
        return {'versions': [version[1]], 'document_date': date,
                'metadata_status': 'identified', 'metadata_method': 'PDF封面显式版本／日期'}
    return {'versions': [], 'document_date': None, 'metadata_status': 'no_version'}


def inspect_pdf_metadata(data):
    executable = shutil.which('pdftotext')
    if not executable:
        return {'versions': [], 'document_date': None, 'metadata_status': 'unavailable'}
    try:
        with tempfile.TemporaryDirectory(prefix='dpp-pdf-cover-') as directory:
            source, target = Path(directory) / 'source.pdf', Path(directory) / 'cover.txt'
            source.write_bytes(data)
            result = subprocess.run([executable, '-f', '1', '-l', '2', '-enc', 'UTF-8', '-layout',
                                     str(source), str(target)], timeout=10,
                                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL, check=False)
            if result.returncode or not target.exists() or target.stat().st_size > 256 * 1024:
                return {'versions': [], 'document_date': None, 'metadata_status': 'unreadable'}
            return cover_metadata(target.read_text(encoding='utf-8'))
    except (OSError, subprocess.TimeoutExpired, UnicodeError):
        return {'versions': [], 'document_date': None, 'metadata_status': 'unreadable'}
