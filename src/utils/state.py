"""State definitions for the research workflow."""
from typing import TypedDict, List, Dict, Annotated
from langchain_core.messages import BaseMessage
import operator


class ResearchState(TypedDict):
    """State object for the research workflow."""
    
    # Input
    topic: str
    research_depth: str  # "basic", "detailed", "comprehensive"
    run_id: str  # keeps one run's chunks apart from another's in the vector store
    
    # Research Phase
    search_queries: List[str]
    search_results: List[Dict]
    raw_content: List[Dict]
    
    # Processing Phase
    extracted_facts: List[Dict]
    fact_check_results: List[Dict]
    verified_facts: List[Dict]
    
    # Citation Management
    citations: List[Dict]
    sources: List[str]
    
    # Report Generation
    summary: str
    sections: List[Dict]
    final_report: str
    
    # Metadata
    iteration: int
    messages: Annotated[List[BaseMessage], operator.add]
    errors: List[str]
    status: str  # "searching", "processing", "fact_checking", "writing", "complete"


class Citation(TypedDict):
    """Citation information."""
    id: str
    url: str
    title: str
    snippet: str
    accessed_date: str
    relevance_score: float


class Fact(TypedDict):
    """Fact with verification status."""
    content: str
    source_ids: List[str]
    confidence: float
    verified: bool
    verification_notes: str


class ReportSection(TypedDict):
    """Section of the research report."""
    title: str
    content: str
    citations: List[str]
    subsections: List[Dict]
