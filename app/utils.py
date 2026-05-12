"""
Utility functions for the Excel Formatter Tool.
"""
import logging
from pathlib import Path
from typing import List, Dict, Optional

def setup_logging(level: int = logging.INFO) -> logging.Logger:
    """
    Sets up basic logging configuration.
    """
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    return logging.getLogger("ExcelFormatter")

def ensure_directories(directories: List[str]) -> None:
    """
    Ensures that the specified directories exist.
    """
    for dir_path in directories:
        Path(dir_path).mkdir(parents=True, exist_ok=True)

def normalize_header(header: str) -> str:
    """
    Normalizes a column header by converting it to lowercase,
    replacing underscores with spaces, and stripping whitespace.
    
    Example:
        " Employee_Name " -> "employee name"
    """
    if not isinstance(header, str):
        header = str(header)
    return header.lower().replace("_", " ").strip()

def apply_aliases(columns: List[str], aliases: Optional[Dict[str, str]] = None) -> List[str]:
    """
    Normalizes all headers in the provided list and applies the alias mapping.
    This resolves unpredictable or messy column names into standardized headers
    for reliable downstream processing.
    """
    if aliases is None:
        aliases = {}

    standardized_headers = []
    for col in columns:
        normalized_col = normalize_header(col)
        # Apply alias mapping if the normalized column exists in the dictionary.
        # Otherwise, fallback to the stripped original column name.
        mapped_col = aliases.get(normalized_col, str(col).strip())
        standardized_headers.append(mapped_col)

    return standardized_headers
