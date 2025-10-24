# 🎨 Streamlit Web UI Guide

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up API Keys

```bash
cp .env.example .env
# Edit .env and add your API keys
```

### 3. Run the Web UI

```bash
streamlit run streamlit_app.py
```

The app will automatically open in your browser at `http://localhost:8501`

## Features

### 🎯 Interactive Interface
- **Easy Topic Input**: Just type your research topic
- **Configurable Settings**: Adjust research depth, fact-checking, and sources
- **Real-time Progress**: Watch the agents work in real-time
- **Beautiful Results**: View reports in multiple formats

### 📊 Research Controls

**In the Sidebar:**
- **Research Depth**: Choose basic (fast), detailed (balanced), or comprehensive (thorough)
- **Fact Checking**: Toggle verification on/off
- **Max Sources**: Control how many sources to analyze per query

### 📄 Report Viewing

**Four Tabs:**
1. **Full Report** - Complete markdown report with all sections
2. **Summary** - Executive summary and key verified facts
3. **Sources** - All sources with details and snippets
4. **Download** - Save as Markdown or JSON

### ⚙️ Configuration

The sidebar shows:
- Current LLM provider and model
- All research settings
- Setup instructions
- About information

## Usage Tips

### For Best Results
1. Use **specific topics** (e.g., "Impact of GPT-4 on healthcare" vs "AI")
2. Choose **detailed depth** for balanced speed/quality
3. Enable **fact-checking** for important topics
4. Start with **5 sources** per query

### Example Topics
- "Latest developments in quantum computing 2024"
- "How LangGraph improves agent workflows"
- "RAG vs fine-tuning for LLMs"
- "Multi-agent systems in enterprise applications"

## Customization

### Change LLM Provider

Edit `.env`:
```bash
PRIMARY_LLM_PROVIDER=groq  # Options: gemini, mistral, groq
PRIMARY_MODEL=mixtral-8x7b-32768
```

### Adjust Defaults

In `streamlit_app.py`, modify:
```python
depth = st.selectbox(
    "Research Depth",
    options=["basic", "detailed", "comprehensive"],
    index=1  # Change default selection
)
```

## Troubleshooting

### Port Already in Use
```bash
streamlit run streamlit_app.py --server.port 8502
```

### API Key Errors
- Check `.env` file exists in project root
- Verify no extra spaces in API keys
- Ensure PRIMARY_LLM_PROVIDER matches your key

### Slow Performance
- Use Groq API (fastest)
- Reduce max sources to 3
- Choose "basic" depth
- Disable fact-checking for speed

### Module Import Errors
```bash
# Make sure you're in the project directory
cd ai-research-assistant

# Reinstall dependencies
pip install -r requirements.txt
```

## Advanced Features

### Custom CSS Styling

Edit the CSS in `streamlit_app.py`:
```python
st.markdown("""
<style>
    .main-header {
        background: your-gradient;
    }
</style>
""", unsafe_allow_html=True)
```

### Add New Sidebar Options

```python
with st.sidebar:
    custom_setting = st.slider("Your Setting", 1, 10, 5)
```

### Export to Different Formats

Add in the Download tab:
```python
# PDF export (requires reportlab)
st.download_button(
    label="📥 Download PDF",
    data=generate_pdf(final_state),
    file_name="report.pdf",
    mime="application/pdf"
)
```

## Deployment

### Deploy to Streamlit Cloud (Free)

1. Push to GitHub
2. Go to https://streamlit.io/cloud
3. Connect your repository
4. Add secrets (API keys) in Streamlit dashboard
5. Deploy!

### Deploy to Heroku

```bash
# Create Procfile
echo "web: streamlit run streamlit_app.py --server.port $PORT" > Procfile

# Deploy
heroku create your-app-name
git push heroku main
```

### Deploy to Railway

1. Connect GitHub repo to Railway
2. Add environment variables
3. Set start command: `streamlit run streamlit_app.py`
4. Deploy!

## Screenshots

### Main Interface
```
┌─────────────────────────────────────────┐
│   🤖 AI Research Assistant              │
│   Multi-Agent Research & Report Gen     │
├─────────────────────────────────────────┤
│ Research Topic: [________________]  🚀  │
│                                         │
│ 💡 Example topics: Latest AI...        │
├─────────────────────────────────────────┤
│ ⚙️ Configuration    │  📊 Results      │
│ Research Depth      │                   │
│ ☑ Fact Checking     │                   │
│ Max Sources: 5      │                   │
└─────────────────────┴───────────────────┘
```

## Performance

### Typical Times (with Groq API)
- **Basic**: 1-2 minutes
- **Detailed**: 3-5 minutes  
- **Comprehensive**: 6-10 minutes

### With Gemini/Mistral
- Add 30-50% more time
- But higher quality results

## Tips for Demos

### For Job Interviews
1. **Prepare 2-3 topics** in advance
2. **Use "detailed" depth** (shows capability without waiting)
3. **Enable fact-checking** (demonstrates thoroughness)
4. **Highlight the stats** after generation

### For Portfolio Videos
1. Screen record the full process
2. Speed up the research phase (2x)
3. Show the final report in detail
4. Highlight download options

### Live Presentations
1. Have a **pre-generated report** as backup
2. Use **"basic" depth** for speed
3. **Practice the flow** beforehand
4. Have **interesting topics** ready

## Keyboard Shortcuts

- `Ctrl/Cmd + R` - Rerun the app
- `Ctrl/Cmd + Enter` - Submit form
- `Esc` - Close sidebar

## Browser Support

✅ Chrome/Edge (Recommended)  
✅ Firefox  
✅ Safari  
⚠️ Mobile browsers (limited)

## FAQ

**Q: Can I run multiple searches simultaneously?**  
A: No, run them sequentially. Each search uses shared resources.

**Q: How do I change the port?**  
A: `streamlit run streamlit_app.py --server.port 8502`

**Q: Can I use this offline?**  
A: No, requires internet for web search and LLM APIs.

**Q: Is my data saved?**  
A: Reports save locally to `outputs/` folder only.

---

## Next Steps

1. ✅ Run the app and test it
2. ✅ Generate 2-3 sample reports
3. ✅ Customize the styling
4. ✅ Deploy to Streamlit Cloud
5. ✅ Add to your portfolio!

**Enjoy your beautiful research assistant! 🎉**
