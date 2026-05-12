"""
Custom exceptions for the Excel Formatter pipeline.
"""

class ExcelFormatterError(Exception):
    """Base exception for all formatter errors."""
    pass

class SchemaNotFoundError(ExcelFormatterError):
    """Raised when the requested organizational schema is not found."""
    pass

class FileValidationError(ExcelFormatterError):
    """Raised when an uploaded file is invalid (wrong extension, corrupted, empty)."""
    pass

class DataValidationError(ExcelFormatterError):
    """Raised when the data inside the file violates the expected schema constraints."""
    pass
