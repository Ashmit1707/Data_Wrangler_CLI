# Data Wrangler CLI

A modular, Pandas-powered command-line interface (CLI) tool designed for downloading, cleaning, analyzing, and generating comprehensive profiling reports for CSV datasets.

## Features

-   📥 **Download:** Fetch datasets directly from a remote URL (defaults to the Titanic dataset).
-   🧼 **Clean:** Clean data using custom threshold filtering, duplicate row removal, numeric/categorical imputation strategies (mean, median, mode, or constant), and explicit column type conversions.
-   📊 **Stats:** Compute high-quality descriptive statistics for both numeric and categorical columns, and execute custom grouped aggregations.
-   📝 **Report:** Export complete dataset profiles into professionally formatted Markdown reports, including data quality metrics, value distributions, and previews.
-   🧪 **Testable:** Includes a modular test suite verifying all wrangling and reporting functionality.

---

## Installation & Setup

1.  **Clone the Repository:**
    ```bash
    git clone https://github.com/Ashmit1707/Data_Wrangler_CLI.git
    cd Data_Wrangler_CLI
    ```

2.  **Install Dependencies:**
    Make sure you have Python 3.8+ installed along with `pandas`, `numpy`, and `requests`:
    ```bash
    pip install pandas numpy requests
    ```

---

## CLI Usage Guide

The CLI is structured into four primary subcommands:

```bash
python main.py [download | clean | stats | report] [options]
```

### 1. Download Dataset (`download`)
Downloads a CSV dataset from a URL.
```bash
python main.py download --url <dataset_url> --output <filename.csv>
```
*   `--url`, `-u`: The URL of the CSV dataset (defaults to the standard Titanic dataset if omitted).
*   `--output`, `-o`: The local path to save the dataset (default: `titanic.csv`).

### 2. Clean Dataset (`clean`)
Cleans a dataset and exports the resulting CSV.
```bash
python main.py clean -i titanic.csv -o titanic_clean.csv --drop-duplicates --impute-numeric mean --impute-categorical mode
```
*   `--input`, `-i`: (Required) Input CSV path.
*   `--output`, `-o`: (Required) Output path for clean CSV.
*   `--drop-duplicates`: Flag to remove duplicate rows.
*   `--null-threshold`, `-t`: Drop columns where missing values exceed this ratio (0.0 to 1.0).
*   `--impute-numeric`: Impute numeric nulls using `mean`, `median`, `mode`, or a custom number.
*   `--impute-categorical`: Impute categorical nulls using `mode` or a custom string.
*   `--convert-types`: List of type conversions, formatted as `col:type,col2:type` (e.g., `Pclass:str,Survived:bool`).

### 3. Compute Summary Statistics (`stats`)
Display descriptive statistics or run grouped aggregations directly in your terminal.
```bash
# General descriptive stats (descriptive numeric metrics & categorical metrics)
python main.py stats -i titanic_clean.csv

# Grouped aggregation: survival rates by passenger class
python main.py stats -i titanic_clean.csv --group-by Pclass --agg-col Survived --agg-func mean
```
*   `--input`, `-i`: (Required) Input CSV path.
*   `--group-by`, `-g`: Column to group by.
*   `--agg-col`, `-a`: Column to aggregate.
*   `--agg-func`, `-f`: Aggregation function (`mean`, `sum`, `count`, `min`, `max`, `std`, `var`, `median`).

### 4. Export Profiling Report (`report`)
Generate a styled Markdown report profile of your dataset.
```bash
python main.py report -i titanic_clean.csv -o titanic_report.md --title "Titanic Dataset Summary Report"
```
*   `--input`, `-i`: (Required) Input CSV path.
*   `--output`, `-o`: (Required) Output Markdown file path.
*   `--title`, `-t`: Title of the report (default: "Data Wrangler Profiling Report").

---

## Running Automated Tests

Run the Python unit tests to verify local code updates:
```bash
python -m unittest discover -s tests
```
