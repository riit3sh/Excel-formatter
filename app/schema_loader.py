"""
Utility for loading schemas dynamically from JSON files.
"""
import json
from pathlib import Path
from typing import List

from app.schema import FormattingSchema, ColumnFormatConfig
from app.exceptions import SchemaNotFoundError

def get_schemas_dir() -> Path:
    """Returns the absolute path to the schemas directory."""
    return Path(__file__).resolve().parent.parent / "schemas"

def get_available_schemas() -> List[str]:
    """
    Returns a list of available schema names (without .json extension).
    """
    schemas_dir = get_schemas_dir()
    if not schemas_dir.exists():
        return []
    return [f.stem for f in schemas_dir.glob("*.json")]

def load_schema(schema_name: str) -> FormattingSchema:
    """
    Loads a JSON schema by name and maps it into a FormattingSchema object.
    Raises SchemaNotFoundError if the schema doesn't exist.
    """
    schemas_dir = get_schemas_dir()
    schema_path = schemas_dir / f"{schema_name}.json"
    
    if not schema_path.exists():
        raise SchemaNotFoundError(f"Schema file not found: {schema_path}")
        
    with open(schema_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    column_configs = [ColumnFormatConfig(**cfg) for cfg in data.get("column_configs", [])]
    expected_columns = data.get("expected_columns", [])
    column_aliases = data.get("column_aliases", {})
    
    return FormattingSchema(
        column_configs=column_configs,
        expected_columns=expected_columns,
        column_aliases=column_aliases
    )
