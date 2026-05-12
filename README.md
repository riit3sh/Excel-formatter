# Excel Formatter Pipeline

A production-ready, CLI-based Python utility designed to standardize, validate, and cleanly format incoming Excel datasets into predictable schemas.

## Project Overview

In real-world data processing, analysts and downstream systems frequently encounter Excel files with unpredictable column casing, trailing spaces, or minor naming variations (e.g., `Employee_Name` vs. `emp name`). 

This project tackles that problem by defining a rigid, scalable `FormattingSchema`. It robustly ingests raw Excel data, standardizes column names through an alias mapping system, validates the necessary components, reorders columns, casts data types securely, and exports a standardized output payload—preserving 100% of the original data.

## Features

- **Schema Validation Engine**: Instantly validates files to ensure no expected columns are missing and checks for mangled duplicate column headers.
- **Header Normalization & Aliasing**: Maps messy real-world headers to canonical names (e.g. `department ` → `Dept`).
- **Data Type Casting**: Safely coerces specific columns into expected formats (e.g. strict numerics, clean strings, standard datetimes).
- **Graceful Data Preservation**: Mandated schemas are enforced at the start of the output file, but any unexpected "extra" columns are safely preserved and appended to the tail of the dataset.
- **Robust Error Handling**: Wraps execution in graceful exception blocks, returning clear CLI error messages without leaking stack traces to end users.
- **Extensible Architecture**: Code is split neatly across domain modules (`formatter`, `schema`, `validator`, `utils`).

## Folder Structure

```text
excel_formatter/
├── app/
│   ├── __init__.py       # Package definition
│   ├── main.py           # CLI entrypoint
│   ├── formatter.py      # Core Pandas orchestration logic
│   ├── validator.py      # Schema constraints and data checks
│   ├── schema.py         # Configurable Dataclasses and expected mappings
│   └── utils.py          # Functional string normalization and aliases
├── input/                # Default directory for raw datasets
├── output/               # Default directory for processed exports
├── requirements.txt      # Project dependencies
└── README.md             # Project documentation
```

## Installation

This application relies on `pandas` and `openpyxl`. We recommend running this inside an isolated virtual environment.

1. **Initialize the Virtual Environment**
   ```bash
   python -m venv venv
   ```

2. **Activate the Environment**
   - **Windows:** `venv\Scripts\activate`
   - **macOS/Linux:** `source venv/bin/activate`

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Usage Examples

The tool is invoked directly from the command line, requiring an `input_path` and `output_path`.

```bash
python app/main.py input/raw_data.xlsx output/clean_data.xlsx
```

**Help Command:**
```bash
python app/main.py -h
```

## Example Input / Output

### Raw Input (Unpredictable)
| emp name |   Age   | department | Extra Notes |
|----------|---------|------------|-------------|
| Alice    | 29      | Sales      | New hire    |
| Bob      | thirty  | IT         | NA          |

### Processed Output (Standardized)
*Notice the standardized capitalization, correct column order, numeric coercion (invalid 'thirty' safely coerced to NaN/null), and preservation of the unmapped 'Extra Notes' column at the end.*

| Name  | Age | Dept  | Extra Notes |
|-------|-----|-------|-------------|
| Alice | 29.0| Sales | New hire    |
| Bob   | NaN | IT    | NA          |

## Error Handling

The application provides meaningful terminal feedback when validations fail. It actively checks for:
- Missing files (`[ERROR] Input file does not exist`)
- Duplicate columns (`Duplicate columns detected in input data`)
- Missing schema columns (`Missing required columns: ['Name', 'Dept']`)

Instead of throwing a raw Pandas traceback, the CLI intercepts these validations and presents concise `[FAILED]` blocks detailing exactly what data is missing from the submitted Excel.

## Future Improvements

- **Batch Processing**: Introduce a flag to process an entire directory of `.xlsx` files simultaneously.
- **Config Driven Schemas**: Move the hardcoded `FormattingSchema` and `COLUMN_ALIASES` into a dynamic `schema.yaml` or `.json` file so analysts can update targets without touching the source code.
- **Enhanced Data Imputation**: Support fallback/default values for different business cases.
- **Direct Database Export**: Provide functionality to dump the sanitized Pandas DataFrame directly into PostgreSQL or Snowflake using SQLAlchemy.
