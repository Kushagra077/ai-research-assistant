# ⚡ Quick Start - AI Research Assistant

## 🚀 Two Ways to Run

### Option 1: Web UI (Recommended) 🎨

```bash
streamlit run streamlit_app.py
```

**Features:**
✅ Beautiful, intuitive interface  
✅ Real-time progress tracking  
✅ Multiple view modes (report, summary, sources)  
✅ Easy download (Markdown & JSON)  
✅ Visual statistics  
✅ Configurable settings in sidebar  

**Perfect for:** Demos, portfolios, presentations

---

### Option 2: Command Line 💻

```bash
python main.py
```

**Features:**
✅ Quick and simple  
✅ Terminal-based workflow  
✅ Colored output with Rich  
✅ Good for automation  

**Perfect for:** Scripts, automation, CI/CD

---

## 📦 Installation (First Time Only)

```bash
# 1. Create virtual environment
python -m venv venv

# 2. Activate it
source venv/bin/activate  # macOS/Linux
# venv\Scripts\activate    # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Setup API keys
cp .env.example .env
# Edit .env with your keys
```

## 🔑 Required API Keys

**You need at least ONE of these:**

| Provider | Speed | Free Tier | Get Key |
|----------|-------|-----------|---------|
| **Groq** | ⚡⚡⚡ Fast | ✅ Yes | https://console.groq.com |
| **Gemini** | ⚡⚡ Medium | ✅ Yes | https://makersuite.google.com/app/apikey |
| **Mistral** | ⚡⚡ Medium | ⚠️ Limited | https://console.mistral.ai |

**Optional (Better Search):**
- **Tavily**: https://tavily.com (1000 free searches/month)

---

## 🎯 First Research

### Using Web UI:
1. Run: `streamlit run streamlit_app.py`
2. Enter topic: "Latest developments in AI agents"
3. Select depth: "Detailed"
4. Click "Generate Report"
5. Wait 3-5 minutes
6. View & download your report!

### Using CLI:
1. Run: `python main.py`
2. Enter topic when prompted
3. Choose depth: 2 (detailed)
4. Confirm and wait
5. Report saved to `outputs/` folder

---

## 🎨 Web UI Screenshots

### Main Interface
- Clean, modern design
- Input field with examples
- Settings in sidebar
- Real-time progress bars

### Results Display
- **Full Report** tab: Complete markdown
- **Summary** tab: Executive summary + key facts
- **Sources** tab: All sources with details
- **Download** tab: Export options

---

## 📊 Comparison

| Feature | Web UI | CLI |
|---------|--------|-----|
| **Ease of Use** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| **Visual Appeal** | ⭐⭐⭐⭐⭐ | ⭐⭐ |
| **Progress Tracking** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| **Export Options** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| **For Demos** | ⭐⭐⭐⭐⭐ | ⭐⭐ |
| **For Automation** | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Speed** | Same | Same |

---

## 🐛 Quick Troubleshooting

### "No API key found"
```bash
# Check .env exists
ls -la .env

# Verify format
cat .env | grep API_KEY
```

### "Module not found"
```bash
# Reinstall
pip install -r requirements.txt
```

### Web UI port issues
```bash
# Use different port
streamlit run streamlit_app.py --server.port 8502
```

### Slow performance
- Use **Groq** API (fastest)
- Choose **"basic"** depth
- Reduce max sources to **3**

---

## 💡 Pro Tips

### For Interviews
1. **Use Streamlit UI** - more impressive
2. **Prepare topics** beforehand
3. **Use "detailed" depth** (good balance)
4. **Enable fact-checking** (shows rigor)

### For Portfolio
1. **Record a video** of Streamlit UI
2. **Take screenshots** of results
3. **Deploy to Streamlit Cloud** for live demo
4. **Show the generated reports** as examples

### For Development
1. **Use CLI** for testing
2. **Use Streamlit** for demos
3. **Use programmatic API** (see example_usage.py)

---

## 📚 More Help

- **Detailed Setup**: `SETUP_GUIDE.md`
- **Streamlit Guide**: `STREAMLIT_GUIDE.md`
- **Full Documentation**: `README.md`
- **Portfolio Tips**: `PROJECT_SUMMARY.md`
- **Next Steps**: `NEXT_STEPS.md`

---

## 🎉 You're Ready!

Now run one of these:

```bash
# Web UI (recommended)
streamlit run streamlit_app.py

# Or CLI
python main.py
```

**Happy researching! 🚀**
