"""
File upload endpoints
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from typing import List
import logging
import shutil
from pathlib import Path

from ...core.config import settings
from ...core.schemas import AnalysisType

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/file")
async def upload_file(
    file: UploadFile = File(...),
    analysis_type: AnalysisType = Form(AnalysisType.GENERAL_REVIEW)
):
    """
    Upload a single file for analysis

    Returns the file path that can be used for analysis
    """
    try:
        # Validate file extension
        file_extension = Path(file.filename).suffix
        if file_extension not in settings.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"File type {file_extension} not allowed. Allowed: {settings.ALLOWED_EXTENSIONS}"
            )

        # Save file
        upload_path = Path(settings.UPLOAD_DIR) / file.filename
        with upload_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        logger.info(f"File uploaded: {file.filename}")

        return {
            "filename": file.filename,
            "file_path": str(upload_path),
            "size": upload_path.stat().st_size,
            "analysis_type": analysis_type
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading file: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/files")
async def upload_multiple_files(
    files: List[UploadFile] = File(...),
    analysis_type: AnalysisType = Form(AnalysisType.GENERAL_REVIEW)
):
    """
    Upload multiple files for batch analysis

    Returns a list of file paths
    """
    try:
        uploaded_files = []

        for file in files:
            # Validate file extension
            file_extension = Path(file.filename).suffix
            if file_extension not in settings.ALLOWED_EXTENSIONS:
                logger.warning(f"Skipping {file.filename} - invalid extension")
                continue

            # Save file
            upload_path = Path(settings.UPLOAD_DIR) / file.filename
            with upload_path.open("wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            uploaded_files.append({
                "filename": file.filename,
                "file_path": str(upload_path),
                "size": upload_path.stat().st_size
            })

        logger.info(f"Uploaded {len(uploaded_files)} files")

        return {
            "files": uploaded_files,
            "total": len(uploaded_files),
            "analysis_type": analysis_type
        }

    except Exception as e:
        logger.error(f"Error uploading files: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
