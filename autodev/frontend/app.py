"""
AutoDev Streamlit UI
User-friendly interface for code analysis
"""

import streamlit as st
import requests
import json
from pathlib import Path
import time

# Page configuration
st.set_page_config(
    page_title="AutoDev - AI Code Reviewer",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API endpoint
API_BASE_URL = "http://localhost:8000/api/v1"


def main():
    """Main application"""

    # Title and description
    st.title("🚀 AutoDev - AI-Powered Code Reviewer & Optimizer")
    st.markdown("""
    **AutoDev** analyzes your code using advanced AI to detect bugs, suggest optimizations,
    and refactor code following best practices.
    """)

    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")

        # Analysis type selection
        analysis_type = st.selectbox(
            "Analysis Type",
            [
                "General Review",
                "Performance Optimization",
                "Security Scan",
                "Refactoring",
                "Code Explanation"
            ]
        )

        # Language selection
        language = st.selectbox(
            "Programming Language",
            ["python", "javascript", "typescript", "java", "cpp", "go", "rust"]
        )

        st.divider()

        # Input mode
        st.header("📥 Input Mode")
        input_mode = st.radio(
            "Choose input method:",
            ["Code Snippet", "File Upload", "GitHub Repository"]
        )

    # Main content area
    if input_mode == "Code Snippet":
        show_code_snippet_input(analysis_type, language)

    elif input_mode == "File Upload":
        show_file_upload_input(analysis_type, language)

    elif input_mode == "GitHub Repository":
        show_github_input(analysis_type)


def show_code_snippet_input(analysis_type: str, language: str):
    """Code snippet input interface"""

    st.header("📝 Code Snippet Analysis")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("Input Code")
        code_input = st.text_area(
            "Paste your code here:",
            height=400,
            placeholder=f"# Enter your {language} code here...",
            key="code_input"
        )

        file_path = st.text_input(
            "File path (optional):",
            placeholder="e.g., src/utils/helper.py"
        )

        analyze_button = st.button("🔍 Analyze Code", type="primary", use_container_width=True)

    with col2:
        st.subheader("Analysis Results")
        results_container = st.container()

    if analyze_button:
        if not code_input.strip():
            st.error("Please enter some code to analyze!")
            return

        with st.spinner("Analyzing code... This may take a moment."):
            try:
                # Call API
                result = analyze_code_snippet(
                    code=code_input,
                    language=language,
                    analysis_type=map_analysis_type(analysis_type),
                    file_path=file_path if file_path else None
                )

                # Display results
                with results_container:
                    display_analysis_results(result, analysis_type)

            except Exception as e:
                st.error(f"Error during analysis: {str(e)}")


def show_file_upload_input(analysis_type: str, language: str):
    """File upload input interface"""

    st.header("📁 File Upload Analysis")

    uploaded_file = st.file_uploader(
        "Upload a code file",
        type=["py", "js", "ts", "java", "cpp", "go", "rs", "rb", "php"]
    )

    if uploaded_file is not None:
        # Display file info
        st.info(f"**File:** {uploaded_file.name} | **Size:** {uploaded_file.size} bytes")

        # Read file content
        code_content = uploaded_file.read().decode("utf-8")

        col1, col2 = st.columns([1, 1])

        with col1:
            st.subheader("File Content")
            st.code(code_content, language=language)

        with col2:
            st.subheader("Analysis Results")
            results_container = st.container()

        if st.button("🔍 Analyze File", type="primary"):
            with st.spinner("Analyzing file..."):
                try:
                    result = analyze_code_snippet(
                        code=code_content,
                        language=language,
                        analysis_type=map_analysis_type(analysis_type),
                        file_path=uploaded_file.name
                    )

                    with results_container:
                        display_analysis_results(result, analysis_type)

                except Exception as e:
                    st.error(f"Error during analysis: {str(e)}")


def show_github_input(analysis_type: str):
    """GitHub repository input interface"""

    st.header("🐙 GitHub Repository Analysis")

    repo_url = st.text_input(
        "GitHub Repository URL:",
        placeholder="https://github.com/username/repository"
    )

    branch = st.text_input(
        "Branch:",
        value="main"
    )

    if st.button("🔍 Analyze Repository", type="primary"):
        if not repo_url:
            st.error("Please enter a repository URL!")
            return

        st.info("GitHub repository analysis is coming soon!")
        st.markdown("""
        This feature will:
        - Clone the repository
        - Index all code files
        - Run comprehensive analysis
        - Generate a detailed report
        """)


def analyze_code_snippet(
    code: str,
    language: str,
    analysis_type: str,
    file_path: str = None
) -> dict:
    """Call the API to analyze code snippet"""

    payload = {
        "code": code,
        "language": language,
        "analysis_type": analysis_type
    }

    if file_path:
        payload["file_path"] = file_path

    response = requests.post(
        f"{API_BASE_URL}/analyze/snippet",
        json=payload,
        timeout=60
    )

    if response.status_code == 200:
        return response.json()
    else:
        raise Exception(f"API error: {response.status_code} - {response.text}")


def display_analysis_results(result: dict, analysis_type: str):
    """Display analysis results in a nice format"""

    # Show processing time
    st.success(f"✅ Analysis completed in {result.get('processing_time', 0):.2f}s")

    # Get the actual result data
    result_data = result.get('result', {})

    if analysis_type == "General Review":
        display_general_review(result_data)

    elif analysis_type == "Performance Optimization":
        display_performance_review(result_data)

    elif analysis_type == "Security Scan":
        display_security_review(result_data)

    elif analysis_type == "Refactoring":
        display_refactoring_review(result_data)

    elif analysis_type == "Code Explanation":
        display_explanation(result_data)

    # Show raw JSON in expander
    with st.expander("🔍 View Raw JSON"):
        st.json(result)


def display_general_review(result: dict):
    """Display general review results"""

    # Overall score
    score = result.get('overall_quality_score', 0)
    st.metric("Overall Quality Score", f"{score}/100")

    # Summary
    if 'summary' in result:
        st.subheader("📋 Summary")
        st.info(result['summary'])

    # Issues
    issues = result.get('issues', [])

    if issues:
        st.subheader(f"🐛 Issues Found ({len(issues)})")

        # Group by severity
        critical = [i for i in issues if i.get('severity') == 'critical']
        high = [i for i in issues if i.get('severity') == 'high']
        medium = [i for i in issues if i.get('severity') == 'medium']
        low = [i for i in issues if i.get('severity') == 'low']

        # Display tabs for each severity
        tabs = st.tabs([
            f"🔴 Critical ({len(critical)})",
            f"🟠 High ({len(high)})",
            f"🟡 Medium ({len(medium)})",
            f"🟢 Low ({len(low)})"
        ])

        with tabs[0]:
            display_issues(critical)
        with tabs[1]:
            display_issues(high)
        with tabs[2]:
            display_issues(medium)
        with tabs[3]:
            display_issues(low)
    else:
        st.success("No issues found! 🎉")


def display_issues(issues: list):
    """Display a list of issues"""
    if not issues:
        st.info("No issues in this category")
        return

    for issue in issues:
        with st.expander(f"Line {issue.get('line_number', 'N/A')} - {issue.get('title', 'Issue')}"):
            st.markdown(f"**Type:** {issue.get('type', 'unknown')}")
            st.markdown(f"**Description:** {issue.get('description', '')}")

            if 'evidence' in issue and issue['evidence']:
                st.markdown("**Evidence:**")
                st.code(issue['evidence'])

            if 'recommendation' in issue:
                st.markdown("**Recommendation:**")
                st.success(issue['recommendation'])

            if 'example' in issue and issue['example']:
                st.markdown("**Example Fix:**")
                st.code(issue['example'])


def display_performance_review(result: dict):
    """Display performance optimization results"""

    st.subheader("⚡ Performance Optimizations")

    score = result.get('overall_performance_score', 0)
    st.metric("Performance Score", f"{score}/100")

    optimizations = result.get('optimizations', [])

    if optimizations:
        for opt in optimizations:
            with st.expander(
                f"Line {opt.get('line_number', 'N/A')} - {opt.get('current_complexity', '')} → {opt.get('optimized_complexity', '')}"
            ):
                st.markdown(f"**Type:** {opt.get('type', 'unknown')}")
                st.markdown(f"**Description:** {opt.get('description', '')}")
                st.markdown(f"**Expected Improvement:** {opt.get('expected_improvement', 'N/A')}")

                col1, col2 = st.columns(2)

                with col1:
                    st.markdown("**Before:**")
                    st.code(opt.get('code_before', ''))

                with col2:
                    st.markdown("**After:**")
                    st.code(opt.get('code_after', ''))

                st.markdown("**Recommendation:**")
                st.info(opt.get('recommendation', ''))
    else:
        st.success("Code is already well-optimized! 🎉")


def display_security_review(result: dict):
    """Display security scan results"""

    st.subheader("🔒 Security Analysis")

    score = result.get('security_score', 0)
    risk = result.get('risk_level', 'unknown')

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Security Score", f"{score}/100")

    with col2:
        risk_colors = {
            'critical': '🔴',
            'high': '🟠',
            'medium': '🟡',
            'low': '🟢'
        }
        st.metric("Risk Level", f"{risk_colors.get(risk, '⚪')} {risk.upper()}")

    vulnerabilities = result.get('vulnerabilities', [])

    if vulnerabilities:
        st.warning(f"Found {len(vulnerabilities)} potential vulnerabilities")

        for vuln in vulnerabilities:
            with st.expander(
                f"{vuln.get('severity', 'unknown').upper()} - {vuln.get('title', 'Vulnerability')}"
            ):
                st.markdown(f"**Type:** {vuln.get('type', 'unknown')}")
                st.markdown(f"**CWE ID:** {vuln.get('cwe_id', 'N/A')}")
                st.markdown(f"**OWASP Category:** {vuln.get('owasp_category', 'N/A')}")
                st.markdown(f"**Line:** {vuln.get('line_number', 'N/A')}")

                st.markdown("**Description:**")
                st.error(vuln.get('description', ''))

                st.markdown("**Exploit Scenario:**")
                st.warning(vuln.get('exploit_scenario', ''))

                st.markdown("**Vulnerable Code:**")
                st.code(vuln.get('evidence', ''))

                st.markdown("**Recommendation:**")
                st.success(vuln.get('recommendation', ''))

                if 'secure_code_example' in vuln:
                    st.markdown("**Secure Code:**")
                    st.code(vuln['secure_code_example'])
    else:
        st.success("No security vulnerabilities found! 🔒")


def display_refactoring_review(result: dict):
    """Display refactoring suggestions"""

    st.subheader("🔨 Refactoring Suggestions")

    if 'explanation' in result:
        st.info(result['explanation'])

    steps = result.get('refactoring_steps', [])

    if steps:
        for step in steps:
            with st.expander(f"Step {step.get('step', 'N/A')} - {step.get('type', 'unknown')}"):
                st.markdown(f"**Description:** {step.get('description', '')}")
                st.markdown(f"**Reasoning:** {step.get('reasoning', '')}")

                col1, col2 = st.columns(2)

                with col1:
                    st.markdown("**Before:**")
                    st.code(step.get('before', ''))

                with col2:
                    st.markdown("**After:**")
                    st.code(step.get('after', ''))

    if 'full_refactored_code' in result:
        st.subheader("📄 Full Refactored Code")
        st.code(result['full_refactored_code'])

    if 'improvements' in result:
        st.subheader("📊 Improvements")
        cols = st.columns(len(result['improvements']))

        for i, (key, value) in enumerate(result['improvements'].items()):
            with cols[i]:
                st.metric(key.replace('_', ' ').title(), value)


def display_explanation(result: dict):
    """Display code explanation"""

    st.subheader("📚 Code Explanation")

    if 'summary' in result:
        st.success(f"**Summary:** {result['summary']}")

    if 'purpose' in result:
        st.markdown("### Purpose")
        st.write(result['purpose'])

    if 'walkthrough' in result:
        st.markdown("### Code Walkthrough")

        for section in result['walkthrough']:
            with st.expander(f"Lines {section.get('line_range', 'N/A')}"):
                st.write(section.get('explanation', ''))

    cols = st.columns(3)

    with cols[0]:
        if 'key_concepts' in result:
            st.markdown("### 🔑 Key Concepts")
            for concept in result['key_concepts']:
                st.markdown(f"- {concept}")

    with cols[1]:
        if 'dependencies' in result:
            st.markdown("### 📦 Dependencies")
            for dep in result['dependencies']:
                st.markdown(f"- {dep}")

    with cols[2]:
        if 'edge_cases' in result:
            st.markdown("### ⚠️ Edge Cases")
            for case in result['edge_cases']:
                st.markdown(f"- {case}")

    if 'complexity_analysis' in result:
        st.markdown("### 📈 Complexity Analysis")
        st.info(result['complexity_analysis'])

    if 'suggestions' in result:
        st.markdown("### 💡 Suggestions")
        for suggestion in result['suggestions']:
            st.markdown(f"- {suggestion}")


def map_analysis_type(display_name: str) -> str:
    """Map display name to API analysis type"""
    mapping = {
        "General Review": "general_review",
        "Performance Optimization": "performance",
        "Security Scan": "security",
        "Refactoring": "refactoring",
        "Code Explanation": "explanation"
    }
    return mapping.get(display_name, "general_review")


if __name__ == "__main__":
    main()
