"""
Defines the schema and configuration for formatting rules.
"""
from dataclasses import dataclass
from typing import Dict, Optional, List

@dataclass
class ColumnFormatConfig:
    """
    Configuration for formatting a specific column.
    """
    column_name: str
    target_type: str  # e.g., 'datetime', 'numeric', 'string'
    date_format: Optional[str] = None
    fill_na_value: Optional[str] = None

class FormattingSchema:
    """
    Holds the overall formatting schema.
    """
    def __init__(
        self, 
        column_configs: List[ColumnFormatConfig],
        expected_columns: Optional[List[str]] = None,
        column_aliases: Optional[Dict[str, str]] = None
    ):
        self.column_configs = column_configs
        self.expected_columns = expected_columns if expected_columns is not None else []
        self.column_aliases = column_aliases if column_aliases is not None else {}

    def get_config(self, column_name: str) -> Optional[ColumnFormatConfig]:
        """
        Retrieves the configuration for a specific column if defined.
        """
        for config in self.column_configs:
            if config.column_name == column_name:
                return config
        return None
