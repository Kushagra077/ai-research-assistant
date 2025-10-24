# 🎯 Token Management & Model Fallback Guide

## Overview

The system now includes intelligent token management and automatic model fallback to handle rate limits and optimize costs.

## 📊 Token Limits by Research Depth

### Basic Mode
- **Token Budget**: ~15,000 tokens
- **Search Queries**: 2
- **Max Sources**: 5
- **Content per Source**: 3,000 characters
- **Claims Verified**: 3
- **Best For**: Quick research, testing, low token usage

### Detailed Mode (Default)
- **Token Budget**: ~30,000 tokens
- **Search Queries**: 3
- **Max Sources**: 5
- **Content per Source**: 5,000 characters
- **Claims Verified**: 5
- **Best For**: Balanced quality and cost

### Comprehensive Mode
- **Token Budget**: ~50,000 tokens
- **Search Queries**: 5
- **Max Sources**: 5
- **Content per Source**: 8,000 characters
- **Claims Verified**: 8
- **Best For**: Deep research, when quality is critical

## 🔄 Automatic Model Fallback

### How It Works

When a model hits rate limits or quota, the system automatically:
1. Detects the error (429, rate limit, quota exceeded, etc.)
2. Marks the model as temporarily unavailable (5 minutes)
3. Switches to the next available model
4. Retries the request
5. Continues with fallback until success or all models exhausted

### Fallback Order

**Default Fallback Chain:**
```
Primary Model (Your choice)
  ↓ (on rate limit)
Other models from same provider
  ↓ (on rate limit)
Models from other providers
  ↓ (on rate limit)
Fastest available model
```

### Example Fallback Flow

If you're using `gemini:gemini-2.5-pro`:

```
1. gemini-2.5-pro         (Primary)
   ↓
2. gemini-2.5-flash       (Same provider, faster)
   ↓
3. mistral-large-latest   (Different provider)
   ↓
4. llama-3.1-8b-instant   (Fast fallback)
   ↓
5. Error if all exhausted
```

## ⚙️ Configuration

### In `.env` File

```bash
# Enable/disable fallback
ENABLE_FALLBACK=true

# Explicit fallback models (optional)
FALLBACK_MODELS=mistral:mistral-large-latest,groq:llama-3.1-8b-instant

# Token limits (adjust as needed)
TOKEN_LIMIT_BASIC=15000
TOKEN_LIMIT_DETAILED=30000
TOKEN_LIMIT_COMPREHENSIVE=50000

# Content truncation
MAX_CONTENT_LENGTH_BASIC=3000
MAX_CONTENT_LENGTH_DETAILED=5000
MAX_CONTENT_LENGTH_COMPREHENSIVE=8000
```

### In Streamlit UI

1. **Model Selection** sidebar:
   - Choose provider (Gemini, Mistral, Groq)
   - Select specific model
   - Toggle "Enable Model Fallback"

2. **Research Settings**:
   - Select depth (basic/detailed/comprehensive)
   - Adjust max sources if needed

## 🎯 Available Models

### Gemini (Google)
- `gemini-2.5-pro` - Best quality, slower
- `gemini-2.5-flash` - Fast, good quality

**Free Tier**: 15 requests/minute

### Mistral
- `mistral-large-latest` - Best quality
- `mistral-medium-latest` - Balanced
- `mistral-small-latest` - Fast
- `open-mistral-7b` - Fastest

**Free Tier**: Limited

### Groq
- `llama-3.1-8b-instant` - Very fast
- `mixtral-8x7b-32768` - High quality
- `llama3-70b-8192` - Balanced
- `gemma2-9b-it` - Efficient

**Free Tier**: 30 requests/minute

## 💡 Best Practices

### For Rate Limit Avoidance

1. **Use Basic Mode for Testing**
   - Minimal tokens
   - Quick results
   - Test your topics first

2. **Enable Fallback**
   - Always keep it ON
   - Ensures research completes
   - No manual intervention needed

3. **Choose Right Depth**
   - Basic: Quick checks, prototypes
   - Detailed: Most use cases
   - Comprehensive: Important research only

4. **Spread API Usage**
   - Have multiple API keys ready
   - Use different providers
   - Let fallback handle switching

### For Cost Optimization

1. **Start with Free Tiers**
   - Groq: 30 req/min (generous)
   - Gemini: 15 req/min (good)
   - Use fallback between them

2. **Reduce Content Limits**
   - Lower `MAX_CONTENT_LENGTH_*` values
   - Fewer tokens per request
   - Still good quality

3. **Disable Fact Checking for Speed**
   - Saves ~30% tokens
   - Use for non-critical research
   - Enable for important topics

4. **Use Faster Models as Primary**
   - `gemini-2.5-flash` instead of pro
   - `llama-3.1-8b-instant` for Groq
   - Save expensive models for fallback

## 🚨 Troubleshooting

### "Rate limit exceeded"

✅ **Solution**: 
- Fallback will handle automatically
- Wait 5 minutes or use different provider
- Check you have fallback enabled

### "All models exhausted"

✅ **Solution**:
- Wait 5-10 minutes
- Add more API keys
- Use basic mode to reduce usage

### "Token limit too low"

✅ **Solution**:
- Increase limits in `.env`:
  ```bash
  TOKEN_LIMIT_DETAILED=40000
  ```
- Or use comprehensive mode
- Or reduce sources: `MAX_SOURCES_PER_QUERY=3`

### "Content truncated warning"

✅ **This is normal!**
- Keeps token usage under control
- Quality still good
- Increase limits if needed

## 📈 Monitoring

### In Console Output

You'll see:
```
📊 Token budget for detailed: ~30000 tokens
⚠️ Rate limit hit for gemini:gemini-2.5-pro
🔄 Using fallback model: gemini:gemini-2.5-flash
✅ Research complete!
```

### What to Watch

- Number of fallbacks (too many = adjust limits)
- Content truncation frequency
- Time to complete research
- Which models work best for you

## 🎓 Advanced Configuration

### Custom Fallback Chain

In `.env`:
```bash
# Prioritize specific models
FALLBACK_MODELS=groq:llama-3.1-8b-instant,mistral:mistral-small-latest,gemini:gemini-2.5-flash
```

### Per-Depth Token Budgets

```bash
# More aggressive limits
TOKEN_LIMIT_BASIC=10000
TOKEN_LIMIT_DETAILED=20000
TOKEN_LIMIT_COMPREHENSIVE=40000

# More content per source
MAX_CONTENT_LENGTH_DETAILED=7000
```

### Disable Fallback (Not Recommended)

```bash
ENABLE_FALLBACK=false
```

Only do this if:
- You have guaranteed quota
- Testing specific model behavior
- Debugging issues

## 💰 Cost Estimates

### Using Free Tiers

| Depth | Tokens | Cost | Time |
|-------|--------|------|------|
| Basic | ~12K | FREE | 1-2 min |
| Detailed | ~25K | FREE | 3-5 min |
| Comprehensive | ~45K | FREE | 6-10 min |

**With fallback**: Can do many more requests before hitting limits!

### If Paying

| Provider | Cost per 1M tokens | Detailed Mode Cost |
|----------|-------------------|-------------------|
| Gemini Flash | $0.075 | ~$0.002 |
| Groq | $0.10 | ~$0.003 |
| Mistral Small | $0.20 | ~$0.006 |

Very cheap either way! 💰

## ✅ Quick Start

1. **Set up `.env`** with your API keys
2. **Keep defaults** (they're optimized)
3. **Enable fallback** (always ON)
4. **Start with basic mode** for testing
5. **Use detailed for production**
6. **Monitor console** for rate limit messages

That's it! The system handles the rest automatically. 🚀

## 🆘 Getting Help

**Rate limit issues?**
- Check you have multiple API keys
- Enable fallback
- Use basic mode temporarily

**Quality concerns?**
- Use comprehensive mode
- Increase content limits
- Enable fact checking

**Want to go faster?**
- Use basic mode
- Disable fact checking
- Use fastest models (Groq)

---

**With these settings, you can run many research queries even on free tiers!** 🎉
