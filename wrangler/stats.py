import pandas as pd
import numpy as np

def get_numeric_stats(df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes summary statistics for numeric columns.
    """
    numeric_df = df.select_dtypes(include=[np.number])
    if numeric_df.empty:
        return pd.DataFrame()
    
    # Generate basic descriptive stats
    desc = numeric_df.describe().transpose()
    
    # Calculate missing values
    missing_counts = numeric_df.isnull().sum()
    missing_pcts = (missing_counts / len(df)) * 100
    
    desc['missing_count'] = missing_counts
    desc['missing_pct'] = missing_pcts
    
    # Rearrange columns for a cleaner layout
    ordered_cols = ['count', 'mean', 'std', 'min', '50%', 'max', 'missing_count', 'missing_pct']
    # Filter only available columns (e.g. if std is missing for single row)
    actual_cols = [c for c in ordered_cols if c in desc.columns]
    
    return desc[actual_cols]

def get_categorical_stats(df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes summary statistics for categorical and non-numeric columns.
    """
    cat_df = df.select_dtypes(exclude=[np.number])
    if cat_df.empty:
        return pd.DataFrame()
    
    stats_list = []
    total_rows = len(df)
    
    for col in cat_df.columns:
        col_series = cat_df[col]
        missing_count = col_series.isnull().sum()
        missing_pct = (missing_count / total_rows) * 100
        
        non_null_series = col_series.dropna()
        unique_count = non_null_series.nunique()
        
        if not non_null_series.empty:
            modes = non_null_series.mode()
            mode_val = modes.iloc[0] if not modes.empty else np.nan
            mode_freq = non_null_series.value_counts().iloc[0] if not non_null_series.empty else 0
            mode_pct = (mode_freq / len(non_null_series)) * 100
        else:
            mode_val = np.nan
            mode_freq = 0
            mode_pct = 0.0
            
        stats_list.append({
            'column': col,
            'non_null_count': total_rows - missing_count,
            'unique_count': unique_count,
            'top_value': mode_val,
            'top_frequency': mode_freq,
            'top_percentage': mode_pct,
            'missing_count': missing_count,
            'missing_percentage': missing_pct
        })
        
    return pd.DataFrame(stats_list).set_index('column')

def run_group_by(df: pd.DataFrame, group_col: str, agg_col: str, agg_func: str = 'mean') -> pd.DataFrame:
    """
    Groups the dataframe by a column and aggregates another column using a specified function.
    """
    if group_col not in df.columns:
        raise ValueError(f"Group column '{group_col}' not found in dataset.")
    if agg_col not in df.columns:
        raise ValueError(f"Aggregation column '{agg_col}' not found in dataset.")
        
    valid_funcs = ['mean', 'sum', 'count', 'min', 'max', 'std', 'var', 'median']
    if agg_func not in valid_funcs:
        raise ValueError(f"Aggregation function '{agg_func}' is unsupported. Select from: {valid_funcs}")
        
    grouped = df.groupby(group_col)[agg_col].agg(agg_func).reset_index()
    grouped.rename(columns={agg_col: f"{agg_col}_{agg_func}"}, inplace=True)
    return grouped
