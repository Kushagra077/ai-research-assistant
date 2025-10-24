"""LLM Manager with fallback and rate limit handling."""
from typing import Optional, List, Dict
from datetime import datetime, timedelta
import time
import re
import json


class LLMManager:
    """Manages LLM instances with fallback and rate limit handling."""
    
    # Available models by provider
    AVAILABLE_MODELS = {
        "gemini": [
            "gemini-2.5-pro",
            "gemini-2.5-flash"
        ],
        "mistral": [
            "mistral-large-latest",
            "mistral-medium-latest",
            "mistral-small-latest",
            "open-mistral-7b"
        ],
        "groq": [
            "llama-3.1-8b-instant",
            "openai/gpt-oss-20b",
            "groq/compound",
            "meta-llama/llama-guard-4-12b"
        ]
    }
    
    def __init__(self, settings):
        self.settings = settings
        self.current_model = settings.primary_model
        self.current_provider = settings.primary_llm_provider
        self.failed_models = {}  # Track failed models with timestamps
        self.token_usage = {"total": 0, "by_model": {}}
        self.fallback_queue = self._build_fallback_queue()
        self.request_count = 0
        self.last_request_time = None
        
    def _build_fallback_queue(self) -> List[tuple]:
        """Build fallback queue of (provider, model) tuples."""
        queue = [(self.current_provider, self.current_model)]
        
        # Add explicitly configured fallback models
        if self.settings.fallback_models:
            for model_str in self.settings.fallback_models:
                provider, model = self._parse_model_string(model_str)
                if provider and model:
                    queue.append((provider, model))
        
        # Add automatic fallbacks from same provider
        same_provider_models = self.AVAILABLE_MODELS.get(self.current_provider, [])
        for model in same_provider_models:
            if model != self.current_model and (self.current_provider, model) not in queue:
                queue.append((self.current_provider, model))
        
        # Add fallbacks from other providers
        for provider, models in self.AVAILABLE_MODELS.items():
            if provider != self.current_provider:
                # Prefer faster models for fallback
                for model in models:
                    if (provider, model) not in queue:
                        queue.append((provider, model))
        
        return queue
    
    def _parse_model_string(self, model_str: str) -> tuple:
        """Parse 'provider:model' or just 'model' string."""
        if ":" in model_str:
            parts = model_str.split(":", 1)
            return parts[0], parts[1]
        
        # Try to infer provider from model name
        for provider, models in self.AVAILABLE_MODELS.items():
            if model_str in models:
                return provider, model_str
        
        return None, None
    
    def get_llm(self, retry_count: int = 0):
        """Get LLM instance with automatic fallback on rate limits."""
        if not self.settings.enable_fallback or retry_count >= len(self.fallback_queue):
            # No fallback or exhausted all options
            return self._create_llm(self.current_provider, self.current_model)
        
        # Get next model from fallback queue
        provider, model = self.fallback_queue[retry_count]
        
        # Check if this model recently failed
        if self._is_model_failed_recently(provider, model):
            print(f"⚠️  Skipping recently failed model: {provider}:{model}")
            return self.get_llm(retry_count + 1)
        
        try:
            llm = self._create_llm(provider, model)
            if retry_count > 0:
                print(f"🔄 Using fallback model: {provider}:{model}")
            return llm
        except Exception as e:
            print(f"❌ Failed to initialize {provider}:{model} - {str(e)}")
            self._mark_model_failed(provider, model)
            return self.get_llm(retry_count + 1)
    
    def _create_llm(self, provider: str, model: str):
        """Create LLM instance for given provider and model."""
        from langchain_google_genai import ChatGoogleGenerativeAI
        from langchain_mistralai import ChatMistralAI
        from langchain_groq import ChatGroq
        
        if provider == "gemini" and self.settings.google_api_key:
            return ChatGoogleGenerativeAI(
                model=model,
                google_api_key=self.settings.google_api_key,
                temperature=0.7
            )
        elif provider == "mistral" and self.settings.mistral_api_key:
            return ChatMistralAI(
                model=model,
                mistral_api_key=self.settings.mistral_api_key,
                temperature=0.7
            )
        elif provider == "groq" and self.settings.groq_api_key:
            return ChatGroq(
                model=model,
                groq_api_key=self.settings.groq_api_key,
                temperature=0.7
            )
        else:
            raise ValueError(f"No API key configured for provider: {provider}")
    
    def invoke_with_fallback(self, messages, retry_count: int = 0):
        """Invoke LLM with automatic fallback on rate limits."""
        max_retries = min(len(self.fallback_queue), 5)  # Limit total retries
        
        for attempt in range(retry_count, max_retries):
            try:
                # Add delay between requests to avoid rate limits
                self._apply_rate_limit_delay()
                
                llm = self.get_llm(attempt)
                response = llm.invoke(messages)
                
                # Track successful usage
                provider, model = self.fallback_queue[attempt]
                self._record_success(provider, model)
                
                return response
                
            except Exception as e:
                error_msg = str(e).lower()
                
                # Check if it's a rate limit error
                if any(phrase in error_msg for phrase in [
                    "rate limit", "quota", "429", "too many requests", 
                    "resource exhausted", "limit exceeded"
                ]):
                    provider, model = self.fallback_queue[attempt]
                    print(f"⚠️  Rate limit hit for {provider}:{model}")
                    self._mark_model_failed(provider, model, duration_minutes=5)
                    
                    if attempt < max_retries - 1:
                        print(f"🔄 Attempting fallback (attempt {attempt + 2}/{max_retries})...")
                        # Exponential backoff: 2s, 4s, 8s
                        delay = 2 ** (attempt + 1)
                        time.sleep(delay)
                        continue
                    else:
                        raise Exception("All models exhausted due to rate limits")
                else:
                    # Non-rate-limit error, raise immediately
                    raise e
        
        raise Exception("Failed to get response from any available model")
    
    def _mark_model_failed(self, provider: str, model: str, duration_minutes: int = 5):
        """Mark a model as failed temporarily."""
        key = f"{provider}:{model}"
        self.failed_models[key] = datetime.now() + timedelta(minutes=duration_minutes)
    
    def _is_model_failed_recently(self, provider: str, model: str) -> bool:
        """Check if model has failed recently."""
        key = f"{provider}:{model}"
        if key in self.failed_models:
            if datetime.now() < self.failed_models[key]:
                return True
            else:
                # Timeout expired, remove from failed list
                del self.failed_models[key]
        return False
    
    def _record_success(self, provider: str, model: str):
        """Record successful API call."""
        key = f"{provider}:{model}"
        if key in self.failed_models:
            del self.failed_models[key]
    
    def _apply_rate_limit_delay(self):
        """Apply rate limiting delay between requests."""
        if self.last_request_time:
            elapsed = time.time() - self.last_request_time
            # Enforce minimum 1 second between requests
            min_delay = 1.0
            if elapsed < min_delay:
                time.sleep(min_delay - elapsed)
        
        self.last_request_time = time.time()
        self.request_count += 1
    
    def get_token_limit(self, research_depth: str) -> int:
        """Get token limit for research depth."""
        limits = {
            "basic": self.settings.token_limit_basic,
            "detailed": self.settings.token_limit_detailed,
            "comprehensive": self.settings.token_limit_comprehensive
        }
        return limits.get(research_depth, self.settings.token_limit_detailed)
    
    def get_content_limit(self, research_depth: str) -> int:
        """Get content truncation limit for research depth."""
        limits = {
            "basic": self.settings.max_content_length_basic,
            "detailed": self.settings.max_content_length_detailed,
            "comprehensive": self.settings.max_content_length_comprehensive
        }
        return limits.get(research_depth, self.settings.max_content_length_detailed)
    
    @staticmethod
    def sanitize_json_response(content: str) -> str:
        """Sanitize LLM response to remove control characters before JSON parsing."""
        # Remove control characters (except newlines and tabs in strings)
        # Control characters are in range \x00-\x1f except \n (\x0a) and \t (\x09)
        sanitized = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f]', '', content)
        return sanitized
    
    @staticmethod
    def extract_and_parse_json(content: str) -> any:
        """Extract JSON from response and parse it safely."""
        # Extract JSON from markdown code blocks
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        # Sanitize control characters
        content = LLMManager.sanitize_json_response(content)
        
        # Parse JSON
        return json.loads(content)
    
    @staticmethod
    def get_available_models() -> Dict[str, List[str]]:
        """Get all available models by provider."""
        return LLMManager.AVAILABLE_MODELS
