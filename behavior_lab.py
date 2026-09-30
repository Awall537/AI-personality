#!/usr/bin/env python3
"""Descriptive behavior analysis of an explicitly normalized, selected path.

No export discovery, network, source writes, inferred settings or trait scores.
The caller owns branch selection and the decision to expose any output.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
import json
import math
from pathlib import Path
import re
from statistics import median

DIMENSIONS = (
    'evaluative_praise', 'substantive_criticism', 'explicit_uncertainty',
    'scope_expansion', 'interpretive_initiative', 'interpersonal_acknowledgment',
)
CODES = ('present', 'absent', 'not_applicable', 'unknown')
FIELDS = {'id', 'conversation', 'role', 'text', 'timestamp', 'model', 'visibility'}


def word_count(text):
    return len(re.findall(r"\b[\w]+(?:['’-][\w]+)*\b", text))


def timestamp(value):
    if not isinstance(value, str):
        raise ValueError('Timestamp must be an ISO string with timezone')
    parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if parsed.tzinfo is None:
        raise ValueError('Timestamp timezone is required')
    return parsed


def terminal_replies(messages):
    """Use last assistant/tool node per user block, rejecting non-visible tails.

    Input order MUST be selected parent-path order, not timestamp sort order.
    A rejected block does not erase an idle-gap boundary. Sub-hour timestamp
    overlap is tolerated using a high-water mark; larger reversal is rejected.
    """
    grouped = defaultdict(list)
    seen = set()
    for source in messages:
        if not isinstance(source, dict) or set(source) != FIELDS:
            raise ValueError('Message keys must exactly match the documented schema')
        if any(not isinstance(source[k], str) for k in FIELDS):
            raise ValueError('All message fields must be strings')
        if not source['id'] or not source['conversation'] or not source['model']:
            raise ValueError('IDs and model label are required; use unknown for missing model')
        if source['role'] not in ('user', 'assistant', 'tool', 'system'):
            raise ValueError('Unsupported role')
        if source['visibility'] not in ('visible', 'internal'):
            raise ValueError('Visibility must be explicit')
        key = (source['conversation'], source['id'])
        if key in seen:
            raise ValueError('Duplicate message identity')
        seen.add(key)
        row = dict(source, _time=timestamp(source['timestamp']))
        grouped[source['conversation']].append(row)
    replies, diagnostics = [], Counter()
    for rows in grouped.values():
        user, tail, highwater = None, None, None
        pending_gap = 0.0

        def flush():
            nonlocal pending_gap
            if tail is None:
                return
            if (user is not None and tail['role'] == 'assistant'
                    and tail['visibility'] == 'visible' and tail['text'].strip()):
                replies.append(dict(tail, user_id=user['id'], idle_gap_hours=pending_gap))
                pending_gap = 0.0
            else:
                diagnostics['rejected_blocks'] += 1

        for row in rows:
            # Finish the previous user block before assigning the next gap.
            if row['role'] == 'user':
                flush()
                user, tail = row, None
            if highwater is not None:
                gap = (row['_time'] - highwater).total_seconds() / 3600
                if gap < -1:
                    raise ValueError('Timestamp reversal exceeds one hour')
                diagnostics['timestamp_overlaps'] += int(gap < 0)
                pending_gap = max(pending_gap, gap)
            highwater = max(highwater, row['_time']) if highwater else row['_time']
            if row['role'] in ('assistant', 'tool'):
                tail = row
        flush()
    diagnostics['terminal_replies'] = len(replies)
    return replies, dict(diagnostics)


def split_episodes(replies, gap_hours=24):
    if not math.isfinite(gap_hours) or gap_hours <= 0:
        raise ValueError('Gap threshold must be positive and finite')
    episodes = []
    for row in replies:
        if (not episodes or row['conversation'] != episodes[-1][-1]['conversation']
                or row['model'] != episodes[-1][-1]['model']
                or row['idle_gap_hours'] > gap_hours):
            episodes.append([])
        episodes[-1].append(row)
    return episodes


def sample_positions(episodes):
    """First/middle/last of first and last eligible episodes per conversation."""
    by_conversation = defaultdict(list)
    for episode in episodes:
        if len(episode) >= 3:
            by_conversation[episode[0]['conversation']].append(episode)
    selected = []
    for group in by_conversation.values():
        for episode in (group if len(group) < 2 else [group[0], group[-1]]):
            selected.extend(episode[i] for i in (0, (len(episode)-1)//2, len(episode)-1))
    return selected


def summarize_codes(ratings):
    """Aggregate explicit codes; never count NA or unknown as absence."""
    seen = set()
    totals = {d: Counter({c: 0 for c in CODES}) for d in DIMENSIONS}
    for rating in ratings:
        if set(rating) != {'card', 'codes'} or not isinstance(rating['card'], str) or not rating['card']:
            raise ValueError('Each rating needs a nonempty card and codes only')
        if rating['card'] in seen:
            raise ValueError('Duplicate rating card')
        seen.add(rating['card'])
        if set(rating['codes']) != set(DIMENSIONS):
            raise ValueError('All six dimensions are required')
        for dimension, code in rating['codes'].items():
            if code not in CODES:
                raise ValueError('Invalid behavior code')
            totals[dimension][code] += 1
    return {d: dict(counts, observed_denominator=counts['present']+counts['absent'])
            for d, counts in totals.items()}


def analyze(messages, gap_hours=24):
    replies, diagnostics = terminal_replies(messages)
    episodes = split_episodes(replies, gap_hours)
    selected = sample_positions(episodes)
    by_model = defaultdict(list)
    for row in selected:
        by_model[row['model']].append(row)
    return {
        'status': 'descriptive only; not a personality score or model effect',
        'diagnostics': diagnostics,
        'gap_hours': gap_hours,
        'episodes': len(episodes),
        'eligible_episodes': sum(len(e) >= 3 for e in episodes),
        'selected_replies': len(selected),
        'selected_conversations': len({r['conversation'] for r in selected}),
        'model_labels': {label: {'replies': len(rows),
                                  'conversations': len({r['conversation'] for r in rows}),
                                  'median_words': median(word_count(r['text']) for r in rows)}
                         for label, rows in sorted(by_model.items())},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--gap-hours', type=float, default=24)
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding='utf-8'))
    if not isinstance(data, dict) or set(data) != {'synthetic', 'messages', 'ratings'}:
        parser.error('Input requires synthetic, messages and ratings keys')
    if type(data['synthetic']) is not bool:
        parser.error('synthetic must be a boolean')
    result = analyze(data['messages'], args.gap_hours)
    result['data_kind'] = 'synthetic demonstration' if data['synthetic'] else 'private user-supplied data'
    result['behavior_codes'] = summarize_codes(data['ratings'])
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
