"""LangGraph workflow for email generation with multi-agent system."""

from typing import Literal
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from src.models.agent_state import AgentState
from src.tools.knowledge_base import PDFKnowledgeBase
from src.graph.prompts import (
    ENRICHMENT_PROMPT,
    COPYWRITER_SYSTEM_PROMPT,
    COPYWRITER_USER_PROMPT,
    QA_REVIEW_PROMPT,
    REVISION_PROMPT,
)


def create_email_graph(knowledge_base: PDFKnowledgeBase) -> StateGraph:
    """
    Create the LangGraph workflow for email generation.
    
    The graph has 4 nodes:
    1. enrichment_node: Retrieves context from PDF knowledge base
    2. drafting_node: Generates the initial email draft
    3. review_node: QA checks the email
    4. revision_node: Revises if needed
    
    Args:
        knowledge_base: Initialized PDFKnowledgeBase for RAG
        
    Returns:
        Compiled LangGraph StateGraph
    """
    
    # Initialize LLM
    llm = ChatOpenAI(model="gpt-4o", temperature=0.7)
    llm_strict = ChatOpenAI(model="gpt-4o", temperature=0.3)  # For review/critique
    
    # --- Node 1: Context Enrichment ---
    def enrichment_node(state: AgentState) -> AgentState:
        """Retrieve relevant context from PDF knowledge base."""
        company_name = state["company_name"]
        
        try:
            # Query the knowledge base for relevant strategic context
            pdf_context = knowledge_base.retrieve_strategy(company_name)
            
            # If no specific company context, get general retail/marketplace insights
            if len(pdf_context) < 100:
                pdf_context = knowledge_base.retrieve(
                    f"retail marketplace strategy ecommerce omnichannel",
                    k=3
                )
                pdf_context = "\n\n".join(pdf_context) if isinstance(pdf_context, list) else pdf_context
            
            state["pdf_context"] = pdf_context
            
        except Exception as e:
            state["pdf_context"] = f"No additional context available: {str(e)}"
            state["error_message"] = str(e)
        
        return state
    
    # --- Node 2: Email Drafting ---
    def drafting_node(state: AgentState) -> AgentState:
        """Generate the email draft using GPT-4o."""
        
        # Build the enrichment context summary
        enrichment_context = state.get("pdf_context", "No additional context available.")
        
        # Format the user prompt with all available data
        user_prompt = COPYWRITER_USER_PROMPT.format(
            company_name=state["company_name"],
            revenue=state.get("revenue", "Not available"),
            countries=state.get("countries", "Not available"),
            industry=state.get("industry", "Retail"),
            strategy_summary=state.get("strategy_summary", "Not available")[:500],
            ecommerce_strategy=state.get("ecommerce_strategy", "Not available")[:300],
            pain_points=state.get("pain_points", "Not available")[:500],
            suggested_use_case=state.get("suggested_use_case", "Marketplace platform")[:500],
            enrichment_context=enrichment_context[:800],
        )
        
        messages = [
            SystemMessage(content=COPYWRITER_SYSTEM_PROMPT),
            HumanMessage(content=user_prompt),
        ]
        
        try:
            response = llm.invoke(messages)
            email = response.content
            
            # Count words
            word_count = len(email.split())
            
            state["generated_email"] = email
            state["email_word_count"] = word_count
            
        except Exception as e:
            state["generated_email"] = f"Error generating email: {str(e)}"
            state["email_word_count"] = 0
            state["error_message"] = str(e)
        
        return state
    
    # --- Node 3: Quality Review ---
    def review_node(state: AgentState) -> AgentState:
        """QA review of the generated email."""
        
        review_prompt = QA_REVIEW_PROMPT.format(
            company_name=state["company_name"],
            pain_points=state.get("pain_points", "Not specified")[:300],
            suggested_use_case=state.get("suggested_use_case", "Marketplace platform")[:300],
            email=state["generated_email"],
            word_count=state["email_word_count"],
        )
        
        try:
            response = llm_strict.invoke([HumanMessage(content=review_prompt)])
            critique = response.content
            
            state["critique"] = critique
            state["is_approved"] = "APPROVED" in critique.upper()
            
        except Exception as e:
            state["critique"] = f"Review failed: {str(e)}"
            state["is_approved"] = True  # Skip revision on error
            state["error_message"] = str(e)
        
        return state
    
    # --- Node 4: Revision (if needed) ---
    def revision_node(state: AgentState) -> AgentState:
        """Revise the email based on QA feedback."""
        
        revision_prompt = REVISION_PROMPT.format(
            email=state["generated_email"],
            critique=state["critique"],
            company_name=state["company_name"],
            pain_points=state.get("pain_points", "Not specified")[:300],
            strategy_summary=state.get("strategy_summary", "Not specified")[:300],
            suggested_use_case=state.get("suggested_use_case", "Marketplace platform")[:300],
        )
        
        try:
            response = llm.invoke([
                SystemMessage(content=COPYWRITER_SYSTEM_PROMPT),
                HumanMessage(content=revision_prompt),
            ])
            
            state["generated_email"] = response.content
            state["email_word_count"] = len(response.content.split())
            state["revision_count"] = state.get("revision_count", 0) + 1
            
        except Exception as e:
            state["error_message"] = str(e)
        
        return state
    
    # --- Conditional Edge: Review Decision ---
    def should_revise(state: AgentState) -> Literal["revision", "end"]:
        """Determine if revision is needed based on review."""
        if state.get("is_approved", False):
            return "end"
        
        # Limit revisions to prevent infinite loops
        if state.get("revision_count", 0) >= 2:
            return "end"
        
        return "revision"
    
    # --- Build the Graph ---
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("enrichment", enrichment_node)
    workflow.add_node("drafting", drafting_node)
    workflow.add_node("review", review_node)
    workflow.add_node("revision", revision_node)
    
    # Set entry point
    workflow.set_entry_point("enrichment")
    
    # Add edges
    workflow.add_edge("enrichment", "drafting")
    workflow.add_edge("drafting", "review")
    
    # Conditional edge from review
    workflow.add_conditional_edges(
        "review",
        should_revise,
        {
            "revision": "revision",
            "end": END,
        }
    )
    
    # After revision, go back to review
    workflow.add_edge("revision", "review")
    
    # Compile and return
    return workflow.compile()


def run_email_generation(
    graph: StateGraph,
    lead_data: dict,
) -> dict:
    """
    Run the email generation workflow for a single lead.
    
    Args:
        graph: Compiled LangGraph workflow
        lead_data: Dictionary containing lead information
        
    Returns:
        Final state with generated email
    """
    # Initialize state from lead data
    initial_state: AgentState = {
        "lead_id": lead_data.get("id", 0),
        "company_name": lead_data.get("company_name", "Unknown"),
        "revenue": lead_data.get("revenue", ""),
        "countries": lead_data.get("countries", ""),
        "strategy_summary": lead_data.get("strategy_summary", ""),
        "ecommerce_strategy": lead_data.get("ecommerce_strategy", ""),
        "pain_points": lead_data.get("pain_points", ""),
        "suggested_use_case": lead_data.get("suggested_use_case", ""),
        "industry": lead_data.get("industry", ""),
        "activity": lead_data.get("activity", ""),
        "pdf_context": "",
        "generated_email": "",
        "email_word_count": 0,
        "critique": "",
        "revision_count": 0,
        "is_approved": False,
        "error_message": None,
    }
    
    # Run the graph
    final_state = graph.invoke(initial_state)
    
    return final_state
