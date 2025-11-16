# AutoDev Architecture

## System Architecture Diagram

```mermaid
graph TB
    subgraph "Input Layer"
        A[User Interface] --> B[GitHub Repo]
        A --> C[Local Upload]
        A --> D[Code Snippet]
    end

    subgraph "Ingestion Layer"
        B --> E[GitHub API Client]
        C --> F[File Parser]
        D --> F
        E --> F
        F --> G[Code Analyzer]
        G --> H[AST Parser]
        G --> I[Complexity Analyzer]
    end

    subgraph "Storage Layer"
        F --> J[Vector Store - FAISS/Chroma]
        F --> K[Metadata DB]
        L[Embedding Model] --> J
    end

    subgraph "RAG Layer"
        M[Query] --> N[Retriever]
        J --> N
        N --> O[Context Builder]
        P[Documentation Index] --> N
        Q[Style Guide Index] --> N
    end

    subgraph "LLM Layer"
        O --> R[Prompt Engine]
        R --> S{LLM Provider}
        S --> T[GPT-4]
        S --> U[CodeLlama]
        S --> V[DeepSeek-Coder]
    end

    subgraph "Analysis Layer"
        T --> W[Response Parser]
        U --> W
        V --> W
        W --> X[Issue Detector]
        W --> Y[Performance Optimizer]
        W --> Z[Refactoring Engine]
    end

    subgraph "Evaluation Layer"
        X --> AA[Metrics Calculator]
        Y --> AA
        Z --> AA
        AA --> AB[Complexity Metrics]
        AA --> AC[Quality Scores]
        AA --> AD[Benchmark Comparisons]
    end

    subgraph "Output Layer"
        X --> AE[Report Generator]
        Y --> AE
        Z --> AE
        AA --> AE
        AE --> AF[Diff View]
        AE --> AG[Issue Report]
        AE --> AH[Refactored Code]
        AE --> AI[Explanation Panel]
    end

    AF --> A
    AG --> A
    AH --> A
    AI --> A

    style A fill:#4CAF50
    style S fill:#2196F3
    style J fill:#FF9800
    style AE fill:#9C27B0
```

## Component Breakdown

### 1. Input Layer
- **Streamlit/Gradio UI**: User-facing interface
- **GitHub Integration**: Clone and analyze repositories
- **File Upload**: Local codebase upload
- **Snippet Input**: Direct code paste

### 2. Ingestion Layer
- **File Parser**: Extracts files, functions, classes
- **AST Parser**: Python `ast` module for syntax tree analysis
- **Complexity Analyzer**: Radon for cyclomatic complexity
- **Language Detector**: pygments/tree-sitter for multi-language support

### 3. Storage Layer
- **Vector Store**: FAISS or ChromaDB for semantic search
- **Embedding Model**: bge-large or OpenAI embeddings
- **Metadata DB**: SQLite for file/function metadata
- **Cache**: Redis for performance

### 4. RAG Layer
- **LangChain/LlamaIndex**: Orchestration
- **Document Loaders**: Code, docs, style guides
- **Retriever**: Semantic similarity search
- **Context Builder**: Constructs relevant context for LLM

### 5. LLM Layer
- **Prompt Engine**: Template-based prompt construction
- **Multi-Provider Support**: OpenAI, Anthropic, local models
- **Response Streaming**: Real-time feedback
- **Error Handling**: Retry logic, fallbacks

### 6. Analysis Layer
- **Issue Detector**: Code smells, bugs, anti-patterns
- **Performance Optimizer**: Algorithmic improvements
- **Refactoring Engine**: Code transformation
- **Security Scanner**: OWASP Top 10 checks

### 7. Evaluation Layer
- **Metrics Calculator**: Before/after comparisons
- **Complexity Metrics**: Cyclomatic, cognitive complexity
- **Quality Scores**: Maintainability index
- **Benchmarks**: Compare with baseline tools

### 8. Output Layer
- **Report Generator**: Structured output
- **Diff View**: Side-by-side comparison
- **Issue Ranking**: Severity-based prioritization
- **Exportable Patches**: Git-compatible diffs

## Data Flow

1. **User submits code** → Ingestion
2. **Code parsed** → AST + Metadata
3. **Embeddings generated** → Vector store
4. **User selects review type** → Query
5. **RAG retrieves context** → Relevant code chunks + docs
6. **LLM analyzes with context** → Structured response
7. **Post-processing** → Issue extraction, refactoring
8. **Evaluation** → Metrics calculation
9. **UI displays results** → Interactive report

## Technology Stack

| Layer | Technologies |
|-------|-------------|
| Frontend | Streamlit, Gradio |
| Backend | FastAPI, Python 3.10+ |
| LLM | OpenAI GPT-4, CodeLlama, DeepSeek-Coder |
| RAG | LangChain, LlamaIndex |
| Vector DB | FAISS, ChromaDB |
| Embeddings | bge-large, OpenAI text-embedding-3 |
| Analysis | ast, radon, flake8, pylint |
| Storage | SQLite, Redis |
| Deployment | Docker, Kubernetes (optional) |

## Scalability Considerations

- **Async Processing**: FastAPI async endpoints
- **Background Jobs**: Celery for long-running tasks
- **Caching**: Redis for repeated queries
- **Batch Processing**: Analyze multiple files in parallel
- **Rate Limiting**: Prevent LLM API abuse

## Security

- **Input Validation**: Sanitize all code inputs
- **Sandboxed Execution**: No arbitrary code execution
- **API Key Management**: Environment variables
- **Rate Limiting**: Prevent abuse
- **Audit Logging**: Track all analysis requests
