"""
Pydantic models for API request/response schemas
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum


class AnalysisType(str, Enum):
    """Types of code analysis"""
    GENERAL_REVIEW = "general_review"
    PERFORMANCE = "performance"
    SECURITY = "security"
    REFACTORING = "refactoring"
    EXPLANATION = "explanation"
    DIFF_REVIEW = "diff_review"


class Severity(str, Enum):
    """Issue severity levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class IssueType(str, Enum):
    """Types of issues"""
    CODE_SMELL = "code_smell"
    BUG = "bug"
    STYLE = "style"
    PERFORMANCE = "performance"
    SECURITY = "security"


# Request Models

class CodeSnippetRequest(BaseModel):
    """Request to analyze a code snippet"""
    code: str = Field(..., description="Code to analyze")
    language: str = Field(default="python", description="Programming language")
    analysis_type: AnalysisType = Field(default=AnalysisType.GENERAL_REVIEW)
    file_path: Optional[str] = Field(None, description="Optional file path for context")


class GitHubRepoRequest(BaseModel):
    """Request to analyze a GitHub repository"""
    repo_url: str = Field(..., description="GitHub repository URL")
    branch: str = Field(default="main", description="Branch to analyze")
    analysis_type: AnalysisType = Field(default=AnalysisType.GENERAL_REVIEW)
    file_patterns: Optional[List[str]] = Field(None, description="File patterns to include")


class FileUploadMetadata(BaseModel):
    """Metadata for uploaded files"""
    filename: str
    language: str
    analysis_type: AnalysisType = AnalysisType.GENERAL_REVIEW


# Response Models

class Issue(BaseModel):
    """Represents a code issue"""
    type: IssueType
    severity: Severity
    line_number: Optional[int] = None
    title: str
    description: str
    evidence: Optional[str] = None
    recommendation: str
    example: Optional[str] = None


class PerformanceOptimization(BaseModel):
    """Performance optimization suggestion"""
    type: str
    severity: Severity
    line_number: Optional[int] = None
    current_complexity: str
    optimized_complexity: str
    description: str
    recommendation: str
    code_before: str
    code_after: str
    expected_improvement: str


class SecurityVulnerability(BaseModel):
    """Security vulnerability"""
    type: str
    severity: Severity
    cwe_id: Optional[str] = None
    owasp_category: Optional[str] = None
    line_number: Optional[int] = None
    title: str
    description: str
    evidence: str
    exploit_scenario: str
    recommendation: str
    secure_code_example: str


class RefactoringStep(BaseModel):
    """Single refactoring step"""
    step: int
    type: str
    description: str
    reasoning: str
    before: str
    after: str


class ComplexityMetrics(BaseModel):
    """Code complexity metrics"""
    cyclomatic_complexity: Optional[int] = None
    cognitive_complexity: Optional[int] = None
    lines_of_code: int
    comment_ratio: Optional[float] = None
    maintainability_index: Optional[float] = None


class GeneralReviewResponse(BaseModel):
    """Response for general code review"""
    issues: List[Issue]
    overall_quality_score: int = Field(ge=0, le=100)
    summary: str
    complexity_metrics: Optional[ComplexityMetrics] = None


class PerformanceReviewResponse(BaseModel):
    """Response for performance optimization"""
    optimizations: List[PerformanceOptimization]
    overall_performance_score: int = Field(ge=0, le=100)
    estimated_speedup: str


class SecurityReviewResponse(BaseModel):
    """Response for security analysis"""
    vulnerabilities: List[SecurityVulnerability]
    security_score: int = Field(ge=0, le=100)
    risk_level: Severity


class RefactoringResponse(BaseModel):
    """Response for refactoring suggestions"""
    refactoring_steps: List[RefactoringStep]
    full_refactored_code: str
    improvements: Dict[str, Any]
    explanation: str


class ExplanationResponse(BaseModel):
    """Response for code explanation"""
    summary: str
    purpose: str
    walkthrough: List[Dict[str, str]]
    key_concepts: List[str]
    dependencies: List[str]
    complexity_analysis: str
    edge_cases: List[str]
    suggestions: List[str]


class AnalysisResponse(BaseModel):
    """Generic analysis response"""
    analysis_id: str
    analysis_type: AnalysisType
    timestamp: str
    file_path: Optional[str] = None
    language: str
    result: Dict[str, Any]  # Can hold any of the specific response types
    processing_time: float


class JobStatus(BaseModel):
    """Background job status"""
    job_id: str
    status: str  # pending, processing, completed, failed
    progress: int = Field(ge=0, le=100)
    message: Optional[str] = None
    result: Optional[AnalysisResponse] = None
    error: Optional[str] = None


# Benchmarking Models

class BenchmarkMetrics(BaseModel):
    """Metrics for benchmarking"""
    before: ComplexityMetrics
    after: ComplexityMetrics
    improvement_percentage: Dict[str, float]
    issues_found: int
    issues_fixed: int


class ComparisonResult(BaseModel):
    """Comparison between AutoDev and baseline"""
    tool: str
    issues_detected: int
    complexity_reduction: float
    quality_score: int
    processing_time: float
