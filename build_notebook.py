#!/usr/bin/env python3
"""Build an offline notebook and reading guide from reviewed source-free data."""
import argparse
from html import escape
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
import build_charts

ROOT = Path(__file__).resolve().parent
STATES = ('present', 'absent', 'not_applicable', 'unknown')


def validate(catalog, results):
    ids = [s['id'] for s in catalog['sources']]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate source ID')
    for source in catalog['sources']:
        if not source['id'].replace('-', '').isalnum():
            raise ValueError('Unsafe source ID')
        url = urlsplit(source['url'])
        if url.scheme != 'https' or not url.netloc or url.username or url.password:
            raise ValueError('Source must use credential-free HTTPS')
    s, m = results['sample'], results['matched']
    for value in [*s.values(), *(m[k] for k in ('replies', 'pairs', 'conversations', 'praise_and_criticism', 'coders'))]:
        if type(value) is not int or value < 0:
            raise ValueError('Counts must be nonnegative integers')
    if not (s['provider_a_replies'] + s['provider_b_replies'] == s['selected_replies']
            and s['provider_b_primary'] + s['branch_sensitivity_only'] == s['provider_b_replies']
            and s['provider_a_replies'] + s['provider_b_primary'] == s['primary_pool']):
        raise ValueError('Sample pools disagree')
    if not 0 < m['replies'] <= s['primary_pool'] <= s['selected_replies']:
        raise ValueError('Invalid reply coverage')
    if not m['conversations'] <= s['sampled_conversations'] <= s['source_available_conversations'] <= s['selected_conversations']:
        raise ValueError('Invalid conversation coverage')
    code_ids = [c['id'] for c in results['codes']]
    if len(code_ids) != len(set(code_ids)):
        raise ValueError('Duplicate behavior code')
    for code in results['codes']:
        if any(type(code[k]) is not int or code[k] < 0 for k in STATES):
            raise ValueError('Invalid behavior counts')
        if sum(code[k] for k in STATES) != m['replies']:
            raise ValueError('Behavior counts do not cover sample')
    for item in catalog['patterns'] + results['codes']:
        if not set(item['sources']).issubset(ids):
            raise ValueError('Unknown source reference')


def e(value):
    return escape(str(value), quote=True)


def source_links(item, lookup):
    return ' · '.join(f'<a href="#source-{e(sid)}">{e(lookup[sid]["name"])}</a>' for sid in item['sources'])


def build(catalog, results, template):
    validate(catalog, results)
    lookup = {s['id']: s for s in catalog['sources']}
    cards, reading = [], ['# Curated personality research', '', catalog['scope'], '',
        'Verified on ' + catalog['updated'] + '. Verification depth is stated per entry; this is not a full-paper quality appraisal. Applications below are project proposals or interpretations, not findings of the cited papers.', '',
        'The pilot uses six observable behavior codes, not an administered personality inventory. Connections to these sources are retrospective interpretive mappings, not preregistered or validated measures.', '']
    for s in catalog['sources']:
        cards.append(f'''<article class="source card" id="source-{e(s['id'])}" data-group="{e(s['group'])}">
<div class="eyebrow">{e(s['group'])} <span> / {e(s['status'])}</span></div>
<h3>{e(s['name'])}</h3><p>{e(s['idea'])}</p><p><strong>Project use</strong> {e(s['application'])}</p>
<p class="boundary">{e(s['boundary'])}</p><details><summary>Source and review depth</summary>
<p><a href="{e(s['url'])}" rel="noopener noreferrer">{e(s['title'])}</a></p><p>{e(s['citation'])}</p>
<p class="small">{e(s['verification'])}. Checked {e(catalog['updated'])}.</p></details></article>''')
        reading.extend([f'## {s["name"]}', '', f'[{s["title"]}]({s["url"]}). {s["citation"]}.', '', s['idea'], '',
                        '**Project use:** ' + s['application'], '', '**Boundary:** ' + s['boundary'], '',
                        f'**Status:** {s["status"]}. **Review depth:** {s["verification"]}.', ''])
    patterns = []
    for p in catalog['patterns']:
        fields = [('human_analogue', 'Human analogue'), ('value', 'When it helps'), ('risk', 'When it fails'), ('contrast', 'Contrast to test'), ('coverage', 'Pilot coverage')]
        definitions = ''.join(f'<dt>{label}</dt><dd>{e(p[key])}</dd>' for key, label in fields)
        patterns.append(f'<article class="card pattern"><p class="eyebrow">Candidate domain</p><h3>{e(p["name"])}</h3><p>{e(p["expression"])}</p><dl>{definitions}</dl><p class="small">Design references: {source_links(p, lookup)}</p></article>')
    methods = []
    for c in results['codes']:
        methods.append(f'''<details class="method-code"><summary>{e(c['name'])}</summary><p>{e(c['definition'])}</p><p><strong>Interpretive connection:</strong> {e(c['lens'])}. This is not a validated trait mapping.</p><p class="small">{source_links(c, lookup)}</p></details>''')
    chart_outputs = build_charts.build(results, (ROOT / 'charts.template.html').read_text())
    profile_takeaways = [
        ('behavior-profile', 'Each line is a selected provider sample, not a model personality: two GPT replies from two conversations versus four Claude replies from two conversations. Three Claude replies share one chat. Rates use present / (present + absent), with the counts shown at each point. Lines connect categories, not time. The grouping is not a balanced or matched provider experiment.'),
        ('behavior-radar', 'The same five rates on a radar, not a second result. Radius means observed frequency, not trait intensity or quality; polygon shape and area depend on axis order. Acknowledgment is excluded because only one reply had an eligible opportunity. One non-blind AI coder supplied all ratings.'),
        ('sample-donut', 'These slices sum to 78 sampled replies: 42 GPT primary, 15 Claude primary, and 21 Claude branch-ambiguous sensitivity observations. Only six of the 57 primary replies were behavior-coded. Overlapping behavior codes are not pie slices.')
    ]
    chart_figures = ['<figure class="study-figure">' + chart_outputs['docs/' + key + '.svg'] + '<figcaption>' + e(takeaway) + '</figcaption></figure>' for key,takeaway in profile_takeaways]
    chart_figures.append('<details><summary>Original count charts and model-label coverage</summary>')
    takeaways = [
        'Praise and new framing appeared in all six replies; specific criticism appeared in five. These codes are not opposites or measures of correctness. The acknowledgment row had only one eligible opportunity, not five failures.',
        'The primary pool contains 42 GPT and 15 Claude replies. A further 21 Claude replies are branch-ambiguous sensitivity observations. Only six of the 57 primary replies received the closer Experiment 2 coding shown above.',
        'Six of eleven source-recovered GPT conversations contain multiple exported model labels. Grouping a whole conversation under one model would misclassify part of its history. Mode and effort trends remain untested.'
    ]
    for chart, takeaway in zip(build_charts.specifications(results), takeaways):
        chart_figures.append('<figure class="study-figure">' + chart_outputs['docs/' + chart['id'] + '.svg'] + '<figcaption>' + e(takeaway) + '</figcaption></figure>')
    chart_figures.append('</details>')
    tokens = {'SOURCES':'\n'.join(cards), 'PATTERNS':'\n'.join(patterns), 'CHARTS':'\n'.join(chart_figures), 'CODES':'\n'.join(methods), 'UPDATED':e(results['updated']), 'SOURCE_COUNT':str(len(cards))}
    tokens.update({f'S_{k.upper()}':str(v) for k,v in results['sample'].items()})
    tokens.update({f'M_{k.upper()}':str(v) for k,v in results['matched'].items() if type(v) is int})
    for key, value in tokens.items():
        template = template.replace('{{' + key + '}}', value)
    if re.search(r'\{\{[A-Z_]+\}\}', template):
        raise ValueError('Unresolved template token')
    return {'index.html':template, 'docs/RESEARCH.md':'\n'.join(reading), **chart_outputs}


def outputs():
    return build(json.loads((ROOT / 'research/catalog.json').read_text()), json.loads((ROOT / 'research/results.json').read_text()), (ROOT / 'notebook.template.html').read_text())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Check generated outputs without writing')
    args = parser.parse_args()
    for name, content in outputs().items():
        path = ROOT / name
        if args.check:
            if not path.exists() or path.read_text() != content:
                raise SystemExit('Generated file is stale: ' + name)
        else:
            path.write_text(content, encoding='utf-8')
    print('Notebook and reading guide ' + ('match their sources.' if args.check else 'built.'))
