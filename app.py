"""
Streamlit UI for the Mirakl AI Cold Email Generator.
Branded with Tamtam colors.

Usage:
    uv run streamlit run app.py
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import streamlit as st
import pandas as pd
from datetime import datetime
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.tools.data_loader import ExcelDataLoader
from src.tools.knowledge_base import ingest_pdf_knowledge, PDFKnowledgeBase
from src.tools.email_sender import send_email, SMTPConfig, test_smtp_connection
from src.graph.email_graph import create_email_graph, run_email_generation
from src.models.lead_profile import LeadProfile

# Load environment
load_dotenv()

# Tamtam Brand Colors
NAVY_DARK = "#0D1321"
NAVY_MEDIUM = "#1D2D44"  
YELLOW = "#F0E547"
WHITE = "#FFFFFF"
GRAY_LIGHT = "#F8F9FA"
GRAY_TEXT = "#4A5568"

# Custom CSS with Tamtam branding - FIXED TEXT VISIBILITY
def inject_custom_css():
    st.markdown(f"""
    <style>
        /* Main background */
        .stApp {{
            background-color: {WHITE};
        }}
        
        /* Sidebar styling */
        [data-testid="stSidebar"] {{
            background-color: {NAVY_DARK};
        }}
        
        [data-testid="stSidebar"] * {{
            color: {WHITE} !important;
        }}
        
        [data-testid="stSidebar"] .stButton > button {{
            background-color: {YELLOW};
            color: {NAVY_DARK} !important;
            border: none;
            font-weight: bold;
            border-radius: 8px;
            padding: 0.5rem 1rem;
            transition: all 0.3s ease;
        }}
        
        [data-testid="stSidebar"] .stButton > button:hover {{
            background-color: #d4cb3f;
            transform: translateY(-2px);
        }}
        
        /* Main content - ensure dark text */
        .main .block-container {{
            color: {GRAY_TEXT};
        }}
        
        /* Headers */
        h1, h2, h3, h4, h5, h6 {{
            color: {NAVY_DARK} !important;
        }}
        
        /* Paragraphs and regular text */
        p, span, div, label {{
            color: {GRAY_TEXT};
        }}
        
        /* Primary buttons in main area */
        .stButton > button[kind="primary"], 
        .stButton > button {{
            background-color: {YELLOW};
            color: {NAVY_DARK} !important;
            border: none;
            font-weight: bold;
        }}
        
        /* Company card */
        .company-card {{
            background-color: {GRAY_LIGHT};
            border-radius: 12px;
            padding: 1.5rem;
            margin: 1rem 0;
            border-left: 4px solid {YELLOW};
            color: {GRAY_TEXT};
        }}
        
        .company-card h4 {{
            color: {NAVY_DARK} !important;
        }}
        
        .company-card p {{
            color: {GRAY_TEXT} !important;
        }}
        
        /* Email card - LIGHT BACKGROUND with DARK TEXT */
        .email-card {{
            background-color: {GRAY_LIGHT};
            border: 1px solid #e0e0e0;
            border-radius: 12px;
            padding: 1.5rem;
            margin: 1rem 0;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            color: {NAVY_DARK} !important;
        }}
        
        .email-card p, .email-card span, .email-card div {{
            color: {NAVY_DARK} !important;
        }}
        
        /* Metric cards */
        .metric-card {{
            background: linear-gradient(135deg, {NAVY_DARK} 0%, {NAVY_MEDIUM} 100%);
            border-radius: 10px;
            padding: 1rem;
            text-align: center;
        }}
        
        .metric-card h3 {{
            color: {YELLOW} !important;
            margin: 0;
            font-size: 2rem;
        }}
        
        .metric-card p {{
            color: {WHITE} !important;
            margin: 0;
            font-size: 0.9rem;
        }}
        
        /* Status badges */
        .status-approved {{
            background-color: #10B981;
            color: white !important;
            padding: 0.25rem 0.75rem;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 600;
        }}
        
        .status-rejected {{
            background-color: #EF4444;
            color: white !important;
            padding: 0.25rem 0.75rem;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 600;
        }}
        
        .status-pending {{
            background-color: {YELLOW};
            color: {NAVY_DARK} !important;
            padding: 0.25rem 0.75rem;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 600;
        }}
        
        /* Logo container */
        .logo-container {{
            text-align: center;
            padding: 1rem 0 2rem 0;
        }}
        
        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 8px;
        }}
        
        .stTabs [data-baseweb="tab"] {{
            background-color: {GRAY_LIGHT};
            border-radius: 8px 8px 0 0;
            padding: 10px 20px;
            color: {NAVY_DARK} !important;
        }}
        
        .stTabs [aria-selected="true"] {{
            background-color: {YELLOW} !important;
            color: {NAVY_DARK} !important;
        }}
        
        /* Expanders - dark text */
        .streamlit-expanderHeader {{
            background-color: {GRAY_LIGHT};
            border-radius: 8px;
            color: {NAVY_DARK} !important;
        }}
        
        .streamlit-expanderContent {{
            color: {GRAY_TEXT} !important;
        }}
        
        /* Progress bar */
        .stProgress > div > div > div > div {{
            background-color: {YELLOW};
        }}
        
        /* Text inputs */
        .stTextInput > div > div > input,
        .stTextArea > div > div > textarea {{
            border-radius: 8px;
            color: {NAVY_DARK} !important;
            background-color: {WHITE} !important;
        }}
        
        /* Disabled text areas - force dark text */
        .stTextArea > div > div > textarea:disabled,
        .stTextArea textarea[disabled] {{
            color: {NAVY_DARK} !important;
            background-color: {GRAY_LIGHT} !important;
            -webkit-text-fill-color: {NAVY_DARK} !important;
            opacity: 1 !important;
        }}
        
        /* Select box - white text on dark background */
        .stSelectbox > div > div {{
            border-radius: 8px;
        }}
        
        /* Selectbox - force white text everywhere */
        .stSelectbox [data-baseweb="select"] span,
        .stSelectbox [data-baseweb="select"] div,
        .stSelectbox svg {{
            color: {WHITE} !important;
            fill: {WHITE} !important;
        }}
        
        /* Dropdown list options - white text */
        .stSelectbox [data-baseweb="popover"] {{
            background-color: {NAVY_DARK} !important;
        }}
        
        .stSelectbox [role="listbox"] {{
            background-color: {NAVY_DARK} !important;
        }}
        
        .stSelectbox [role="option"] {{
            color: {WHITE} !important;
        }}
        
        .stSelectbox [role="option"]:hover {{
            background-color: {NAVY_MEDIUM} !important;
        }}
        
        /* Force dropdown text white */
        div[data-baseweb="select"] span,
        div[data-baseweb="select"] div {{
            color: {WHITE} !important;
        }}
        
        ul[role="listbox"] li {{
            color: {WHITE} !important;
        }}
        
        ul[role="listbox"] li:hover {{
            background-color: {NAVY_MEDIUM} !important;
        }}
        
        /* Markdown text in main area */
        .stMarkdown {{
            color: {GRAY_TEXT};
        }}
        
        /* Code blocks */
        .stCodeBlock {{
            background-color: {GRAY_LIGHT} !important;
        }}
        
        pre {{
            color: {NAVY_DARK} !important;
            background-color: {GRAY_LIGHT} !important;
        }}
        
        code {{
            color: {NAVY_DARK} !important;
        }}
        
        /* Hide Streamlit branding */
        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}
        
        /* Yellow divider */
        .yellow-divider {{
            height: 3px;
            background: linear-gradient(90deg, {YELLOW} 0%, transparent 100%);
            border: none;
            margin: 1.5rem 0;
        }}
        
        /* Feedback section */
        .feedback-section {{
            background-color: #FEF3C7;
            border: 2px solid {YELLOW};
            border-radius: 12px;
            padding: 1rem;
            margin: 1rem 0;
        }}
        
        .feedback-section h4 {{
            color: {NAVY_DARK} !important;
            margin-bottom: 0.5rem;
        }}
        
        /* Send email section */
        .send-section {{
            background-color: #ECFDF5;
            border: 2px solid #10B981;
            border-radius: 12px;
            padding: 1rem;
            margin: 1rem 0;
        }}
        
        .send-section h4 {{
            color: {NAVY_DARK} !important;
        }}
        
        /* Info text */
        .info-text {{
            color: {GRAY_TEXT};
            font-size: 0.9rem;
        }}
        
        /* Ensure selectbox text is visible */
        [data-baseweb="select"] {{
            color: {NAVY_DARK} !important;
        }}
        
        [data-baseweb="select"] * {{
            color: {NAVY_DARK} !important;
        }}
    </style>
    """, unsafe_allow_html=True)


def render_logo():
    """Render the Tamtam logo."""
    logo_svg = """
    <div class="logo-container">
        <svg width="180" height="50" viewBox="0 0 200 50" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M8 5 C8 5 8 22 8 25 C8 32 14 35 22 35 C30 35 36 32 36 25 C36 22 36 5 36 5 Z" fill="#F0E547"/>
            <ellipse cx="22" cy="44" rx="8" ry="4" fill="#F0E547"/>
            <text x="50" y="32" font-family="Arial, Helvetica, sans-serif" font-size="26" font-weight="bold" fill="#F0E547">Tamtam</text>
        </svg>
    </div>
    """
    st.markdown(logo_svg, unsafe_allow_html=True)


def render_metric_cards(col1, col2, col3, metrics):
    """Render styled metric cards."""
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>{metrics['words']}</h3>
            <p>Words</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <h3>{metrics['revisions']}</h3>
            <p>Revisions</p>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        # Handle three states: True (approved), False (rejected), None (pending)
        approved = metrics['approved']
        if approved is True:
            status_class = "status-approved"
            status_text = "✓ Approved"
        elif approved is False:
            status_class = "status-rejected"
            status_text = "✗ Rejected"
        else:
            status_class = "status-pending"
            status_text = "⏳ Pending"
        st.markdown(f"""
        <div class="metric-card">
            <span class="{status_class}">{status_text}</span>
            <p style="margin-top: 0.5rem;">Your Review</p>
        </div>
        """, unsafe_allow_html=True)


def enhance_email_with_feedback(original_email: str, feedback: str, company_context: dict) -> str:
    """Use LLM to enhance email based on user feedback."""
    llm = ChatOpenAI(model="gpt-4o", temperature=0.7)
    
    prompt = f"""You are an expert B2B email copywriter. 
    
The user wants to improve this cold email based on their feedback.

ORIGINAL EMAIL:
{original_email}

USER FEEDBACK:
{feedback}

COMPANY CONTEXT:
- Company: {company_context.get('company_name', 'Unknown')}
- Industry: {company_context.get('industry', 'Unknown')}
- Pain Points: {company_context.get('pain_points', 'Not specified')[:300]}

Please rewrite the email incorporating the user's feedback while:
1. Keeping it professional and personalized
2. Maintaining the core value proposition
3. Staying under 150 words
4. Keeping the subject line format

Return the complete revised email with subject line."""
    
    response = llm.invoke([HumanMessage(content=prompt)])
    return response.content


# Page config
st.set_page_config(
    page_title="Tamtam × Mirakl Email Generator",
    page_icon="✉️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject custom CSS
inject_custom_css()

# --- Session State Initialization ---
if "knowledge_base" not in st.session_state:
    st.session_state.knowledge_base = None
if "graph" not in st.session_state:
    st.session_state.graph = None
if "leads" not in st.session_state:
    st.session_state.leads = []
if "generated_emails" not in st.session_state:
    st.session_state.generated_emails = {}
if "initialized" not in st.session_state:
    st.session_state.initialized = False
if "recipient_info" not in st.session_state:
    st.session_state.recipient_info = {}
if "user_approvals" not in st.session_state:
    st.session_state.user_approvals = {}  # Stores user approval decisions


def init_knowledge_base():
    """Initialize the knowledge base from PDF."""
    pdf_path = Path(__file__).parent / "Tamtam Export Nov 11 2024.pdf"
    chroma_path = Path(__file__).parent / "chroma_db"
    
    if not pdf_path.exists():
        st.error(f"PDF file not found: {pdf_path}")
        return None
    
    kb = ingest_pdf_knowledge(
        pdf_path=str(pdf_path),
        persist_directory=str(chroma_path)
    )
    return kb


def init_graph(knowledge_base: PDFKnowledgeBase):
    """Initialize the LangGraph workflow."""
    return create_email_graph(knowledge_base)


def load_leads():
    """Load leads from Excel file."""
    excel_path = Path(__file__).parent / "TamTam Lookalike Nov 13 2024.xlsx"
    
    if not excel_path.exists():
        st.error(f"Excel file not found: {excel_path}")
        return []
    
    loader = ExcelDataLoader(str(excel_path))
    return loader.get_lead_profiles()


# --- Sidebar ---
with st.sidebar:
    render_logo()
    
    st.markdown('<div class="yellow-divider"></div>', unsafe_allow_html=True)
    
    # Check API key and SMTP
    api_key_valid = bool(os.getenv("OPENAI_API_KEY"))
    langsmith_enabled = os.getenv("LANGCHAIN_TRACING_V2") == "true"
    smtp_config = SMTPConfig.from_env()
    smtp_configured = smtp_config is not None and smtp_config.is_configured()
    
    if not api_key_valid:
        st.error("⚠️ OPENAI_API_KEY missing")
    else:
        st.success("✓ OpenAI API Connected")
        
    if langsmith_enabled:
        st.success("✓ LangSmith Tracing ON")
    else:
        st.info("○ LangSmith OFF")
    
    if smtp_configured:
        st.success("✓ SMTP Configured")
    else:
        st.warning("○ SMTP Not Configured")
    
    st.markdown('<div class="yellow-divider"></div>', unsafe_allow_html=True)
    
    # Initialize button
    if st.button("🚀 Initialize System", type="primary", use_container_width=True, disabled=not api_key_valid):
        with st.spinner("Loading knowledge base..."):
            st.session_state.knowledge_base = init_knowledge_base()
        if st.session_state.knowledge_base:
            with st.spinner("Building AI workflow..."):
                st.session_state.graph = init_graph(st.session_state.knowledge_base)
            with st.spinner("Loading leads..."):
                st.session_state.leads = load_leads()
            st.session_state.initialized = True
            st.success(f"✅ Ready! {len(st.session_state.leads)} leads")
    
    st.markdown('<div class="yellow-divider"></div>', unsafe_allow_html=True)
    
    # Stats
    st.markdown("### 📊 Dashboard")
    
    total_leads = len(st.session_state.leads)
    generated_count = len(st.session_state.generated_emails)
    # Count user approvals (not auto approvals)
    approved_count = sum(1 for v in st.session_state.user_approvals.values() if v is True)
    rejected_count = sum(1 for v in st.session_state.user_approvals.values() if v is False)
    pending_count = generated_count - approved_count - rejected_count
    
    col1, col2 = st.columns(2)
    col1.metric("Total", total_leads)
    col2.metric("Generated", generated_count)
    
    if generated_count > 0:
        progress = generated_count / total_leads if total_leads > 0 else 0
        st.progress(progress)
        st.caption(f"✅ {approved_count} approved • ❌ {rejected_count} rejected • ⏳ {pending_count} pending")
    
    st.markdown('<div class="yellow-divider"></div>', unsafe_allow_html=True)
    
    # Batch processing
    st.markdown("### ⚡ Batch Generate")
    batch_limit = st.slider("Leads", 1, min(50, total_leads) if total_leads > 0 else 50, 5)
    
    if st.button("Generate Batch", use_container_width=True, disabled=not st.session_state.initialized):
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        leads_to_process = [l for l in st.session_state.leads[:batch_limit] if l.id not in st.session_state.generated_emails]
        
        for i, lead in enumerate(leads_to_process):
            status_text.text(f"⏳ {lead.company_name[:20]}...")
            
            lead_data = {
                "id": lead.id,
                "company_name": lead.company_name,
                "revenue": lead.revenue or "",
                "countries": lead.countries or "",
                "strategy_summary": lead.strategy_summary or "",
                "ecommerce_strategy": lead.ecommerce_strategy or "",
                "pain_points": lead.pain_points or "",
                "suggested_use_case": lead.suggested_use_case or "",
                "industry": lead.industry or "",
                "activity": lead.activity or "",
            }
            
            try:
                result = run_email_generation(st.session_state.graph, lead_data)
                st.session_state.generated_emails[lead.id] = result
            except Exception as e:
                st.error(f"Error: {e}")
            
            progress_bar.progress((i + 1) / len(leads_to_process))
        
        status_text.text("✅ Complete!")
        st.rerun()
    
    # Export
    st.markdown('<div class="yellow-divider"></div>', unsafe_allow_html=True)
    
    if generated_count > 0:
        if st.button("📥 Export Excel", use_container_width=True):
            export_data = []
            for lead in st.session_state.leads:
                if lead.id in st.session_state.generated_emails:
                    result = st.session_state.generated_emails[lead.id]
                    user_approved = st.session_state.user_approvals.get(lead.id, None)
                    # Map approval status to readable string
                    if user_approved is True:
                        status = "Approved"
                    elif user_approved is False:
                        status = "Rejected"
                    else:
                        status = "Pending Review"
                    
                    export_data.append({
                        "Company": lead.company_name,
                        "Industry": lead.industry,
                        "Country": lead.country,
                        "Revenue": lead.revenue,
                        "Generated Email": result.get("generated_email", ""),
                        "Word Count": result.get("email_word_count", 0),
                        "Status": status,
                    })
            
            df = pd.DataFrame(export_data)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"mirakl_emails_{timestamp}.xlsx"
            df.to_excel(filename, index=False)
            st.success(f"✅ Saved: {filename}")


# --- Main Content ---
st.markdown(f"""
<h1 style="color: {NAVY_DARK}; margin-bottom: 0;">✉️ AI Cold Email Generator</h1>
<p style="color: {GRAY_TEXT}; font-size: 1.1rem; margin-top: 0.5rem;">
    Powered by <span style="color: {YELLOW}; font-weight: bold; background: {NAVY_DARK}; padding: 2px 8px; border-radius: 4px;">Tamtam</span> Intelligence × GPT-4o × LangGraph
</p>
""", unsafe_allow_html=True)

st.markdown('<div class="yellow-divider"></div>', unsafe_allow_html=True)

if not st.session_state.initialized:
    # Welcome screen
    st.markdown(f"""
    <div style="text-align: center; padding: 3rem;">
        <h2 style="color: {NAVY_DARK};">Welcome to the Mirakl Email Generator</h2>
        <p style="color: {GRAY_TEXT}; font-size: 1.1rem; max-width: 600px; margin: 1rem auto;">
            Generate hyper-personalized B2B cold emails using AI-powered insights from Tamtam's 
            strategic intelligence database.
        </p>
        <p style="color: {GRAY_TEXT}; margin-top: 2rem;">
            👈 Click <strong>Initialize System</strong> in the sidebar to get started
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Feature cards
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="company-card">
            <h4>📊 454 Pre-Researched Leads</h4>
            <p>Company profiles with revenue, strategy, and pain points already analyzed.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="company-card">
            <h4>🧠 RAG-Powered Context</h4>
            <p>Strategic insights from Tamtam PDF enriches every email.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="company-card">
            <h4>📧 Send Directly</h4>
            <p>Review, customize, and send emails directly via SMTP.</p>
        </div>
        """, unsafe_allow_html=True)

else:
    # Main app interface
    col_left, col_right = st.columns([1, 2])
    
    with col_left:
        st.markdown(f"<h3 style='color: {NAVY_DARK};'>🏢 Companies</h3>", unsafe_allow_html=True)
        
        # Search
        search_query = st.text_input("🔍 Search", placeholder="Type company name...", label_visibility="collapsed")
        
        # Filter leads
        filtered_leads = st.session_state.leads
        if search_query:
            filtered_leads = [
                l for l in st.session_state.leads 
                if search_query.lower() in l.company_name.lower()
            ]
        
        # Company selector - shows user approval status
        def format_company(lead):
            if lead.id in st.session_state.generated_emails:
                # Check user approval status
                user_approved = st.session_state.user_approvals.get(lead.id, None)
                if user_approved is True:
                    return f"✅ {lead.company_name}"
                elif user_approved is False:
                    return f"❌ {lead.company_name}"
                else:
                    return f"📝 {lead.company_name}"  # Generated but pending review
            return f"⬜ {lead.company_name}"  # Not generated
        
        # Preserve selected company across reruns
        if "selected_company_id" not in st.session_state:
            st.session_state.selected_company_id = None
        
        # Find current index based on stored company ID
        current_index = 0
        display_leads = filtered_leads[:100]
        if st.session_state.selected_company_id:
            for i, lead in enumerate(display_leads):
                if lead.id == st.session_state.selected_company_id:
                    current_index = i
                    break
        
        selected_company = st.selectbox(
            "Select Company",
            options=display_leads,
            format_func=format_company,
            index=current_index,
            label_visibility="collapsed",
            key="company_selector"
        )
        
        # Update stored company ID when selection changes
        if selected_company:
            st.session_state.selected_company_id = selected_company.id
        
        st.caption(f"Showing {min(100, len(filtered_leads))} of {len(filtered_leads)} companies")
    
    with col_right:
        if selected_company:
            # Company header
            st.markdown(f"<h2 style='color: {NAVY_DARK}; margin-bottom: 0.5rem;'>{selected_company.company_name}</h2>", unsafe_allow_html=True)
            
            # Quick info
            pills = []
            if selected_company.industry:
                pills.append(f"🏭 {selected_company.industry}")
            if selected_company.country:
                pills.append(f"📍 {selected_company.country}")
            if selected_company.revenue:
                pills.append(f"💰 {selected_company.revenue}")
            
            st.markdown(f"<p style='color: {GRAY_TEXT};'>{' • '.join(pills)}</p>", unsafe_allow_html=True)
            
            # Tabs
            tab1, tab2, tab3 = st.tabs(["📋 Profile", "✉️ Email", "🔍 Debug"])
            
            with tab1:
                st.markdown(f"""
                <div class="company-card">
                    <p><strong>Company Size:</strong> {selected_company.company_size or 'N/A'}</p>
                    <p><strong>Activity:</strong> {selected_company.activity or 'N/A'}</p>
                    <p><strong>Countries:</strong> {(selected_company.countries or 'N/A')[:150]}...</p>
                </div>
                """, unsafe_allow_html=True)
                
                if selected_company.website:
                    st.markdown(f"🌐 [{selected_company.website}]({selected_company.website})")
                if selected_company.linkedin_url:
                    st.markdown(f"💼 [LinkedIn Profile]({selected_company.linkedin_url})")
                
                with st.expander("📈 Strategy Summary", expanded=True):
                    st.write(selected_company.strategy_summary or "No strategy data available")
                
                with st.expander("⚠️ Pain Points"):
                    st.write(selected_company.pain_points or "No pain points data available")
                
                with st.expander("💡 Recommended Mirakl Use Case"):
                    st.write(selected_company.suggested_use_case or "No use case data available")
            
            with tab2:
                # Generate button
                col_btn, col_space = st.columns([1, 2])
                with col_btn:
                    generate_clicked = st.button(
                        "🚀 Generate Email", 
                        type="primary", 
                        use_container_width=True
                    )
                
                if generate_clicked:
                    with st.spinner("🤖 AI is crafting your personalized email..."):
                        lead_data = {
                            "id": selected_company.id,
                            "company_name": selected_company.company_name,
                            "revenue": selected_company.revenue or "",
                            "countries": selected_company.countries or "",
                            "strategy_summary": selected_company.strategy_summary or "",
                            "ecommerce_strategy": selected_company.ecommerce_strategy or "",
                            "pain_points": selected_company.pain_points or "",
                            "suggested_use_case": selected_company.suggested_use_case or "",
                            "industry": selected_company.industry or "",
                            "activity": selected_company.activity or "",
                        }
                        
                        try:
                            result = run_email_generation(st.session_state.graph, lead_data)
                            st.session_state.generated_emails[selected_company.id] = result
                            st.success("✅ Email generated!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error: {e}")
                
                # Show generated email
                if selected_company.id in st.session_state.generated_emails:
                    result = st.session_state.generated_emails[selected_company.id]
                    
                    # Get user approval status (default: pending)
                    user_approved = st.session_state.user_approvals.get(selected_company.id, None)
                    
                    # Metrics
                    st.markdown("---")
                    col_m1, col_m2, col_m3 = st.columns(3)
                    render_metric_cards(col_m1, col_m2, col_m3, {
                        'words': result.get("email_word_count", 0),
                        'revisions': result.get("revision_count", 0),
                        'approved': user_approved  # Use user approval, not auto
                    })
                    
                    # --- USER APPROVAL SECTION ---
                    st.markdown("---")
                    st.markdown(f"<h4 style='color: {NAVY_DARK};'>✅ Approve this email?</h4>", unsafe_allow_html=True)
                    
                    col_approve, col_reject, col_status = st.columns([1, 1, 2])
                    
                    with col_approve:
                        if st.button("👍 Approve", key=f"approve_{selected_company.id}", use_container_width=True):
                            st.session_state.user_approvals[selected_company.id] = True
                            st.rerun()
                    
                    with col_reject:
                        if st.button("👎 Reject", key=f"reject_{selected_company.id}", use_container_width=True):
                            st.session_state.user_approvals[selected_company.id] = False
                            st.rerun()
                    
                    with col_status:
                        if user_approved is True:
                            st.success("✅ You approved this email")
                        elif user_approved is False:
                            st.error("❌ You rejected this email - enhance it below")
                        else:
                            st.info("⏳ Pending your review")
                    
                    st.markdown("---")
                    
                    # Email content - FIXED VISIBILITY
                    st.markdown(f"<h4 style='color: {NAVY_DARK};'>📧 Generated Email</h4>", unsafe_allow_html=True)
                    
                    email_content = result.get("generated_email", "No email generated")
                    
                    st.markdown(f"""
                    <div class="email-card">
                        <div style="white-space: pre-wrap; color: {NAVY_DARK}; line-height: 1.6;">
{email_content}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # --- FEEDBACK SECTION ---
                    st.markdown("---")
                    st.markdown(f"""
                    <div class="feedback-section">
                        <h4>💬 Not satisfied? Provide feedback to improve</h4>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    feedback = st.text_area(
                        "Your feedback",
                        placeholder="E.g., 'Make it shorter', 'Add more urgency', 'Mention their recent acquisition', 'Be more casual'...",
                        key=f"feedback_{selected_company.id}",
                        label_visibility="collapsed"
                    )
                    
                    if st.button("🔄 Enhance with Feedback", disabled=not feedback):
                        with st.spinner("🤖 Enhancing email based on your feedback..."):
                            try:
                                enhanced_email = enhance_email_with_feedback(
                                    email_content,
                                    feedback,
                                    {
                                        "company_name": selected_company.company_name,
                                        "industry": selected_company.industry,
                                        "pain_points": selected_company.pain_points
                                    }
                                )
                                # Update the stored email
                                st.session_state.generated_emails[selected_company.id]["generated_email"] = enhanced_email
                                st.session_state.generated_emails[selected_company.id]["email_word_count"] = len(enhanced_email.split())
                                st.success("✅ Email enhanced!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Error enhancing email: {e}")
                    
                    # --- SEND EMAIL SECTION ---
                    st.markdown("---")
                    st.markdown(f"""
                    <div class="send-section">
                        <h4>📤 Send this email</h4>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Recipient info
                    col_name, col_email = st.columns(2)
                    
                    with col_name:
                        recipient_name = st.text_input(
                            "Recipient Name",
                            value=st.session_state.recipient_info.get(selected_company.id, {}).get("name", ""),
                            placeholder="e.g., John Smith",
                            key=f"recipient_name_{selected_company.id}"
                        )
                    
                    with col_email:
                        recipient_email = st.text_input(
                            "Recipient Email",
                            value=st.session_state.recipient_info.get(selected_company.id, {}).get("email", ""),
                            placeholder="e.g., john.smith@company.com",
                            key=f"recipient_email_{selected_company.id}"
                        )
                    
                    # Save recipient info
                    if recipient_name or recipient_email:
                        st.session_state.recipient_info[selected_company.id] = {
                            "name": recipient_name,
                            "email": recipient_email
                        }
                    
                    # Check SMTP config
                    smtp_config = SMTPConfig.from_env()
                    smtp_ready = smtp_config is not None and smtp_config.is_configured()
                    
                    col_send, col_status = st.columns([1, 2])
                    
                    with col_send:
                        send_disabled = not smtp_ready or not recipient_email or not recipient_name
                        
                        if st.button("📧 Send Email", type="primary", disabled=send_disabled, use_container_width=True):
                            with st.spinner("Sending email..."):
                                success, message = send_email(
                                    to_email=recipient_email,
                                    to_name=recipient_name,
                                    email_content=email_content,
                                    config=smtp_config
                                )
                                
                                if success:
                                    st.success(f"✅ {message}")
                                else:
                                    st.error(f"❌ {message}")
                    
                    with col_status:
                        if not smtp_ready:
                            st.warning("⚠️ SMTP not configured. Add credentials to .env file.")
                        elif not recipient_email:
                            st.info("Enter recipient email to send")
                        elif not recipient_name:
                            st.info("Enter recipient name to personalize")
                    
                    # Copy raw text
                    with st.expander("📋 Copy Raw Text"):
                        st.code(email_content, language=None)
                else:
                    st.markdown(f"""
                    <div style="text-align: center; padding: 2rem; color: {GRAY_TEXT};">
                        <p>👆 Click <strong>Generate Email</strong> to create a personalized email for this company</p>
                    </div>
                    """, unsafe_allow_html=True)
            
            with tab3:
                if selected_company.id in st.session_state.generated_emails:
                    result = st.session_state.generated_emails[selected_company.id]
                    
                    st.markdown(f"<h4 style='color: {NAVY_DARK};'>🔍 QA Manager's Critique</h4>", unsafe_allow_html=True)
                    st.text_area("Critique", result.get("critique", "No critique available"), height=150, disabled=True)
                    
                    st.markdown(f"<h4 style='color: {NAVY_DARK};'>📚 Retrieved PDF Context (RAG)</h4>", unsafe_allow_html=True)
                    st.text_area("Context", result.get("pdf_context", "No context retrieved")[:2000], height=200, disabled=True)
                    
                    if result.get("error_message"):
                        st.error(f"⚠️ Error: {result['error_message']}")
                else:
                    st.markdown(f"<p style='color: {GRAY_TEXT};'>Generate an email first to see debug information</p>", unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown(f"""
<div style="text-align: center; padding: 1rem; color: {GRAY_TEXT};">
    <small>Built with ❤️ using <span style="color: {YELLOW}; font-weight: bold;">Tamtam</span> × LangGraph × GPT-4o × ChromaDB</small>
</div>
""", unsafe_allow_html=True)
