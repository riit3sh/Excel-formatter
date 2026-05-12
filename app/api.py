"""
FastAPI application for the Excel Formatter Tool.
"""
import os
import tempfile
import sys
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse

# Ensure the app module can be imported
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.schema_loader import load_schema
from app.formatter import ExcelFormatter
from app.exceptions import DataValidationError, FileValidationError, SchemaNotFoundError

app = FastAPI(
    title="Excel Formatter API",
    description="Production-ready API for validating and standardizing Excel datasets.",
    version="1.0.0"
)

def cleanup_files(*file_paths: str):
    """
    Background task to securely clean up temporary files after sending the response.
    """
    for file_path in file_paths:
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception:
            pass

@app.post("/format-excel")
async def format_excel(
    background_tasks: BackgroundTasks, 
    file: UploadFile = File(...),
    schema_name: str = "employee_schema"
):
    """
    Endpoint to safely process, validate, and format an uploaded Excel file.
    Returns the corrected file for immediate download.
    """
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(
            status_code=400, 
            detail="Invalid file format. Please upload an Excel file (.xlsx or .xls)."
        )

    # Initialize secure temp files
    with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp_in:
        tmp_in_path = tmp_in.name
    with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp_out:
        tmp_out_path = tmp_out.name

    try:
        # Write the uploaded file content to disk
        content = await file.read()
        with open(tmp_in_path, "wb") as f_in:
            f_in.write(content)

        # Inject dynamic schema and process file
        try:
            schema = load_schema(schema_name)
        except SchemaNotFoundError:
            raise HTTPException(status_code=400, detail=f"Schema '{schema_name}' not found.")
            
        formatter = ExcelFormatter(schema=schema)
        
        try:
            formatter.process_file(tmp_in_path, tmp_out_path)
        except DataValidationError as dve:
            # Trap validation rule violations explicitly for the client
            raise HTTPException(status_code=422, detail=f"Data Validation Error: {str(dve)}")
        except FileValidationError as fve:
            # Trap file integrity errors
            raise HTTPException(status_code=400, detail=f"File Error: {str(fve)}")
        except Exception as e:
            # Trap runtime formatting errors
            raise HTTPException(status_code=500, detail=f"Processing Error: {str(e)}")

        # Schedule the temporary files to be deleted AFTER the file has successfully streamed to the user
        background_tasks.add_task(cleanup_files, tmp_in_path, tmp_out_path)

        # Stream file response
        return FileResponse(
            path=tmp_out_path,
            filename=f"formatted_{file.filename}",
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    except HTTPException:
        # Cleanup files if an anticipated error triggered before streaming
        cleanup_files(tmp_in_path, tmp_out_path)
        raise
    except Exception as e:
        # Failsafe cleanup for severe crashes
        cleanup_files(tmp_in_path, tmp_out_path)
        raise HTTPException(status_code=500, detail=f"Unexpected Server Error: {str(e)}")
