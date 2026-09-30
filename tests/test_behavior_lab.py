import copy
import json
from pathlib import Path
import unittest
import behavior_lab as lab


def message(mid, role='assistant', text='Visible reply', model='demo', time='2025-01-01T10:00:00Z', visibility='visible'):
    return dict(id=mid, conversation='example', role=role, text=text,
                timestamp=time, model=model, visibility=visibility)


class ExtractionTests(unittest.TestCase):
    def test_progress_and_internal_are_not_separate_replies(self):
        rows = [message('u', 'user'), message('p'), message('h', visibility='internal'), message('a')]
        replies, _ = lab.terminal_replies(rows)
        self.assertEqual([r['id'] for r in replies], ['a'])

    def test_tool_ending_rejected(self):
        replies, diag = lab.terminal_replies([message('u', 'user'), message('a'), message('t', 'tool')])
        self.assertEqual(replies, [])
        self.assertEqual(diag['rejected_blocks'], 1)

    def test_internal_ending_rejected(self):
        self.assertEqual(lab.terminal_replies([message('u', 'user'), message('a', visibility='internal')])[0], [])

    def test_empty_and_orphan_rejected(self):
        self.assertEqual(lab.terminal_replies([message('a')])[0], [])
        self.assertEqual(lab.terminal_replies([message('u', 'user'), message('a', text=' ')])[0], [])

    def test_model_and_unknown_transitions(self):
        rows = [message('u1', 'user'), message('a1'), message('u2', 'user'), message('a2', model='unknown')]
        self.assertEqual(len(lab.split_episodes(lab.terminal_replies(rows)[0])), 2)

    def test_long_gap_on_user_splits_episode(self):
        rows = [message('u1', 'user'), message('a1'),
                message('u2', 'user', time='2025-01-03T10:00:00Z'), message('a2', time='2025-01-03T10:00:01Z')]
        replies, _ = lab.terminal_replies(rows)
        self.assertEqual(len(lab.split_episodes(replies, 24)), 2)
        self.assertEqual(len(lab.split_episodes(replies, 168)), 1)

    def test_gap_survives_rejected_block(self):
        rows = [message('u1', 'user'), message('a1'), message('u2', 'user', time='2025-01-03T10:00:00Z'),
                message('t', 'tool', time='2025-01-03T10:00:01Z'), message('u3', 'user', time='2025-01-03T10:00:02Z'),
                message('a3', time='2025-01-03T10:00:03Z')]
        self.assertEqual(len(lab.split_episodes(lab.terminal_replies(rows)[0], 24)), 2)

    def test_exact_threshold_not_split(self):
        rows = [message('u1', 'user'), message('a1'), message('u2', 'user', time='2025-01-02T10:00:00Z'),
                message('a2', time='2025-01-02T10:00:00Z')]
        self.assertEqual(len(lab.split_episodes(lab.terminal_replies(rows)[0], 24)), 1)

    def test_small_timestamp_overlap_preserves_order(self):
        replies, diag = lab.terminal_replies([message('u', 'user'), message('a', time='2025-01-01T09:59:59Z')])
        self.assertEqual(replies[0]['id'], 'a')
        self.assertEqual(diag['timestamp_overlaps'], 1)

    def test_large_reversal_fails(self):
        with self.assertRaises(ValueError):
            lab.terminal_replies([message('u', 'user'), message('a', time='2025-01-01T08:00:00Z')])

    def test_duplicate_identity_fails(self):
        with self.assertRaises(ValueError):
            lab.terminal_replies([message('u', 'user'), message('u')])

    def test_explicit_schema_and_timezone(self):
        for row in [dict(message('a'), secret='unwanted'), dict(message('a'), model=''),
                    message('a', time='2025-01-01T10:00:00')]:
            with self.assertRaises(ValueError):
                lab.terminal_replies([row])

    def test_threshold_validation(self):
        for value in (0, -1, float('nan'), float('inf')):
            with self.assertRaises(ValueError):
                lab.split_episodes([], value)

    def test_first_middle_last_first_and_last_eligible(self):
        episodes = [[dict(conversation='x', id=f'{j}-{i}') for i in range(5)] for j in range(3)]
        self.assertEqual([r['id'] for r in lab.sample_positions(episodes)], ['0-0', '0-2', '0-4', '2-0', '2-2', '2-4'])
        self.assertEqual(lab.sample_positions([episodes[0][:2]]), [])

    def test_demo_deterministic_and_inputs_unchanged(self):
        data = json.loads((Path(__file__).parents[1] / 'examples/synthetic.json').read_text())
        original = copy.deepcopy(data)
        first = lab.analyze(data['messages'])
        self.assertEqual(first, lab.analyze(data['messages']))
        self.assertEqual(data, original)
        self.assertEqual((first['selected_replies'], first['episodes'], first['selected_conversations']), (6, 3, 2))

    def test_empty_input(self):
        self.assertEqual(lab.analyze([])['selected_replies'], 0)


class RatingTests(unittest.TestCase):
    def test_na_and_unknown_not_absence(self):
        rows = [dict(card=str(i), codes={d:c for d in lab.DIMENSIONS}) for i,c in enumerate(lab.CODES)]
        result = lab.summarize_codes(rows)['evaluative_praise']
        self.assertEqual(result, dict(present=1, absent=1, not_applicable=1, unknown=1, observed_denominator=2))

    def test_invalid_or_incomplete_codes_rejected(self):
        for codes in ({}, {d:0 for d in lab.DIMENSIONS}):
            with self.assertRaises(ValueError):
                lab.summarize_codes([dict(card='x', codes=codes)])

    def test_duplicate_rating_rejected(self):
        row = dict(card='x', codes={d:'unknown' for d in lab.DIMENSIONS})
        with self.assertRaises(ValueError):
            lab.summarize_codes([row, row])


if __name__ == '__main__':
    unittest.main()
