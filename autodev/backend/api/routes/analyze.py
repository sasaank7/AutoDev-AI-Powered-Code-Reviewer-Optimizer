"""
Code analysis endpoints
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, Any
import logging
import time
import uuid
from datetime import datetime

from ...core.schemas import (
    CodeSnippetRequest,
    AnalysisResponse,
    AnalysisType,
    JobStatus
)
from ....services.llm.orchestrator import AnalysisOrchestrator
from ....services.analysis.code_analyzer import CodeAnalyzer

logger = logging.getLogger(__name__)
router = APIRouter()

# In-memory job storage (in production, use Redis or database)
jobs_storage: Dict[str, JobStatus] = {}


@router.post("/snippet", response_model=AnalysisResponse)
async def analyze_code_snippet(request: CodeSnippetRequest):
    """
    Analyze a code snippet

    This endpoint performs immediate analysis on a code snippet.
    For large codebases, use the background job endpoints.
    """
    try:
        start_time = time.time()
        logger.info(f"Analyzing code snippet - Type: {request.analysis_type}, Language: {request.language}")

        # Initialize analyzers
        code_analyzer = CodeAnalyzer()
        orchestrator = AnalysisOrchestrator()

        # Perform static analysis first
        static_analysis = code_analyzer.analyze(request.code, request.language)

        # Perform LLM-based analysis
        result = await orchestrator.analyze(
            code=request.code,
            language=request.language,
            analysis_type=request.analysis_type,
            file_path=request.file_path,
            static_metrics=static_analysis
        )

        processing_time = time.time() - start_time

        response = AnalysisResponse(
            analysis_id=str(uuid.uuid4()),
            analysis_type=request.analysis_type,
            timestamp=datetime.utcnow().isoformat(),
            file_path=request.file_path,
            language=request.language,
            result=result,
            processing_time=processing_time
        )

        logger.info(f"Analysis completed in {processing_time:.2f}s")
        return response

    except Exception as e:
        logger.error(f"Error analyzing code snippet: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/snippet/async", response_model=JobStatus)
async def analyze_code_snippet_async(
    request: CodeSnippetRequest,
    background_tasks: BackgroundTasks
):
    """
    Analyze a code snippet asynchronously

    Returns a job ID that can be used to check the status
    """
    job_id = str(uuid.uuid4())

    # Create initial job status
    job_status = JobStatus(
        job_id=job_id,
        status="pending",
        progress=0,
        message="Analysis queued"
    )
    jobs_storage[job_id] = job_status

    # Add background task
    background_tasks.add_task(
        run_analysis_job,
        job_id,
        request
    )

    logger.info(f"Created async analysis job: {job_id}")
    return job_status


@router.get("/job/{job_id}", response_model=JobStatus)
async def get_job_status(job_id: str):
    """Get the status of an analysis job"""
    if job_id not in jobs_storage:
        raise HTTPException(status_code=404, detail="Job not found")

    return jobs_storage[job_id]


async def run_analysis_job(job_id: str, request: CodeSnippetRequest):
    """Background task to run analysis"""
    try:
        # Update status
        jobs_storage[job_id].status = "processing"
        jobs_storage[job_id].progress = 10
        jobs_storage[job_id].message = "Initializing analysis"

        start_time = time.time()

        # Initialize analyzers
        code_analyzer = CodeAnalyzer()
        orchestrator = AnalysisOrchestrator()

        jobs_storage[job_id].progress = 30
        jobs_storage[job_id].message = "Running static analysis"

        # Perform static analysis
        static_analysis = code_analyzer.analyze(request.code, request.language)

        jobs_storage[job_id].progress = 50
        jobs_storage[job_id].message = "Running AI analysis"

        # Perform LLM-based analysis
        result = await orchestrator.analyze(
            code=request.code,
            language=request.language,
            analysis_type=request.analysis_type,
            file_path=request.file_path,
            static_metrics=static_analysis
        )

        jobs_storage[job_id].progress = 90
        jobs_storage[job_id].message = "Finalizing results"

        processing_time = time.time() - start_time

        response = AnalysisResponse(
            analysis_id=str(uuid.uuid4()),
            analysis_type=request.analysis_type,
            timestamp=datetime.utcnow().isoformat(),
            file_path=request.file_path,
            language=request.language,
            result=result,
            processing_time=processing_time
        )

        # Update job status
        jobs_storage[job_id].status = "completed"
        jobs_storage[job_id].progress = 100
        jobs_storage[job_id].message = "Analysis completed"
        jobs_storage[job_id].result = response

        logger.info(f"Job {job_id} completed in {processing_time:.2f}s")

    except Exception as e:
        logger.error(f"Error in job {job_id}: {e}", exc_info=True)
        jobs_storage[job_id].status = "failed"
        jobs_storage[job_id].error = str(e)
        jobs_storage[job_id].message = "Analysis failed"


@router.post("/batch", response_model=JobStatus)
async def analyze_multiple_files(
    files: Dict[str, CodeSnippetRequest],
    background_tasks: BackgroundTasks
):
    """
    Analyze multiple files in batch

    Useful for analyzing entire projects or modules
    """
    job_id = str(uuid.uuid4())

    job_status = JobStatus(
        job_id=job_id,
        status="pending",
        progress=0,
        message=f"Batch analysis queued for {len(files)} files"
    )
    jobs_storage[job_id] = job_status

    background_tasks.add_task(
        run_batch_analysis_job,
        job_id,
        files
    )

    logger.info(f"Created batch analysis job: {job_id} with {len(files)} files")
    return job_status


async def run_batch_analysis_job(job_id: str, files: Dict[str, CodeSnippetRequest]):
    """Background task to run batch analysis"""
    try:
        jobs_storage[job_id].status = "processing"
        total_files = len(files)
        results = {}

        for idx, (file_path, request) in enumerate(files.items()):
            progress = int((idx / total_files) * 100)
            jobs_storage[job_id].progress = progress
            jobs_storage[job_id].message = f"Analyzing {file_path} ({idx + 1}/{total_files})"

            # Analyze each file
            code_analyzer = CodeAnalyzer()
            orchestrator = AnalysisOrchestrator()

            static_analysis = code_analyzer.analyze(request.code, request.language)
            result = await orchestrator.analyze(
                code=request.code,
                language=request.language,
                analysis_type=request.analysis_type,
                file_path=file_path,
                static_metrics=static_analysis
            )

            results[file_path] = result

        # Update job status
        jobs_storage[job_id].status = "completed"
        jobs_storage[job_id].progress = 100
        jobs_storage[job_id].message = "Batch analysis completed"
        jobs_storage[job_id].result = {
            "batch_results": results,
            "total_files": total_files
        }

        logger.info(f"Batch job {job_id} completed - {total_files} files analyzed")

    except Exception as e:
        logger.error(f"Error in batch job {job_id}: {e}", exc_info=True)
        jobs_storage[job_id].status = "failed"
        jobs_storage[job_id].error = str(e)
