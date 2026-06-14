import unittest
import pandas as pd
import numpy as np
from wrangler.stats import get_numeric_stats, get_categorical_stats, run_group_by

class TestStats(unittest.TestCase):
    def setUp(self):
        self.df = pd.DataFrame({
            'id': [1, 2, 3, 4],
            'age': [20.0, 30.0, np.nan, 40.0],
            'gender': ['M', 'F', 'M', np.nan]
        })

    def test_get_numeric_stats(self):
        stats = get_numeric_stats(self.df)
        self.assertIn('age', stats.index)
        self.assertEqual(stats.loc['age', 'count'], 3)
        self.assertEqual(stats.loc['age', 'mean'], 30.0)
        self.assertEqual(stats.loc['age', 'missing_count'], 1)

    def test_get_categorical_stats(self):
        stats = get_categorical_stats(self.df)
        self.assertIn('gender', stats.index)
        self.assertEqual(stats.loc['gender', 'non_null_count'], 3)
        self.assertEqual(stats.loc['gender', 'unique_count'], 2)
        self.assertEqual(stats.loc['gender', 'top_value'], 'M')

    def test_run_group_by(self):
        df_group = pd.DataFrame({
            'group': ['A', 'A', 'B', 'B'],
            'val': [10, 20, 30, 40]
        })
        res = run_group_by(df_group, 'group', 'val', 'mean')
        self.assertEqual(len(res), 2)
        self.assertEqual(res.loc[res['group'] == 'A', 'val_mean'].values[0], 15)
        self.assertEqual(res.loc[res['group'] == 'B', 'val_mean'].values[0], 35)

if __name__ == '__main__':
    unittest.main()
