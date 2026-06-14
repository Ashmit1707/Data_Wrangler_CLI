import os
import pandas as pd
from wrangler.stats import get_numeric_stats, get_categorical_stats

def df_to_markdown(df: pd.DataFrame) -> str:
    """
    Converts a Pandas DataFrame to a Markdown table format without external dependencies.
    """
    if df.empty:
        return "*No data available in this section.*"
    
    df_display = df.copy()
    
    # Format float columns for clean representation
    for col in df_display.columns:
        if pd.api.types.is_float_dtype(df_display[col]):
            df_display[col] = df_display[col].apply(
                lambda x: f"{x:.4f}".rstrip('0').rstrip('.') if pd.notnull(x) else ""
            )
            
    # Determine whether we need to include the index
    include_index = not isinstance(df_display.index, pd.RangeIndex) or df_display.index.name is not None
    
    if include_index:
        idx_name = df_display.index.name if df_display.index.name is not None else "Index/Metric"
        headers = [str(idx_name)] + [str(c) for c in df_display.columns]
        rows = []
        for idx, row in df_display.iterrows():
            idx_str = f"{idx:.4f}".rstrip('0').rstrip('.') if isinstance(idx, float) else str(idx)
            rows.append([idx_str] + [str(val) for val in row])
    else:
        headers = [str(c) for c in df_display.columns]
        rows = [[str(val) for val in row] for _, row in df_display.iterrows()]
        
    # Construct lines
    header_line = "| " + " | ".join(headers) + " |"
    separator_line = "| " + " | ".join(["---"] * len(headers)) + " |"
    row_lines = ["| " + " | ".join(row) + " |" for row in rows]
    
    return "\n".join([header_line, separator_line] + row_lines)

def generate_report(df: pd.DataFrame, title: str, output_path: str) -> None:
    """
    Analyzes the DataFrame and outputs a complete, styled Markdown summary report.
    """
    total_rows = len(df)
    total_cols = len(df.columns)
    duplicate_rows = df.duplicated().sum()
    
    # Memory estimation
    mem_bytes = df.memory_usage(deep=True).sum()
    if mem_bytes < 1024:
        memory_str = f"{mem_bytes} B"
    elif mem_bytes < 1024 * 1024:
        memory_str = f"{mem_bytes / 1024:.2f} KB"
    else:
        memory_str = f"{mem_bytes / (1024 * 1024):.2f} MB"
        
    # Schema and Data Quality Metrics
    schema_metrics = []
    for col in df.columns:
        nulls = df[col].isnull().sum()
        null_pct = (nulls / total_rows) * 100
        schema_metrics.append({
            'Column': col,
            'Data Type': str(df[col].dtype),
            'Non-Null Count': total_rows - nulls,
            'Missing Count': nulls,
            'Missing %': null_pct
        })
    df_schema = pd.DataFrame(schema_metrics)
    
    # Compute descriptive statistical segments
    df_numeric_stats = get_numeric_stats(df)
    df_categorical_stats = get_categorical_stats(df)
    
    # Dataset Preview (first 10 rows)
    df_preview = df.head(10)
    
    # Build Markdown Content
    lines = [
        f"# {title}\n",
        "## Executive Summary\n",
        f"- **Total Rows:** {total_rows}",
        f"- **Total Columns:** {total_cols}",
        f"- **Duplicate Rows Count:** {duplicate_rows}",
        f"- **Estimated Memory Footprint:** {memory_str}\n",
        "## Dataset Schema & Missing Data Report\n",
        df_to_markdown(df_schema) + "\n"
    ]
    
    if not df_numeric_stats.empty:
        lines.extend([
            "## Summary Statistics (Numerical Columns)\n",
            df_to_markdown(df_numeric_stats) + "\n"
        ])
        
    if not df_categorical_stats.empty:
        lines.extend([
            "## Summary Statistics (Categorical Columns)\n",
            df_to_markdown(df_categorical_stats) + "\n"
        ])
        
    lines.extend([
        "## Preview of Raw Data (Top 10 Records)\n",
        df_to_markdown(df_preview) + "\n"
    ])
    
    report_content = "\n".join(lines)
    
    # Write to target path
    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(report_content)
        
    print(f"Summary report generated successfully at: {os.path.abspath(output_path)}")
