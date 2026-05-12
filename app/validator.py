"""
Validation logic for input files and schemas.
"""
import pandas as pd
from typing import List, Dict, Any
from app.schema import FormattingSchema
from app.exceptions import DataValidationError

class DataValidator:
    """
    Validates the input DataFrame against the expected schema.
    """
    def __init__(self, schema: FormattingSchema):
        self.schema = schema
        self.validation_errors: List[str] = []
        self.missing_columns: List[str] = []

    def validate_required_columns(self, df: pd.DataFrame, expected_columns: List[str]) -> List[str]:
        """
        Checks for missing columns in the DataFrame based on expected columns.
        Returns a list of missing columns.
        """
        try:
            self.missing_columns = [col for col in expected_columns if col not in df.columns]
            if self.missing_columns:
                self.validation_errors.append(f"Missing required columns: {self.missing_columns}")
            return self.missing_columns
        except Exception as e:
            raise RuntimeError(f"Unexpected error during required column validation: {str(e)}")

    def validate_duplicate_columns(self, df: pd.DataFrame) -> None:
        """
        Detects duplicate headers in the DataFrame.
        Raises ValueError with meaningful errors if duplicates are found.
        """
        try:
            # Checks for duplicate column names. Note: pd.read_excel may auto-mangle duplicates 
            # (e.g. 'Col.1'), so this works best before mangling or for exact duplicates.
            duplicates = df.columns[df.columns.duplicated()].tolist()
            if duplicates:
                error_msg = f"Duplicate columns detected in input data: {duplicates}"
                self.validation_errors.append(error_msg)
                raise DataValidationError(error_msg)
        except DataValidationError:
            raise
        except Exception as e:
            raise RuntimeError(f"Unexpected error during duplicate column validation: {str(e)}")

    def generate_validation_report(self) -> Dict[str, Any]:
        """
        Returns a structured validation response summarizing any issues found.
        """
        is_valid = len(self.validation_errors) == 0
        return {
            "is_valid": is_valid,
            "status": "PASS" if is_valid else "FAIL",
            "missing_columns": self.missing_columns,
            "errors": self.validation_errors
        }

    def validate_columns_exist(self, df: pd.DataFrame) -> bool:
        """
        Ensures all columns defined in the schema exist in the DataFrame.
        Maintained for backward compatibility.
        """
        required_cols = [config.column_name for config in self.schema.column_configs]
        missing = self.validate_required_columns(df, required_cols)
        
        if missing:
            raise DataValidationError(f"Missing required columns in input file: {missing}")
            
        return True
