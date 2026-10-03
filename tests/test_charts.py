import copy
import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET
import build_charts

ROOT = Path(__file__).parents[1]
NS = {'s': 'http://www.w3.org/2000/svg'}


class ChartTests(unittest.TestCase):
    def setUp(self):
        self.results = json.loads((ROOT / 'research/results.json').read_text())

    def test_all_behavior_counts_equal_source(self):
        spec = build_charts.specifications(self.results)[0]
        self.assertEqual(len(spec['rows']), len(self.results['codes']))
        for row in spec['rows']:
            original = next(c for c in self.results['codes'] if c['id'] == row['key'])
            self.assertEqual(row['values'], [original[k] for k in ('present', 'absent', 'not_applicable', 'unknown')])
        self.assertEqual(spec['rows'][-1]['note'], '1 present / 1 eligible')

    def test_sampling_and_model_complements(self):
        _, sample, model = build_charts.specifications(self.results)
        self.assertEqual([r['values'] for r in sample['rows']], [[42, 0], [15, 21]])
        self.assertEqual(sum(sum(r['values']) for r in sample['rows']), 78)
        self.assertEqual([r['values'] for r in model['rows']], [[6], [5]])

    def test_svg_bar_lengths_and_counts(self):
        for spec in build_charts.specifications(self.results):
            tree = ET.fromstring(build_charts.svg(spec))
            bars = tree.findall('.//s:rect[@data-count]', NS)
            expected = [(r['key'], str(i), n) for r in spec['rows'] for i, n in enumerate(r['values']) if n]
            self.assertEqual([(b.attrib['data-row'], b.attrib['data-series'], int(b.attrib['data-count'])) for b in bars], expected)
            for bar in bars:
                self.assertAlmostEqual(float(bar.attrib['width']), int(bar.attrib['data-count']) * 600 / spec['maximum'], places=3)
                self.assertLessEqual(float(bar.attrib['x']) + float(bar.attrib['width']), 664.001)
            self.assertIn(spec['unit'] + ' (count)', ''.join(tree.itertext()))

    def test_no_private_inputs_or_active_svg_resources(self):
        for spec in build_charts.specifications(self.results):
            body = build_charts.svg(spec)
            for prohibited in ('<script', 'href=', '<image', '<foreignObject', '/Users/'):
                self.assertNotIn(prohibited, body)

    def test_deterministic_and_no_input_mutation(self):
        before = copy.deepcopy(self.results)
        template = (ROOT / 'charts.template.html').read_text()
        self.assertEqual(build_charts.build(self.results, template), build_charts.build(self.results, template))
        self.assertEqual(self.results, before)

    def test_page_and_svg_share_same_specification(self):
        fragment = build_charts.build(self.results, (ROOT / 'charts.template.html').read_text())['docs/charts.html']
        payload = fragment.split('id="personality-chart-data">', 1)[1].split('</script>', 1)[0]
        self.assertEqual(json.loads(payload), build_charts.specifications(self.results))
        self.assertNotIn('{{CHART_DATA}}', fragment)

    def test_bad_label_count_rejected(self):
        self.results['sample']['mixed_label_conversations'] = 12
        with self.assertRaises(ValueError):
            build_charts.specifications(self.results)


if __name__ == '__main__':
    unittest.main()
