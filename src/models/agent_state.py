"""Agent State for LangGraph workflow."""

from typing import TypedDict, Optional, Annotated
from operator import add


class AgentState(TypedDict):
    """State object passed through the LangGraph workflow."""
    
    # Lead information from Excel
    lead_id: int
    company_name: str
    revenue: str
    countries: str
    strategy_summary: str
    ecommerce_strategy: str
    pain_points: str
    suggested_use_case: str
    industry: str
    activity: str
    
    # Retrieved context from PDF RAG
    pdf_context: str
    
    # Generated outputs
    generated_email: str
    email_word_count: int
    
    # Quality control
    critique: str
    revision_count: int
    is_approved: bool
    
    # Error handling
    error_message: Optional[str]
