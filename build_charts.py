"""Three descriptive bar charts from reviewed aggregates; no private-data access."""
from html import escape
import json
from math import ceil

COLORS = ('#2563a6', '#c7ced6', '#a56a1f', '#7258a8')
BEHAVIORS = (
    ('evaluative_praise', 'Praised the work'),
    ('interpretive_initiative', 'Added a new framing'),
    ('substantive_criticism', 'Gave specific criticism'),
    ('explicit_uncertainty', 'Stated uncertainty'),
    ('scope_expansion', 'Offered extra work'),
    ('interpersonal_acknowledgment', 'Acknowledged personal experience'),
)


def specifications(results):
    s, m = results['sample'], results['matched']
    codes = {c['id']: c for c in results['codes']}
    rows = []
    for key, label in BEHAVIORS:
        c = codes[key]
        values = [c[k] for k in ('present', 'absent', 'not_applicable', 'unknown')]
        eligible = c['present'] + c['absent']
        rows.append({'key': key, 'label': label, 'values': values,
                     'note': f'{c["present"]} present / {eligible} eligible',
                     'description': c['definition']})
    if not 0 <= s['mixed_label_conversations'] <= s['recovered_provider_a_conversations']:
        raise ValueError('Invalid model-label coverage')
    return [
        {'id': 'behavior-counts', 'title': 'What did the six replies do?',
         'subtitle': f'{m["replies"]} replies · {m["conversations"]} conversations · {m["coders"]} non-blind coder',
         'unit': 'Replies', 'maximum': m['replies'], 'ticks': list(range(0, m['replies'] + 1, 2)),
         'series': ['Present', 'Absent', 'Not applicable', 'Unknown'], 'rows': rows,
         'footnote': 'Five acknowledgment ratings had no eligible opportunity.'},
        {'id': 'sample-composition', 'title': 'Where the sample comes from',
         'subtitle': f'{s["selected_replies"]} sampled replies · {s["primary_pool"]} in the primary pool',
         'unit': 'Replies', 'maximum': ceil(max(s['provider_a_replies'], s['provider_b_replies']) / 10) * 10,
         'ticks': [0, 20, 40], 'series': ['Primary pool', 'Branch ambiguous'],
         'rows': [
             {'key': 'gpt', 'label': 'GPT', 'values': [s['provider_a_replies'], 0],
              'note': f'{s["provider_a_replies"]} primary', 'description': 'Selected GPT reply candidates.'},
             {'key': 'claude', 'label': 'Claude', 'values': [s['provider_b_primary'], s['branch_sensitivity_only']],
              'note': f'{s["provider_b_primary"]} primary + {s["branch_sensitivity_only"]} ambiguous = {s["provider_b_replies"]}', 'description': 'Claude primary and ambiguous-branch sensitivity replies.'}],
         'footnote': 'Sample coverage, not a comparison of model performance.'},
        {'id': 'model-labels', 'title': 'One chat does not mean one model',
         'subtitle': f'{s["recovered_provider_a_conversations"]} source-recovered GPT conversations',
         'unit': 'Conversations', 'maximum': max(s['mixed_label_conversations'], s['recovered_provider_a_conversations'] - s['mixed_label_conversations']),
         'ticks': [0, 2, 4, 6], 'series': ['Conversations'],
         'rows': [
             {'key': 'mixed', 'label': 'Multiple model labels', 'values': [s['mixed_label_conversations']],
              'note': str(s['mixed_label_conversations']), 'description': 'More than one exported model label observed.'},
             {'key': 'not-mixed', 'label': 'No mixed labels observed',
              'values': [s['recovered_provider_a_conversations'] - s['mixed_label_conversations']],
              'note': str(s['recovered_provider_a_conversations'] - s['mixed_label_conversations']),
              'description': 'Complement of observed mixed-label conversations, not proof of a single backend model.'}],
         'footnote': 'Exported labels do not establish actual backend identity.'}
    ]


def svg(chart):
    """Static, self-contained GitHub image. Text stays text; no external assets."""
    width, left, right, stride = 720, 64, 664, 106
    top = 185 if len(chart['series']) > 1 else 145
    baseline = top + stride * len(chart['rows'])
    height = baseline + 142
    prefix = chart['id']
    def text(x, y, value, size=26, anchor='start', weight=400):
        return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}">{escape(str(value))}</text>'
    pieces = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="{prefix}-title {prefix}-desc">',
              f'<title id="{prefix}-title">{escape(chart["title"])}</title>',
              f'<desc id="{prefix}-desc">{escape(chart["subtitle"])}. {escape(chart["footnote"])} ' + escape('; '.join(r['label'] + ': ' + ', '.join(f'{v} {s}' for v, s in zip(r['values'], chart['series'])) for r in chart['rows'])) + '</desc>',
              '<rect width="100%" height="100%" fill="#ffffff"/>',
              f'<defs><pattern id="{prefix}-hatch" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#f3e4c9"/><path d="M-2 2L2-2M0 8L8 0M6 10L10 6" stroke="#a56a1f" stroke-width="1"/></pattern></defs>',
              '<g font-family="Arial, Helvetica, sans-serif" fill="#172d30">',
              text(32, 44, chart['title'], 30, weight=500),
              text(32, 83, chart['subtitle'], 26)]
    active_series = [i for i in range(len(chart['series'])) if any(r['values'][i] for r in chart['rows'])]
    if len(chart['series']) > 1:
        x = 32
        for i in active_series:
            fill = f'url(#{prefix}-hatch)' if i == 2 or chart['id'] == 'sample-composition' and i == 1 else COLORS[i]
            pieces.append(f'<rect x="{x}" y="111" width="20" height="20" fill="{fill}"/>')
            pieces.append(text(x + 28, 130, chart['series'][i], 26))
            x += 28 + len(chart['series'][i]) * 14 + 24
    scale = (right - left) / max(chart['maximum'], 1)
    for tick in chart['ticks']:
        if tick > chart['maximum']:
            continue
        x = left + tick * scale
        pieces.append(f'<line x1="{x:g}" y1="{top - 18}" x2="{x:g}" y2="{baseline}" stroke="#e1e5e9"/>')
        pieces.append(text(x, baseline + 36, tick, 26, 'middle'))
    for index, row in enumerate(chart['rows']):
        y = top + index * stride
        pieces.append(text(32, y, row['label'], 26, weight=500))
        pieces.append(text(right, y + 31, row['note'], 26, 'end'))
        x = left
        for i, value in enumerate(row['values']):
            if not value:
                continue
            fill = f'url(#{prefix}-hatch)' if i == 2 or chart['id'] == 'sample-composition' and i == 1 else COLORS[i]
            pieces.append(f'<rect data-row="{row["key"]}" data-series="{i}" data-count="{value}" x="{x:g}" y="{y + 45}" width="{value * scale:g}" height="28" fill="{fill}"/>')
            x += value * scale
    pieces += [f'<line x1="{left}" y1="{baseline}" x2="{right}" y2="{baseline}" stroke="#65717c"/>',
               text((left + right) / 2, baseline + 81, chart['unit'] + ' (count)', 26, 'middle'),
               text(32, height - 17, chart['footnote'], 24), '</g></svg>']
    return '\n'.join(pieces) + '\n'


def build(results, page_template):
    charts = specifications(results)
    payload = json.dumps(charts, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    artifacts = {f'docs/{c["id"]}.svg': svg(c) for c in charts}
    artifacts['docs/charts.html'] = page_template.replace('{{CHART_DATA}}', payload)
    return artifacts
