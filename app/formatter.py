"""
Core Excel formatting logic using pandas.
"""
import logging
from pathlib import Path
import pandas as pd

from app.schema import FormattingSchema
from app.validator import DataValidator
from app.utils import apply_aliases
from app.exceptions import FileValidationError, DataValidationError

logger = logging.getLogger("ExcelFormatter")

class ExcelFormatter:
    """
    Handles the loading, formatting, and saving of Excel files securely.
    """
    def __init__(self, schema: FormattingSchema):
        self.schema = schema
        self.validator = DataValidator(schema)

    def process_file(self, input_path: str, output_path: str) -> None:
        """
        Main pipeline to process an Excel file.
        Executes reading, cleaning, validation, formatting, and saving.
        
        Raises:
            FileValidationError: If the file is invalid, empty, or corrupted.
            DataValidationError: If the schema validation fails.
        """
        logger.info(f"Loading file from {input_path}")
        self._validate_file_type(input_path)
        df = self._read_file(input_path)

        logger.info("Cleaning headers and applying aliases")
        df = self._clean_headers(df)

        logger.info("Validating schema requirements")
        self._validate_schema(df)

        logger.info("Reordering columns and preserving extra data")
        df = self._reorder_columns(df)

        logger.info("Applying data formatting rules")
        df = self._apply_formatting(df)

        logger.info(f"Saving formatted file to {output_path}")
        self._save_file(df, output_path)
        logger.info("Processing complete.")

    def _validate_file_type(self, file_path: str) -> None:
        """
        Validates the existence and extension of the target file.
        """
        path = Path(file_path)
        if not path.exists():
            raise FileValidationError(f"File not found: {file_path}")
            
        if path.suffix.lower() not in ['.xlsx', '.xls']:
            raise FileValidationError(f"Invalid file extension: '{path.suffix}'. Only .xlsx and .xls are supported.")

    def _read_file(self, file_path: str) -> pd.DataFrame:
        """
        Reads the Excel file securely, trapping corruption or empty data states.
        """
        try:
            df = pd.read_excel(file_path)
        except ValueError as e:
            raise FileValidationError(f"Failed to read Excel file (possible corruption or unsupported format). Details: {e}")
        except Exception as e:
            raise FileValidationError(f"Unexpected error reading file: {e}")
            
        if df.empty:
            raise FileValidationError("The uploaded Excel file is completely empty.")
            
        return df

    def _clean_headers(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Normalizes headers and applies standard aliases in-place for performance.
        """
        raw_columns = df.columns.tolist()
        df.columns = apply_aliases(raw_columns, self.schema.column_aliases)
        return df

    def _validate_schema(self, df: pd.DataFrame) -> None:
        """
        Validates the DataFrame for duplicates and missing required columns.
        Raises DataValidationError if validation fails.
        """
        # Validate duplicate columns natively (will raise DataValidationError directly)
        self.validator.validate_duplicate_columns(df)
        
        # Validate expected columns natively
        missing_cols = self.validator.validate_required_columns(df, self.schema.expected_columns)
        if missing_cols:
            raise DataValidationError(f"Validation failed. Missing required columns: {missing_cols}")

    def _reorder_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Reorders columns via high-performance sets and reindexing.
        """
        expected_cols = self.schema.expected_columns
        expected_set = set(expected_cols)
        
        # Identify extra columns efficiently
        extra_cols = [col for col in df.columns if col not in expected_set]
        final_column_order = expected_cols + extra_cols
        
        # Vectorized reindexing prevents excessive memory copying
        return df.reindex(columns=final_column_order)

    def _apply_formatting(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Applies specific data type casting and formatting rules based on the schema config.
        Relies heavily on vectorized pandas coercions.
        """
        for config in self.schema.column_configs:
            col = config.column_name
            if col not in df.columns:
                continue
                
            logger.info(f"Formatting column: {col}")
            
            # Vectorized NA filling
            if config.fill_na_value is not None:
                df[col] = df[col].fillna(config.fill_na_value)
                
            # Vectorized datatype casting
            if config.target_type == 'datetime':
                df[col] = pd.to_datetime(df[col], format=config.date_format, errors='coerce')
            elif config.target_type == 'numeric':
                df[col] = pd.to_numeric(df[col], errors='coerce')
            elif config.target_type == 'string':
                df[col] = df[col].astype(str)
                
        return df

    def _save_file(self, df: pd.DataFrame, output_path: str) -> None:
        """
        Exports the formatted DataFrame securely.
        """
        try:
            df.to_excel(output_path, index=False)
        except Exception as e:
            raise FileValidationError(f"Failed to write output file to {output_path}. Details: {e}")
