"""
Main entry point for the Excel Formatter application.
"""
import os
import sys
import argparse
import logging
from pathlib import Path

# Add the parent directory to sys.path to allow running as a script
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.schema_loader import load_schema
from app.formatter import ExcelFormatter
from app.utils import setup_logging, ensure_directories
from app.exceptions import ExcelFormatterError, SchemaNotFoundError, FileValidationError, DataValidationError

def main():
    # Set up argument parser
    parser = argparse.ArgumentParser(description="Excel Column Formatter Tool")
    parser.add_argument("input_path", help="Path to the input Excel file")
    parser.add_argument("output_path", help="Path to save the formatted Excel file")
    parser.add_argument("--schema", default="employee_schema", help="Name of the schema to load (without .json)")
    args = parser.parse_args()

    # Set up logging
    logger = setup_logging(level=logging.INFO)
    logger.info("Starting Excel Formatter...")
    
    input_file = Path(args.input_path)
    output_file = Path(args.output_path)

    # Validate input file existence
    if not input_file.exists() or not input_file.is_file():
        logger.error(f"Input file not found: {input_file}")
        print(f"\n[ERROR] Input file does not exist: {input_file}")
        sys.exit(1)

    # Ensure output directory exists
    output_dir = output_file.parent
    ensure_directories([str(output_dir)])

    # Initialize Schema and Formatter
    try:
        schema = load_schema(args.schema)
    except SchemaNotFoundError as e:
        logger.error(str(e))
        print(f"\n[ERROR] Schema Error: {e}")
        sys.exit(1)
        
    formatter = ExcelFormatter(schema=schema)

    # Execute Formatting Pipeline
    try:
        logger.info(f"Processing file: {input_file}")
        formatter.process_file(str(input_file), str(output_file))
        logger.info(f"Successfully saved formatted file to: {output_file}")
        
        # Print clear success message to console
        print(f"\n[SUCCESS] File successfully formatted and saved to {output_file}")
        
    except DataValidationError as dve:
        # Catch validation errors specifically to display them cleanly
        logger.error(f"Validation failed: {dve}")
        print("\n[FAILED] Data Validation Error:")
        print(f" -> {dve}")
        sys.exit(1)
        
    except FileValidationError as fve:
        logger.error(f"File validation failed: {fve}")
        print("\n[FAILED] File Integrity Error:")
        print(f" -> {fve}")
        sys.exit(1)
        
    except ExcelFormatterError as efe:
        logger.error(f"General formatter error: {efe}")
        print(f"\n[FAILED] Formatter Error: {efe}")
        sys.exit(1)
        
    except Exception as e:
        # Catch unexpected errors
        logger.error(f"An unexpected error occurred: {e}", exc_info=True)
        print("\n[FAILED] An unexpected error occurred.")
        print(f" -> {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
