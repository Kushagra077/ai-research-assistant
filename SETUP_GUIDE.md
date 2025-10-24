# 🚀 Quick Setup Guide

## Step 1: Install Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate  # Windows

# Install packages
pip install -r requirements.txt
```

## Step 2: Get Your API Keys

You need at least ONE of these:

### Option 1: Google Gemini (Recommended - Free Tier Available)
1. Go to https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy your API key

### Option 2: Groq (Free, Very Fast)
1. Go to https://console.groq.com/
2. Sign up for free account
3. Go to API Keys section
4. Create and copy your API key

### Option 3: Mistral
1. Go to https://console.mistral.ai/
2. Sign up and get your API key

### Optional: Tavily (Better Web Search)
1. Go to https://tavily.com/
2. Sign up for free tier (1000 searches/month)
3. Get your API key

## Step 3: Configure Environment

```bash
# Copy example file
cp .env.example .env

# Edit .env file
nano .env  # or use any text editor
```

Add your keys:
```bash
GOOGLE_API_KEY=your_actual_key_here
# OR
GROQ_API_KEY=your_actual_key_here

# Optional but recommended
TAVILY_API_KEY=your_tavily_key_here
```

## Step 4: Test the Application

```bash
python main.py
```

### First Test Topics (Try These)
- "Latest developments in LangChain"
- "What is RAG in AI?"
- "Multi-agent systems 2024"

## Step 5: Run Example Script

```bash
python example_usage.py
```

## Troubleshooting

### Error: "No valid API key found"
- Check your .env file exists
- Verify API key is correct (no extra spaces)
- Make sure PRIMARY_LLM_PROVIDER matches your key (gemini/groq/mistral)

### Error: "Module not found"
- Run: `pip install -r requirements.txt`
- Make sure virtual environment is activated

### Slow Performance
- Use Groq API (fastest)
- Enable Tavily for better search
- Use "basic" research depth

### Search Not Working
- If no Tavily key: Falls back to DuckDuckGo (slower)
- Some websites may block scraping
- Try different topics if issues persist

## Tips for Portfolio Use

### For Demonstrations
1. Use "detailed" depth for best balance
2. Enable fact-checking (default)
3. Try technical topics to show depth

### For Resume/Portfolio
- Mention: Multi-agent systems, LangGraph, RAG
- Highlight: Production-ready code, error handling
- Show: Real research reports you generated

### Customization Ideas
1. Add new agent types (e.g., SummarizerAgent)
2. Integrate different search APIs
3. Add PDF export
4. Build a web UI with Streamlit
5. Add caching for repeated searches

## Next Steps

✅ Successfully ran the application
✅ Generated your first report
✅ Understand the architecture

**Now you can:**
- Add to GitHub with good README
- Deploy as web app (Streamlit)
- Extend with new features
- Use in job applications!

## Architecture Overview for Interviews

**Key Points to Mention:**
- **Multi-agent coordination** using LangGraph state machines
- **RAG implementation** with ChromaDB for context retrieval
- **Tool calling** for web search and content extraction
- **Fact verification** with cross-source validation
- **Production patterns**: Error handling, configuration management, modularity

**Technologies:**
- LangChain/LangGraph for orchestration
- ChromaDB for vector storage
- Pydantic for config management
- Rich for CLI interface
- Multiple LLM providers (flexibility)

Good luck with your job search! 🚀
