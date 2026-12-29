"""Configuration management for the AI Research Assistant."""
from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal, Optional, List
import os
from datetime import datetime, timedelta


DEFAULT_MODELS = {
    "gemini": "gemini-3.8-flash",
    "mistral": "mistral-large-latest",
    "groq": "openai/gpt-oss-120b",
}


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # API Keys
    google_api_key: Optional[str] = None
    mistral_api_key: Optional[str] = None
    groq_api_key: Optional[str] = None
    tavily_api_key: Optional[str] = None
    
    # LLM Configuration
    primary_llm_provider: Literal["gemini", "mistral", "groq"] = "gemini"
    primary_model: str = ""  # empty picks the provider's default
    
    # Fallback models (in order of preference)
    fallback_models: List[str] = []
    enable_fallback: bool = True
    
    # Vector DB Configuration
    chroma_persist_directory: str = "./chroma_db"
    
    # Report Configuration
    output_directory: str = "./outputs"
    report_format: Literal["markdown", "pdf", "both"] = "markdown"
    
    # Agent Configuration
    max_research_iterations: int = 3
    max_sources_per_query: int = 5
    enable_fact_checking: bool = True
    
    # Token Limits (per research depth)
    token_limit_basic: int = 15000
    token_limit_detailed: int = 30000
    token_limit_comprehensive: int = 50000
    
    # Content truncation limits (characters)
    max_content_length_basic: int = 3000
    max_content_length_detailed: int = 5000
    max_content_length_comprehensive: int = 8000
    
    @model_validator(mode="after")
    def _default_model(self):
        if not self.primary_model:
            self.primary_model = DEFAULT_MODELS[self.primary_llm_provider]
        return self
    
    def get_llm(self):
        """Get the configured LLM instance."""
        from langchain_google_genai import ChatGoogleGenerativeAI
        from langchain_mistralai import ChatMistralAI
        from langchain_groq import ChatGroq
        
        if self.primary_llm_provider == "gemini" and self.google_api_key:
            return ChatGoogleGenerativeAI(
                model=self.primary_model or DEFAULT_MODELS["gemini"],
                google_api_key=self.google_api_key,
                temperature=0.7
            )
        elif self.primary_llm_provider == "mistral" and self.mistral_api_key:
            return ChatMistralAI(
                model=self.primary_model or DEFAULT_MODELS["mistral"],
                mistral_api_key=self.mistral_api_key,
                temperature=0.7
            )
        elif self.primary_llm_provider == "groq" and self.groq_api_key:
            return ChatGroq(
                model=self.primary_model or DEFAULT_MODELS["groq"],
                groq_api_key=self.groq_api_key,
                temperature=0.7
            )
        else:
            raise ValueError(
                f"No valid API key found for provider: {self.primary_llm_provider}. "
                "Please set the appropriate API key in your .env file."
            )
    
    def validate_setup(self) -> tuple[bool, list[str]]:
        """Validate that required configuration is present."""
        errors = []
        
        # Check if at least one LLM API key is provided
        if not any([self.google_api_key, self.mistral_api_key, self.groq_api_key]):
            errors.append("At least one LLM API key must be provided (Gemini, Mistral, or Groq)")
        
        # Check if selected provider has an API key
        provider_key_map = {
            "gemini": self.google_api_key,
            "mistral": self.mistral_api_key,
            "groq": self.groq_api_key
        }
        
        if not provider_key_map.get(self.primary_llm_provider):
            errors.append(
                f"API key not found for selected provider: {self.primary_llm_provider}"
            )
        
        # Create necessary directories
        os.makedirs(self.output_directory, exist_ok=True)
        os.makedirs(self.chroma_persist_directory, exist_ok=True)
        
        return len(errors) == 0, errors


# Global settings instance
settings = Settings()
