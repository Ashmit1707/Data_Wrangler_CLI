import unittest
import pandas as pd
from wrangler.reporter import df_to_markdown

class TestReporter(unittest.TestCase):
    def test_df_to_markdown_simple(self):
        df = pd.DataFrame({
            'col1': [1, 2],
            'col2': ['A', 'B']
        })
        md = df_to_markdown(df)
        expected_lines = [
            "| col1 | col2 |",
            "| --- | --- |",
            "| 1 | A |",
            "| 2 | B |"
        ]
        self.assertEqual(md.splitlines(), expected_lines)

    def test_df_to_markdown_empty(self):
        df = pd.DataFrame()
        md = df_to_markdown(df)
        self.assertEqual(md, "*No data available in this section.*")

if __name__ == '__main__':
    unittest.main()
