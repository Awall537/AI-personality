"""Descriptive profiles and count charts from reviewed aggregates only."""
from html import escape
import json
from math import ceil, cos, sin, pi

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


PROFILE_AXES = (
    ('evaluative_praise', ['Praise']),
    ('interpretive_initiative', ['New', 'framing']),
    ('substantive_criticism', ['Specific', 'criticism']),
    ('explicit_uncertainty', ['Stated', 'uncertainty']),
    ('scope_expansion', ['Extra', 'work']),
)
PROFILE_COLORS = ('#2466ae', '#b54831')
STATES = ('present', 'absent', 'not_applicable', 'unknown')


def profile_specification(results):
    """Rates use eligible denominators, with explicit counts; never NA-as-zero."""
    groups = results['provider_profiles']['groups']
    if [g['id'] for g in groups] != ['chatgpt', 'claude']:
        raise ValueError('Expected the reviewed GPT and Claude groups')
    if sum(g['replies'] for g in groups) != results['matched']['replies']:
        raise ValueError('Profile sample does not match coded sample')
    if sum(g['conversations'] for g in groups) != results['matched']['conversations']:
        raise ValueError('Profile conversations do not match coded sample')
    for code in results['codes']:
        for state in STATES:
            if sum(g['codes'][code['id']][state] for g in groups) != code[state]:
                raise ValueError('Provider counts do not reconstruct aggregate')
    series = []
    for g in groups:
        if not (0 < g['conversations'] <= g['replies'] and 0 < g['largest_conversation_replies'] <= g['replies'] - g['conversations'] + 1):
            raise ValueError('Invalid conversation coverage')
        for code in g['codes'].values():
            if any(type(code[s]) is not int or code[s] < 0 for s in STATES) or sum(code.values()) != g['replies']:
                raise ValueError('Invalid provider code counts')
        points = []
        for key, lines in PROFILE_AXES:
            c = g['codes'][key]
            eligible = c['present'] + c['absent']
            if eligible != g['replies']:
                raise ValueError('Profile axes require full, known opportunity in both groups')
            points.append({'key': key, 'label': lines, 'present': c['present'],
                           'eligible': eligible, 'percent': 100 * c['present'] / eligible})
        series.append({'id': g['id'], 'label': g['label'], 'replies': g['replies'],
                       'conversations': g['conversations'], 'points': points})
    s = results['sample']
    return {'series': series, 'ticks': [0, 25, 50, 75, 100],
            'excluded': 'Acknowledgment: only one eligible reply; not comparable.',
            'sample': [{'label': 'GPT primary', 'count': s['provider_a_replies']},
                       {'label': 'Claude primary', 'count': s['provider_b_primary']},
                       {'label': 'Claude branch ambiguous', 'count': s['branch_sensitivity_only']}],
            'sample_total': s['selected_replies']}


def _text(x, y, value, size=26, anchor='start', **attrs):
    extra = ' '.join(f'{k.replace("_", "-")}="{escape(str(v))}"' for k, v in attrs.items())
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}" text-anchor="{anchor}" {extra}>{escape(str(value))}</text>'


def _start_svg(name, title, description, height):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{height}" viewBox="0 0 720 {height}" role="img" aria-labelledby="{name}-title {name}-desc">',
            f'<title id="{name}-title">{escape(title)}</title><desc id="{name}-desc">{escape(description)}</desc>',
            '<rect width="100%" height="100%" fill="#fff"/>',
            '<g font-family="Arial, Helvetica, sans-serif" fill="#172d30">',
            _text(30, 42, title, 30)]


def _profile_legend(spec):
    parts = []
    for i, group in enumerate(spec['series']):
        x = 30 + i * 344
        dash = '' if i == 0 else 'stroke-dasharray="9 6"'
        parts += [f'<path d="M{x} 128h42" fill="none" stroke="{PROFILE_COLORS[i]}" stroke-width="4" {dash}/>',
                  _text(x + 51, 137, f'{group["label"]} · n={group["replies"]}')]
    return parts


def _marker(x, y, index, value):
    color = PROFILE_COLORS[index]
    attrs = f'data-series="{index}" data-percent="{value["percent"]:g}" data-present="{value["present"]}" data-eligible="{value["eligible"]}"'
    if index == 0:
        return f'<circle cx="{x:g}" cy="{y:g}" r="9" fill="{color}" {attrs}/>'
    return f'<path d="M{x:g} {y-12:g}l12 12l-12 12l-12-12Z" fill="#fff" stroke="{color}" stroke-width="3" {attrs}/>'


def profile_svg(spec, radar=False):
    name = 'behavior-radar' if radar else 'behavior-profile'
    title = 'The same profiles on a radar' if radar else 'Two small behavior profiles'
    description = '; '.join(g['label'] + ': ' + ', '.join(' '.join(p['label']) + f' {p["present"]}/{p["eligible"]}' for p in g['points']) for g in spec['series'])
    description += '. Selected replies only, not provider traits. Three Claude replies share one conversation.'
    height = 830 if radar else 850
    out = _start_svg(name, title, description, height)
    out += [_text(30, 82, 'Share of eligible replies with each behavior'), *_profile_legend(spec)]
    points_by_series = []
    if not radar:
        left, right, top, bottom = 88, 674, 235, 535
        for t in spec['ticks']:
            y = bottom - (bottom-top) * t / 100
            out += [f'<path d="M{left} {y:g}H{right}" stroke="#dce2e8" fill="none"/>', _text(left-15, y+9, f'{t}%', 26, 'end')]
        out += [_text(left, 178, 'Observed (%)', 26)]
        for j, (_, lines) in enumerate(PROFILE_AXES):
            x = left + (right-left) * j / 4
            for k, line in enumerate(lines):
                out.append(_text(x, bottom + 82 + k*29, line, 26, 'middle'))
        for g in spec['series']:
            points_by_series.append([(left + (right-left)*j/4, bottom - (bottom-top)*p['percent']/100) for j, p in enumerate(g['points'])])
        footer = 744
    else:
        cx, cy, radius = 360, 428, 205
        def point(j, fraction):
            angle = -pi/2 + j*2*pi/5
            return cx + radius*fraction*cos(angle), cy + radius*fraction*sin(angle)
        for t in spec['ticks'][1:]:
            ring = [point(j, t/100) for j in range(5)]
            out.append('<polygon points="' + ' '.join(f'{x:g},{y:g}' for x,y in ring) + '" fill="none" stroke="#dce2e8"/>')
            out.append(_text(cx+12, cy-radius*t/100+9, str(t), 24))
        out.append(_text(cx+12, cy+9, '0', 24))
        positions = [(360, 181, 'middle'), (586, 342, 'start'), (492, 643, 'middle'), (210, 643, 'middle'), (134, 342, 'end')]
        for j, ((_, lines), (lx, ly, anchor)) in enumerate(zip(PROFILE_AXES, positions)):
            x, y = point(j, 1)
            out.append(f'<path d="M{cx} {cy}L{x:g} {y:g}" stroke="#dce2e8" fill="none"/>')
            for k,line in enumerate(lines):
                out.append(_text(lx, ly+29*k, line, 26, anchor))
        for g in spec['series']:
            points_by_series.append([point(j,p['percent']/100) for j,p in enumerate(g['points'])])
        footer = 724
    for i, (group, points) in enumerate(zip(spec['series'], points_by_series)):
        path = 'M' + 'L'.join(f'{x:g},{y:g}' for x,y in points) + ('Z' if radar else '')
        dash = '' if i == 0 else 'stroke-dasharray="10 7"'
        out.append(f'<path d="{path}" data-profile="{group["id"]}" fill="none" stroke="{PROFILE_COLORS[i]}" stroke-width="4" {dash}/>')
    for i, (group, points) in enumerate(zip(spec['series'], points_by_series)):
        for p,(x,y) in zip(group['points'],points):
            out.append(_marker(x,y,i,p))
            if not radar:
                out.append(_text(x, y+(36 if i==0 else -22), f'{p["present"]}/{p["eligible"]}', 26, 'middle'))
    out += [_text(30, footer, 'Selected replies, not stable provider personalities.', 24),
            _text(30, footer+32, 'Three Claude replies share one conversation.', 24),
            _text(30, footer+64, 'Radial distance = %; not an overall quality score.' if radar else 'Lines connect categories; they are not a time trend.', 24), '</g></svg>']
    return '\n'.join(out)+'\n'


def sample_donut_svg(spec):
    out = _start_svg('sample-donut', 'What is in the historical sample?', 'Reply counts in three disjoint categories. The six coded replies are a subset, not the whole sample.', 740)
    out.append(_text(30, 83, 'All sampled replies · mutually exclusive slices'))
    cx,cy,r,width = 360,310,144,70
    total = spec['sample_total']
    angle = -pi/2
    colors = (*PROFILE_COLORS, '#c2c9d1')
    for i,row in enumerate(spec['sample']):
        end = angle + row['count']/total*2*pi
        x1,y1 = cx+r*cos(angle),cy+r*sin(angle)
        x2,y2 = cx+r*cos(end),cy+r*sin(end)
        out.append(f'<path data-slice="{i}" data-count="{row["count"]}" d="M{x1:g},{y1:g}A{r},{r} 0 {int(end-angle>pi)} 1 {x2:g},{y2:g}" fill="none" stroke="{colors[i]}" stroke-width="{width}"/>')
        angle=end
    out += [_text(cx,cy+2,str(total),48,'middle'),_text(cx,cy+38,'replies',26,'middle')]
    for i,row in enumerate(spec['sample']):
        y=553+i*52
        out += [f'<rect x="40" y="{y-21}" width="22" height="22" fill="{colors[i]}"/>',
                _text(78,y,row['label'],26),_text(677,y,f'{row["count"]} / {total} · {row["count"]/total:.0%}',26,'end')]
    out += [_text(30,715,'Sample composition, not personality or performance.',24),'</g></svg>']
    return '\n'.join(out)+'\n'


def build(results, page_template):
    charts = specifications(results)
    profile = profile_specification(results)
    payload = json.dumps(profile, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    artifacts = {f'docs/{c["id"]}.svg': svg(c) for c in charts}
    artifacts.update({'docs/behavior-profile.svg': profile_svg(profile),
                      'docs/behavior-radar.svg': profile_svg(profile, radar=True),
                      'docs/sample-donut.svg': sample_donut_svg(profile)})
    artifacts['docs/charts.html'] = page_template.replace('{{CHART_DATA}}', payload)
    return artifacts
