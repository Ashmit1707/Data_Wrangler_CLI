import unittest
import pandas as pd
import numpy as np
from wrangler.cleaner import clean_data

class TestCleaner(unittest.TestCase):
    def setUp(self):
        # Create a sample DataFrame for cleaning tests
        self.df = pd.DataFrame({
            'A': [1, 2, 2, np.nan, 5],
            'B': ['foo', 'bar', 'bar', 'baz', np.nan],
            'C': [10.0, np.nan, np.nan, np.nan, 50.0]  # Null ratio = 0.6
        })

    def test_drop_duplicates(self):
        # Index 2 is a duplicate of index 1
        cleaned = clean_data(self.df, drop_duplicates=True)
        self.assertEqual(len(cleaned), 4)

    def test_null_threshold(self):
        # Column C has 3 nulls out of 5 rows (0.6). Threshold 0.5 should drop it.
        cleaned = clean_data(self.df, null_threshold=0.5)
        self.assertNotIn('C', cleaned.columns)
        self.assertIn('A', cleaned.columns)

    def test_impute_numeric_mean(self):
        # Mean of A (excluding nan): (1 + 2 + 2 + 5)/4 = 2.5
        cleaned = clean_data(self.df, impute_numeric='mean')
        self.assertEqual(cleaned['A'].iloc[3], 2.5)
        self.assertFalse(cleaned['A'].isnull().any())

    def test_impute_numeric_constant(self):
        cleaned = clean_data(self.df, impute_numeric='99')
        self.assertEqual(cleaned['A'].iloc[3], 99.0)

    def test_impute_categorical_mode(self):
        # Mode of B (excluding nan): 'bar'
        cleaned = clean_data(self.df, impute_categorical='mode')
        self.assertEqual(cleaned['B'].iloc[4], 'bar')
        self.assertFalse(cleaned['B'].isnull().any())

    def test_impute_categorical_custom(self):
        cleaned = clean_data(self.df, impute_categorical='Unknown')
        self.assertEqual(cleaned['B'].iloc[4], 'Unknown')

    def test_convert_types(self):
        # Convert A to str type
        cleaned = clean_data(self.df, convert_types={'A': 'str'})
        self.assertEqual(cleaned['A'].dtype, object)
        # Even nan is converted to string 'nan'
        self.assertEqual(cleaned['A'].iloc[3], 'nan')

if __name__ == '__main__':
    unittest.main()
