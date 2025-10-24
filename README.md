# 🤖 AI Research Assistant

A sophisticated multi-agent system that conducts autonomous research, fact-checks information, and generates comprehensive reports with citations. Built with LangChain, LangGraph, and supports multiple LLM providers (Gemini, Mistral, Groq).

## 🌟 Features

- **Multi-Agent Architecture**: Coordinated agents for research, fact-checking, and report writing
- **Intelligent Web Search**: Automated search query generation with multiple sources
- **RAG-Powered Analysis**: ChromaDB vector storage for efficient information retrieval
- **Fact Verification**: Automated claim extraction and cross-source verification
- **Professional Reports**: Structured markdown reports with proper citations
- **Flexible LLM Support**: Works with Gemini, Mistral, and Groq APIs
- **Configurable Depth**: Basic, detailed, or comprehensive research modes

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   User Input (Topic)                    │
└─────────────────┬───────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────┐
│              LangGraph Orchestrator                     │
└─────────────────┬───────────────────────────────────────┘
                  │
        ┌─────────┴──────────┬──────────────┐
        ▼                    ▼              ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│   Research   │   │ Fact Checker │   │   Report     │
│    Agent     │──▶│    Agent     │──▶│   Writer     │
└──────────────┘   └──────────────┘   └──────────────┘
        │                   │                  │
        ▼                   ▼                  ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│ Web Search & │   │  Verification│   │   Markdown   │
│   Scraping   │   │    Logic     │   │    Report    │
└──────────────┘   └──────────────┘   └──────────────┘
        │
        ▼
┌──────────────┐
│   ChromaDB   │
│ Vector Store │
└──────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- API key for at least one LLM provider (Gemini/Mistral/Groq)
- (Optional) Tavily API key for enhanced web search

### Installation

1. **Clone or download this repository**

```bash
cd ai-research-assistant
```

2. **Create and activate a virtual environment**

```bash
python -m venv venv

# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Set up environment variables**

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

```bash
# At least one is required
GOOGLE_API_KEY=your_gemini_api_key_here
MISTRAL_API_KEY=your_mistral_api_key_here
GROQ_API_KEY=your_groq_api_key_here

# Optional: For better web search
TAVILY_API_KEY=your_tavily_api_key_here

# Configuration
PRIMARY_LLM_PROVIDER=gemini  # or mistral, groq
PRIMARY_MODEL=gemini-2.5-pro
```

### Getting API Keys

- **Gemini (Google)**: [Get API Key](https://makersuite.google.com/app/apikey)
- **Mistral**: [Get API Key](https://console.mistral.ai/)
- **Groq**: [Get API Key](https://console.groq.com/)
- **Tavily** (optional): [Get API Key](https://tavily.com/)

### Usage

**Option 1: Web UI (Recommended)**

```bash
streamlit run streamlit_app.py
```

Open your browser to the provided URL (usually http://localhost:8501) and use the intuitive web interface.

**Option 2: Command Line**

```bash
python main.py
```

Follow the interactive prompts to:
1. Enter your research topic
2. Select research depth (basic/detailed/comprehensive)
3. Confirm and start research

The system will:
- Generate intelligent search queries
- Gather information from multiple sources
- Extract and verify facts
- Generate a comprehensive report
- Save outputs in the `outputs/` directory

## 📁 Project Structure

```
ai-research-assistant/
├── src/
│   ├── agents/
│   │   ├── research_agent.py      # Web research & data gathering
│   │   ├── fact_checker_agent.py  # Claim verification
│   │   └── report_writer_agent.py # Report generation
│   ├── graph/
│   │   └── workflow.py             # LangGraph orchestration
│   ├── tools/
│   │   ├── web_tools.py            # Search & scraping
│   │   └── vector_store.py         # ChromaDB management
│   ├── utils/
│   │   ├── state.py                # State definitions
│   │   └── report_saver.py         # Output management
│   └── config.py                   # Configuration
├── main.py                         # CLI entry point
├── requirements.txt
├── .env.example
└── README.md
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GOOGLE_API_KEY` | Google Gemini API key | One of three |
| `MISTRAL_API_KEY` | Mistral AI API key | One of three |
| `GROQ_API_KEY` | Groq API key | One of three |
| `TAVILY_API_KEY` | Tavily search API | Optional |
| `PRIMARY_LLM_PROVIDER` | LLM to use (gemini/mistral/groq) | No (default: gemini) |
| `PRIMARY_MODEL` | Specific model name | No |
| `ENABLE_FACT_CHECKING` | Enable fact verification | No (default: true) |
| `MAX_SOURCES_PER_QUERY` | Max sources to analyze | No (default: 5) |

### Research Depth Options

- **Basic**: 2 search queries, faster execution (~2-3 minutes)
- **Detailed**: 4 search queries, balanced depth (~4-6 minutes)
- **Comprehensive**: 6 search queries, thorough analysis (~8-12 minutes)

## 📊 Output

The system generates two files per research session:

1. **Markdown Report** (`.md`): Human-readable research report with:
   - Executive summary
   - Structured sections
   - Inline citations
   - Complete reference list

2. **JSON Data** (`.json`): Machine-readable data including:
   - All sources and citations
   - Verified facts
   - Search queries used
   - Metadata and statistics

## 🎯 Use Cases

- **Academic Research**: Gather and synthesize information on any topic
- **Market Research**: Analyze trends, competitors, and market data
- **Technical Documentation**: Research and document technical topics
- **Journalism**: Background research with fact-checking
- **Business Intelligence**: Compile reports on companies, industries, etc.
- **Content Creation**: Research-backed content with proper citations

## 🧪 Example Topics

Try researching:
- "Latest developments in quantum computing"
- "Impact of artificial intelligence on healthcare"
- "Sustainable energy solutions for 2024"
- "Blockchain technology in supply chain management"
- "Remote work trends and productivity studies"

## 🔬 Technical Details

### Agent Roles

1. **Research Agent**
   - Generates diverse search queries using LLM
   - Executes web searches (Tavily or DuckDuckGo)
   - Extracts content using Trafilatura
   - Stores content in ChromaDB for RAG

2. **Fact Checker Agent**
   - Extracts factual claims from content
   - Cross-references claims across sources
   - Assigns confidence scores
   - Filters high-confidence verified facts

3. **Report Writer Agent**
   - Generates structured outline
   - Writes comprehensive sections
   - Formats citations properly
   - Compiles final markdown report

### Technology Stack

- **LangChain**: LLM orchestration and tools
- **LangGraph**: Agent workflow coordination
- **ChromaDB**: Vector database for RAG
- **Trafilatura**: Content extraction
- **Rich**: CLI interface
- **Pydantic**: Configuration management

## 🛠️ Development

### Running Tests

```bash
# Install dev dependencies
pip install pytest pytest-asyncio

# Run tests
pytest tests/
```

### Adding New Agents

1. Create new agent in `src/agents/`
2. Implement `run(state: Dict) -> Dict` method
3. Add node to workflow in `src/graph/workflow.py`
4. Update state definitions if needed

### Customizing Search

Edit `src/tools/web_tools.py` to:
- Add new search providers
- Modify content extraction logic
- Adjust filtering criteria

## 📝 License

This project is provided as-is for educational and portfolio purposes.

## 🤝 Contributing

This is a portfolio project, but suggestions and improvements are welcome!

## 📧 Contact

Built as a portfolio project for AI Engineering positions.

---

## 🎓 Portfolio Highlights

**Why this project stands out:**

✅ **Production-Ready Architecture**: Modular, scalable design with proper separation of concerns

✅ **Multi-Agent Coordination**: Demonstrates understanding of agentic AI patterns

✅ **RAG Implementation**: Practical vector database usage for enhanced retrieval

✅ **Error Handling**: Robust error handling and graceful degradation

✅ **Configurability**: Environment-based configuration for different deployment scenarios

✅ **Real-World Application**: Solves actual business problems with measurable value

✅ **Clean Code**: Well-documented, type-hinted, following Python best practices

✅ **Tool Integration**: Shows ability to work with multiple APIs and services

---

**Built with ❤️ using LangChain, LangGraph, and modern AI technologies**
