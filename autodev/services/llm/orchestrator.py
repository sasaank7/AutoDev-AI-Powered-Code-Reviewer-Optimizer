"""
LLM Analysis Orchestrator
Coordinates LLM-based code analysis
"""

import logging
import json
from typing import Dict, Any, Optional
import asyncio

from .providers import LLMProviderFactory
from ...prompts.templates import PromptTemplates
from ...backend.core.schemas import AnalysisType
from ...backend.core.config import settings

logger = logging.getLogger(__name__)


class AnalysisOrchestrator:
    """
    Orchestrates code analysis using LLMs and RAG
    """

    def __init__(self):
        """Initialize the orchestrator"""
        self.llm_provider = LLMProviderFactory.create_provider(settings.LLM_PROVIDER)
        self.prompt_templates = PromptTemplates()

    async def analyze(
        self,
        code: str,
        language: str,
        analysis_type: AnalysisType,
        file_path: Optional[str] = None,
        static_metrics: Optional[Dict[str, Any]] = None,
        rag_context: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Perform code analysis

        Args:
            code: Source code to analyze
            language: Programming language
            analysis_type: Type of analysis to perform
            file_path: Optional file path for context
            static_metrics: Static analysis metrics
            rag_context: Retrieved context from RAG system

        Returns:
            Analysis results as dictionary
        """
        try:
            logger.info(f"Starting {analysis_type} analysis for {language} code")

            # Prepare RAG context
            if rag_context is None:
                rag_context = "No additional context available"

            # Prepare complexity metrics string
            complexity_str = self._format_complexity_metrics(static_metrics)

            # Get the appropriate prompt template
            prompt_template_name = self._get_template_name(analysis_type)

            # Generate prompt
            prompt = self.prompt_templates.get_prompt(
                prompt_template_name,
                code=code,
                language=language,
                file_path=file_path or "Unknown",
                rag_context=rag_context,
                complexity_metrics=complexity_str
            )

            # Get system prompt
            system_prompt = self.prompt_templates.get_system_prompt()

            # Call LLM
            logger.info("Calling LLM provider...")
            response = await self.llm_provider.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=0.3,  # Lower temperature for more consistent analysis
                max_tokens=4000
            )

            # Parse response
            result = self._parse_llm_response(response, analysis_type)

            # Enhance with static metrics
            if static_metrics:
                result["static_analysis"] = static_metrics

            logger.info(f"Analysis completed successfully")
            return result

        except Exception as e:
            logger.error(f"Error during analysis: {e}", exc_info=True)
            raise

    def _get_template_name(self, analysis_type: AnalysisType) -> str:
        """Map analysis type to template name"""
        mapping = {
            AnalysisType.GENERAL_REVIEW: "GENERAL_REVIEW",
            AnalysisType.PERFORMANCE: "PERFORMANCE_OPTIMIZATION",
            AnalysisType.SECURITY: "SECURITY_SCAN",
            AnalysisType.REFACTORING: "REFACTORING",
            AnalysisType.EXPLANATION: "CODE_EXPLANATION",
            AnalysisType.DIFF_REVIEW: "DIFF_REVIEW"
        }
        return mapping.get(analysis_type, "GENERAL_REVIEW")

    def _format_complexity_metrics(self, metrics: Optional[Dict[str, Any]]) -> str:
        """Format complexity metrics for prompt"""
        if not metrics:
            return "Not calculated"

        parts = []
        if "cyclomatic_complexity" in metrics:
            parts.append(f"Cyclomatic: {metrics['cyclomatic_complexity']}")
        if "lines_of_code" in metrics:
            parts.append(f"LOC: {metrics['lines_of_code']}")
        if "maintainability_index" in metrics:
            parts.append(f"Maintainability: {metrics['maintainability_index']:.2f}")

        return ", ".join(parts) if parts else "Not calculated"

    def _parse_llm_response(
        self,
        response: str,
        analysis_type: AnalysisType
    ) -> Dict[str, Any]:
        """
        Parse LLM response into structured format

        The LLM is prompted to return JSON, so we extract and parse it
        """
        try:
            # Try to find JSON in the response
            # LLMs sometimes wrap JSON in markdown code blocks
            response = response.strip()

            # Remove markdown code block if present
            if response.startswith("```json"):
                response = response[7:]
            if response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]

            response = response.strip()

            # Parse JSON
            result = json.loads(response)
            return result

        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse LLM response as JSON: {e}")
            logger.debug(f"Response was: {response[:500]}...")

            # Fallback: return raw response
            return {
                "raw_response": response,
                "parse_error": str(e),
                "note": "LLM did not return valid JSON. This is the raw response."
            }

    async def analyze_batch(
        self,
        files: Dict[str, Dict[str, Any]],
        analysis_type: AnalysisType
    ) -> Dict[str, Dict[str, Any]]:
        """
        Analyze multiple files in batch

        Args:
            files: Dictionary mapping file paths to file data
            analysis_type: Type of analysis to perform

        Returns:
            Dictionary mapping file paths to analysis results
        """
        logger.info(f"Starting batch analysis of {len(files)} files")

        # Create analysis tasks
        tasks = []
        file_paths = []

        for file_path, file_data in files.items():
            task = self.analyze(
                code=file_data["code"],
                language=file_data["language"],
                analysis_type=analysis_type,
                file_path=file_path,
                static_metrics=file_data.get("static_metrics"),
                rag_context=file_data.get("rag_context")
            )
            tasks.append(task)
            file_paths.append(file_path)

        # Run analyses concurrently (with some limit to avoid rate limits)
        results = {}
        batch_size = 5  # Analyze 5 files at a time

        for i in range(0, len(tasks), batch_size):
            batch_tasks = tasks[i:i + batch_size]
            batch_paths = file_paths[i:i + batch_size]

            batch_results = await asyncio.gather(*batch_tasks, return_exceptions=True)

            for path, result in zip(batch_paths, batch_results):
                if isinstance(result, Exception):
                    logger.error(f"Error analyzing {path}: {result}")
                    results[path] = {"error": str(result)}
                else:
                    results[path] = result

        logger.info(f"Batch analysis completed: {len(results)} files")
        return results
