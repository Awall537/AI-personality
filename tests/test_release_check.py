import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import release_check


class ReleaseTests(unittest.TestCase):
    def fixture(self, root, text='Invented public-safe description'):
        (root / 'README.md').write_text(text)
        (root / 'release-manifest.json').write_text(json.dumps({'schema':1, 'files':['README.md', 'release-manifest.json']}))

    def test_clean_and_unlisted(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            self.fixture(root)
            self.assertEqual(release_check.check_tree(root), [])
            (root / 'unexpected.txt').write_text('not included')
            self.assertTrue(any('unlisted' in p for p in release_check.check_tree(root)))

    def test_leak_patterns(self):
        # Split deliberately to avoid publishing contiguous identifier fixtures.
        examples = ['/'+'Users'+'/person/project', 'a'+'@'+'example.invalid',
                    '12345678'+'-1234-1234-1234-'+'123456789abc', 'f'*64,
                    'ghp_'+'a'*24, 'R'+'a'*8]
        for text in examples:
            with TemporaryDirectory() as directory:
                root = Path(directory)
                self.fixture(root, text)
                self.assertTrue(release_check.check_tree(root), text)

    def test_symlink_rejected_without_following(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            self.fixture(root)
            (root / 'link').symlink_to(root / 'README.md')
            self.assertTrue(any('symlink' in p for p in release_check.check_tree(root)))

    def test_missing_file_rejected(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'release-manifest.json').write_text(json.dumps({'schema':1, 'files':['missing.md', 'release-manifest.json']}))
            self.assertTrue(any('missing' in p for p in release_check.check_tree(root)))

    def test_path_escape_rejected(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'release-manifest.json').write_text(json.dumps({'schema':1, 'files':['../outside']}))
            self.assertEqual(release_check.check_tree(root), ['missing or invalid release manifest'])


if __name__ == '__main__':
    unittest.main()
