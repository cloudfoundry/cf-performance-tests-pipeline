import json
import tempfile
import unittest
from pathlib import Path

import matplotlib.pyplot as plt
from generate_charts import main


class GenerateChartsTest(unittest.TestCase):
    def setUp(self):
        plt.switch_backend('Agg')
        self.addCleanup(plt.close, 'all')
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.directory = Path(temporary_directory.name)
        self.result_directory = self.directory / 'results' / 'example-test-results' / 'v1'
        self.result_directory.mkdir(parents=True)
        self.chart_directory = self.directory / 'charts' / 'example-test-results' / 'v1'

    def test_generates_charts_for_single_test(self):
        self.assert_charts_generated(['test-a'])

    def test_generates_charts_for_multiple_tests(self):
        self.assert_charts_generated(['test-a', 'test-b'])

    def assert_charts_generated(self, test_names):
        for timestamp in range(2):
            result = {
                'cfDeploymentVersion': 'v1.0.0',
                'capiVersion': '1.0.0',
                'timestamp': timestamp,
                'measurements': {
                    test_name: {
                        'request time': {
                            'Smallest': 1 + timestamp,
                            'Average': 2 + timestamp,
                            'Largest': 3 + timestamp,
                        }
                    }
                    for test_name in test_names
                },
            }
            result_path = self.result_directory / f'example-test-results-{timestamp}.json'
            result_path.write_text(json.dumps(result))

        main(str(self.directory / 'results'), str(self.directory / 'charts'))

        suffixes = [
            'detailed-chart',
            'detailed-chart-with-most-recent-runs',
            'simple-chart',
            'simple-chart-with-most-recent-runs',
        ]
        figure_numbers = plt.get_fignums()
        self.assertEqual(len(figure_numbers), len(suffixes))
        for figure_number, suffix in zip(figure_numbers, suffixes):
            with self.subTest(chart=suffix):
                chart_path = self.chart_directory / f'example-{suffix}.png'
                self.assertEqual(chart_path.read_bytes()[:8], b'\x89PNG\r\n\x1a\n')
                axes = plt.figure(figure_number).axes
                self.assertEqual(len(axes), len(test_names))
                expected_values = {'Average': [2, 3]}
                if suffix.startswith('detailed'):
                    expected_values = {'Smallest': [1, 2], 'Average': [2, 3], 'Largest': [3, 4]}
                for axis, test_name in zip(axes, test_names):
                    self.assertEqual(axis.get_title(), test_name)
                    self.assertEqual([line.get_label() for line in axis.lines], list(expected_values))
                    for line in axis.lines:
                        self.assertEqual(list(line.get_ydata()), expected_values[line.get_label()])


if __name__ == '__main__':
    unittest.main()
