import os
import pandas as pd
import numpy as np

def load_data(file_path: str) -> pd.DataFrame:
    """
    Loads a CSV dataset using Pandas.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"CSV file not found at: {file_path}")
    
    try:
        # Load the CSV dataset
        df = pd.read_csv(file_path)
        print(f"Loaded dataset: {df.shape[0]} rows, {df.shape[1]} columns.")
        return df
    except Exception as e:
        raise ValueError(f"Error reading CSV file '{file_path}': {e}")

def save_data(df: pd.DataFrame, output_path: str) -> None:
    """
    Saves the cleaned dataset to a CSV file.
    """
    try:
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
        
        df.to_csv(output_path, index=False)
        print(f"Saved cleaned dataset ({df.shape[0]} rows, {df.shape[1]} columns) to: {output_path}")
    except Exception as e:
        raise IOError(f"Error saving CSV to '{output_path}': {e}")

def clean_data(
    df: pd.DataFrame,
    drop_duplicates: bool = False,
    null_threshold: float = None,
    impute_numeric: str = None,
    impute_categorical: str = None,
    convert_types: dict = None
) -> pd.DataFrame:
    """
    Performs data cleaning operations on the DataFrame.
    
    Args:
        df: Input DataFrame.
        drop_duplicates: Whether to drop duplicate rows.
        null_threshold: Float between 0 and 1. Columns with missing values ratio higher than this are dropped.
        impute_numeric: Strategy ('mean', 'median', 'mode') or constant to impute numeric columns.
        impute_categorical: Strategy ('mode' or a custom string) to impute categorical columns.
        convert_types: Dict mapping column name to python type or pandas type name (e.g. {'Pclass': 'str'}).
    """
    df_clean = df.copy()

    # 1. Drop duplicate rows
    if drop_duplicates:
        initial_rows = len(df_clean)
        df_clean = df_clean.drop_duplicates()
        dropped = initial_rows - len(df_clean)
        if dropped > 0:
            print(f"Dropped {dropped} duplicate rows.")

    # 2. Drop columns with excess missing values
    if null_threshold is not None:
        if not (0.0 <= null_threshold <= 1.0):
            raise ValueError("null_threshold must be between 0.0 and 1.0")
        
        null_ratios = df_clean.isnull().mean()
        cols_to_drop = null_ratios[null_ratios > null_threshold].index.tolist()
        if cols_to_drop:
            df_clean = df_clean.drop(columns=cols_to_drop)
            print(f"Dropped columns with missing values ratio > {null_threshold}: {cols_to_drop}")

    # 3. Impute missing values
    numeric_cols = df_clean.select_dtypes(include=[np.number]).columns
    categorical_cols = df_clean.select_dtypes(exclude=[np.number]).columns

    if impute_numeric:
        for col in numeric_cols:
            if df_clean[col].isnull().any():
                if impute_numeric == 'mean':
                    fill_value = df_clean[col].mean()
                elif impute_numeric == 'median':
                    fill_value = df_clean[col].median()
                elif impute_numeric == 'mode':
                    modes = df_clean[col].mode()
                    fill_value = modes.iloc[0] if not modes.empty else 0
                else:
                    # Treat it as a constant number
                    try:
                        fill_value = float(impute_numeric)
                    except ValueError:
                        raise ValueError(f"Invalid numeric imputation value/strategy: {impute_numeric}")
                
                df_clean[col] = df_clean[col].fillna(fill_value)
                print(f"Imputed numeric column '{col}' missing values with {impute_numeric} value: {fill_value:.2f}")

    if impute_categorical:
        for col in categorical_cols:
            if df_clean[col].isnull().any():
                if impute_categorical == 'mode':
                    modes = df_clean[col].mode()
                    fill_value = modes.iloc[0] if not modes.empty else 'Missing'
                else:
                    # Treat it as a custom string
                    fill_value = impute_categorical
                
                df_clean[col] = df_clean[col].fillna(fill_value)
                print(f"Imputed categorical column '{col}' missing values with: '{fill_value}'")

    # 4. Convert types
    if convert_types:
        for col, new_type in convert_types.items():
            if col in df_clean.columns:
                try:
                    df_clean[col] = df_clean[col].astype(new_type)
                    print(f"Converted column '{col}' to type '{new_type}'")
                except Exception as e:
                    print(f"Warning: Failed to convert column '{col}' to type '{new_type}': {e}")
            else:
                print(f"Warning: Column '{col}' not found for type conversion.")

    return df_clean
