import copy
from html.parser import HTMLParser
import json
from pathlib import Path
import unittest
import build_notebook as notebook

ROOT = Path(__file__).parents[1]
REPO_FILES = 'https://github.com/Awall537/AI-personality/blob/main/'


class Document(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.ids, self.links = [], []
        self.feed(content)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if 'href' in attrs:
            self.links.append(attrs['href'])


class NotebookTests(unittest.TestCase):
    def setUp(self):
        self.catalog = json.loads((ROOT / 'research/catalog.json').read_text())
        self.results = json.loads((ROOT / 'research/results.json').read_text())
        self.template = (ROOT / 'notebook.template.html').read_text()

    def build(self):
        return notebook.build(self.catalog, self.results, self.template)

    def test_outputs_are_current(self):
        for name, content in self.build().items():
            self.assertEqual((ROOT / name).read_text(), content)

    def test_deterministic_and_inputs_unchanged(self):
        original = copy.deepcopy((self.catalog, self.results))
        self.assertEqual(self.build(), self.build())
        self.assertEqual((self.catalog, self.results), original)

    def test_counts_cover_six_with_one_acknowledgment_opportunity(self):
        notebook.validate(self.catalog, self.results)
        ack = next(c for c in self.results['codes'] if c['id'] == 'interpersonal_acknowledgment')
        self.assertEqual((ack['present'], ack['absent'], ack['not_applicable']), (1, 0, 5))

    def test_bad_counts_rejected(self):
        for value in (-1, 1.5, True, 100):
            with self.subTest(value=value):
                data = copy.deepcopy(self.results)
                data['codes'][0]['present'] = value
                with self.assertRaises(ValueError):
                    notebook.validate(self.catalog, data)

    def test_pool_inconsistency_rejected(self):
        self.results['sample']['primary_pool'] += 1
        with self.assertRaises(ValueError):
            self.build()

    def test_unknown_source_rejected(self):
        self.catalog['patterns'][0]['sources'].append('missing')
        with self.assertRaises(ValueError):
            self.build()

    def test_duplicate_source_rejected(self):
        self.catalog['sources'].append(self.catalog['sources'][0])
        with self.assertRaises(ValueError):
            self.build()

    def test_unsafe_source_link_rejected(self):
        self.catalog['sources'][0]['url'] = 'javascript:alert(1)'
        with self.assertRaises(ValueError):
            self.build()

    def test_html_escapes_annotations(self):
        self.catalog['sources'][0]['idea'] = '<img src=x onerror=alert(1)>'
        page = self.build()['index.html']
        self.assertIn('&lt;img', page)
        self.assertNotIn('<img', page)

    def test_internal_navigation_and_local_files(self):
        doc = Document(self.build()['index.html'])
        self.assertEqual(len(doc.ids), len(set(doc.ids)))
        for link in doc.links:
            if link.startswith('#'):
                self.assertIn(link[1:], doc.ids)
            elif link.startswith(REPO_FILES):
                self.assertTrue((ROOT / link[len(REPO_FILES):]).is_file(), link)
            else:
                self.assertTrue(link.startswith('https://'), link)

    def test_offline_no_active_remote_resources(self):
        page = self.build()['index.html']
        for token in ('fetch(', 'XMLHttpRequest', '<iframe', '<form', '<img', '<link', 'src="http', 'localStorage'):
            self.assertNotIn(token, page)
        self.assertIn("connect-src 'none'", page)

    def test_evidence_limits_visible(self):
        page = self.build()['index.html']
        for text in ('No opportunity is not absence', 'non-blind AI coder', 'Proposed, not run', 'not preregistered', 'Mode and effort trends remain untested'):
            self.assertIn(text, page)


if __name__ == '__main__':
    unittest.main()
