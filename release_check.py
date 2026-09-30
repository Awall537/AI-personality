#!/usr/bin/env python3
"""Exact file allowlist and selected leak checks, not privacy certification."""
import json
import os
from pathlib import Path
import re

PATTERNS = {
    'local-home-path': re.compile(r'/(?:Users|home)/[^\s/]+/'),
    'windows-home-path': re.compile(r'[A-Z]:\\Users\\', re.I),
    'source-uuid': re.compile(r'\b[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\b', re.I),
    'source-hash': re.compile(r'\b[0-9a-f]{64}\b', re.I),
    'email-address': re.compile(r'\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b'),
    'credential-shaped': re.compile(r'(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{20,})'),
    'private-key': re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
    'private-rating-id': re.compile(r'\bR[0-9a-f]{8}\b'),
}


def check_tree(root):
    root = Path(root)
    problems, found = [], set()
    manifest_path = root / 'release-manifest.json'
    if manifest_path.is_symlink():
        return ['release manifest must not be a symlink']
    try:
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        if set(manifest) != {'schema', 'files'} or manifest['schema'] != 1:
            raise ValueError('bad manifest schema')
        paths = manifest['files']
        if not isinstance(paths, list) or not all(isinstance(p, str) for p in paths):
            raise ValueError('bad file list')
        if len(paths) != len(set(paths)):
            raise ValueError('duplicate paths')
        if any(Path(p).is_absolute() or '..' in Path(p).parts or '\\' in p for p in paths):
            raise ValueError('unsafe path')
        expected = set(paths)
    except (OSError, ValueError, TypeError):
        return ['missing or invalid release manifest']

    def walk(directory):
        for item in os.scandir(directory):
            path = Path(item.path)
            rel = path.relative_to(root).as_posix()
            if item.is_symlink():
                problems.append('symlink forbidden: ' + rel)
                continue
            if item.is_dir(follow_symlinks=False):
                if item.name not in ('.git', '__pycache__'):
                    walk(path)
                continue
            found.add(rel)
            if rel not in expected:
                problems.append('unlisted file: ' + rel)
                continue
            if path.suffix.lower() in ('.sqlite', '.sqlite3', '.db', '.zip', '.csv', '.tsv', '.jsonl', '.pem', '.key'):
                problems.append('forbidden data format: ' + rel)
                continue
            if path.stat().st_size > 512_000:
                problems.append('file exceeds review size limit: ' + rel)
                continue
            try:
                body = path.read_text(encoding='utf-8')
            except (OSError, UnicodeError):
                problems.append('not readable UTF-8: ' + rel)
                continue
            for name, pattern in PATTERNS.items():
                if pattern.search(body):
                    problems.append(name + ': ' + rel)
            if rel.startswith('examples/'):
                try:
                    if json.loads(body).get('synthetic') is not True:
                        problems.append('example not declared synthetic: ' + rel)
                except (ValueError, AttributeError):
                    problems.append('invalid synthetic example: ' + rel)
    walk(root)
    problems.extend('missing file: ' + p for p in sorted(expected-found))
    return sorted(problems)


if __name__ == '__main__':
    issues = check_tree(Path(__file__).resolve().parent)
    if issues:
        print('\n'.join(issues))
        raise SystemExit(1)
    print('Allowlist and selected-pattern checks passed. Manual content review is still required.')
