"""
Streamlit Web Interface for Excel Formatter Pipeline
"""
import streamlit as st
import tempfile
import os
import sys
import pandas as pd
from pathlib import Path

# Ensure the app module can be imported
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.schema import FormattingSchema
from app.formatter import ExcelFormatter
from app.utils import apply_aliases
from app.exceptions import DataValidationError, FileValidationError, ExcelFormatterError

st.set_page_config(page_title="Excel Formatter Pro", page_icon="📊", layout="centered")

st.title("📊 Excel Formatter Pro")
st.markdown("Upload your raw Excel file below to instantly standardize headers, reorder columns, and apply strict schema formatting.")

# Initialize a completely generic schema to allow arbitrary files
schema = FormattingSchema(column_configs=[], expected_columns=[], column_aliases={})

# Step 1: Upload File
uploaded_file = st.file_uploader("Select Raw Excel File (.xlsx, .xls)", type=["xlsx", "xls"])

if uploaded_file is not None:
    try:
        # Dynamically read the headers of the uploaded file to allow UI reordering
        # We read nrows=0 to optimize performance (only loads headers, not data)
        raw_df = pd.read_excel(uploaded_file, nrows=0)
        raw_columns = raw_df.columns.tolist()
        
        # Apply aliases so the user sees the final standardized names in the UI
        standardized_columns = apply_aliases(raw_columns, schema.column_aliases)
        
        st.divider()
        st.subheader("🛠 Dynamic Column Ordering")
        st.markdown("We've detected the headers in your file. Use the selector below to define their exact output order.")
        
        # Pre-populate the multiselect with all detected columns since we're fully generic
        default_selection = standardized_columns
        
        # Multiselect natively respects selection order, providing a clean proxy for drag-and-drop
        user_column_order = st.multiselect(
            "Specify desired output order (Unselected columns will be preserved and appended at the end)",
            options=standardized_columns,
            default=default_selection
        )
        
    except Exception as e:
        st.error(f"Could not read file headers: {e}")
        st.stop()

    # Step 2: Format Excel
    if st.button("Format Excel", type="primary"):
        with st.spinner("Processing file..."):
            try:
                # Use tempfile to manage disk reads/writes cleanly
                with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp_in:
                    tmp_in.write(uploaded_file.getvalue())
                    tmp_in_path = tmp_in.name
                    
                with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp_out:
                    tmp_out_path = tmp_out.name
                    
                # Dynamically inject the user's custom layout order into the backend schema
                schema.expected_columns = user_column_order
                
                # Run the pipeline
                formatter = ExcelFormatter(schema=schema)
                formatter.process_file(tmp_in_path, tmp_out_path)
                
                # Load the formatted data for download
                with open(tmp_out_path, "rb") as f:
                    processed_data = f.read()
                    
                # Cleanup temp files securely
                os.unlink(tmp_in_path)
                os.unlink(tmp_out_path)
                
                st.success("Data successfully validated and formatted! 🎉")
                
                # Step 3: Download Formatted File
                st.download_button(
                    label="⬇️ Download Formatted Excel",
                    data=processed_data,
                    file_name="formatted_data.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
                
            except DataValidationError as dve:
                st.error("⚠️ Data Validation Error")
                st.warning(str(dve))
            except FileValidationError as fve:
                st.error("⚠️ File Integrity Error")
                st.warning(str(fve))
            except ExcelFormatterError as efe:
                st.error("❌ Formatting Error")
                st.error(str(efe))
            except Exception as e:
                st.error("❌ An unexpected error occurred")
                st.exception(e)
