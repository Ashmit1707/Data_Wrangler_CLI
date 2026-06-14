import argparse
import sys
from wrangler.downloader import download_csv
from wrangler.cleaner import load_data, save_data, clean_data
from wrangler.stats import get_numeric_stats, get_categorical_stats, run_group_by
from wrangler.reporter import generate_report

def parse_convert_types(val: str) -> dict:
    """
    Parses a type-conversion string argument (e.g. "Pclass:str,Age:float")
    into a key-value dictionary.
    """
    if not val:
        return {}
    try:
        conversions = {}
        for pair in val.split(','):
            if ':' not in pair:
                raise argparse.ArgumentTypeError(f"Invalid format '{pair}'. Must be col_name:type")
            col, dtype = pair.split(':', 1)
            conversions[col.strip()] = dtype.strip()
        return conversions
    except Exception as e:
        raise argparse.ArgumentTypeError(
            f"Type conversion string must be formatted as col1:type1,col2:type2. Detail: {e}"
        )

def main_cli():
    """
    Creates and runs the command line interface parser.
    """
    parser = argparse.ArgumentParser(
        description="Data Wrangler CLI: Load, clean, analyze, and profile CSV datasets using Pandas."
    )
    subparsers = parser.add_subparsers(dest="command", required=True, help="Wrangler subcommand to execute")

    # Subparser for the 'download' command
    p_download = subparsers.add_parser("download", help="Download a remote CSV dataset (e.g. Titanic)")
    p_download.add_argument(
        "--url", "-u",
        type=str,
        default=None,
        help="URL of the remote CSV dataset. Defaults to the Titanic dataset if not specified."
    )
    p_download.add_argument(
        "--output", "-o",
        type=str,
        default="titanic.csv",
        help="Local file path where the downloaded CSV will be saved. Default: 'titanic.csv'"
    )

    # Subparser for the 'clean' command
    p_clean = subparsers.add_parser("clean", help="Clean dataset and save the output CSV")
    p_clean.add_argument(
        "--input", "-i",
        type=str,
        required=True,
        help="Path to the input CSV dataset."
    )
    p_clean.add_argument(
        "--output", "-o",
        type=str,
        required=True,
        help="Path where the cleaned CSV will be written."
    )
    p_clean.add_argument(
        "--drop-duplicates",
        action="store_true",
        help="Drop duplicate rows in the dataset."
    )
    p_clean.add_argument(
        "--null-threshold", "-t",
        type=float,
        default=None,
        help="Missing values ratio threshold (0.0 to 1.0) above which columns are dropped."
    )
    p_clean.add_argument(
        "--impute-numeric",
        type=str,
        default=None,
        help="Imputation strategy for numeric columns: 'mean', 'median', 'mode', or a numeric constant."
    )
    p_clean.add_argument(
        "--impute-categorical",
        type=str,
        default=None,
        help="Imputation value/strategy for categorical columns: 'mode' or a custom text value (e.g. 'Unknown')."
    )
    p_clean.add_argument(
        "--convert-types",
        type=parse_convert_types,
        default=None,
        help="Type conversions as a comma-separated list of col_name:type, e.g. 'Pclass:str,Survived:bool'"
    )

    # Subparser for the 'stats' command
    p_stats = subparsers.add_parser("stats", help="Compute summary statistics and aggregations")
    p_stats.add_argument(
        "--input", "-i",
        type=str,
        required=True,
        help="Path to the input CSV dataset."
    )
    p_stats.add_argument(
        "--group-by", "-g",
        type=str,
        default=None,
        help="Column to group by for custom aggregations."
    )
    p_stats.add_argument(
        "--agg-col", "-a",
        type=str,
        default=None,
        help="Target column to aggregate."
    )
    p_stats.add_argument(
        "--agg-func", "-f",
        type=str,
        default="mean",
        choices=['mean', 'sum', 'count', 'min', 'max', 'std', 'var', 'median'],
        help="Aggregation function to use when grouping. Default: 'mean'"
    )

    # Subparser for the 'report' command
    p_report = subparsers.add_parser("report", help="Generate a comprehensive Markdown summary report")
    p_report.add_argument(
        "--input", "-i",
        type=str,
        required=True,
        help="Path to the input CSV dataset."
    )
    p_report.add_argument(
        "--output", "-o",
        type=str,
        required=True,
        help="Path where the Markdown profiling report will be written."
    )
    p_report.add_argument(
        "--title", "-t",
        type=str,
        default="Data Wrangler Profiling Report",
        help="Title of the generated report. Default: 'Data Wrangler Profiling Report'"
    )

    args = parser.parse_args()

    try:
        if args.command == "download":
            download_csv(args.url, args.output)
            
        elif args.command == "clean":
            df = load_data(args.input)
            df_clean = clean_data(
                df,
                drop_duplicates=args.drop_duplicates,
                null_threshold=args.null_threshold,
                impute_numeric=args.impute_numeric,
                impute_categorical=args.impute_categorical,
                convert_types=args.convert_types
            )
            save_data(df_clean, args.output)
            
        elif args.command == "stats":
            df = load_data(args.input)
            
            # If user specifies group-by fields, run aggregation; otherwise print descriptive statistics.
            if args.group_by or args.agg_col:
                if not (args.group_by and args.agg_col):
                    parser.error("Both --group-by and --agg-col must be specified for aggregation.")
                
                print(f"\n--- Grouped Aggregation (Group By: '{args.group_by}', Aggregating: '{args.agg_col}' using '{args.agg_func}') ---")
                grouped = run_group_by(df, args.group_by, args.agg_col, args.agg_func)
                print(grouped.to_string(index=False))
            else:
                df_numeric = get_numeric_stats(df)
                df_categorical = get_categorical_stats(df)
                
                if not df_numeric.empty:
                    print("\n=== Descriptive Statistics (Numerical Columns) ===")
                    print(df_numeric.to_string())
                    
                if not df_categorical.empty:
                    print("\n=== Summary Statistics (Categorical/Non-Numerical Columns) ===")
                    print(df_categorical.to_string())
                    
        elif args.command == "report":
            df = load_data(args.input)
            generate_report(df, args.title, args.output)
            
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
