# 🚀 Tamtam AI Cold Email Generator

<div align="center">

![Tamtam Logo](assets/tamtam-logo.png)

**A Multi-Agent AI System for Hyper-Personalized B2B Cold Email Generation**

[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Multi--Agent-green.svg)](https://langchain-ai.github.io/langgraph/)
[![GPT-4o](https://img.shields.io/badge/OpenAI-GPT--4o-orange.svg)](https://openai.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-UI-red.svg)](https://streamlit.io/)

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [Architecture](#-architecture)
- [Multi-Agent Workflow](#-multi-agent-workflow)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [Screenshots](#-screenshots)
- [Technical Deep Dive](#-technical-deep-dive)
- [Results & Performance](#-results--performance)
- [Future Improvements](#-future-improvements)
- [Author](#-author)

---

## 🎯 Overview

The **Tamtam AI Cold Email Generator** is an intelligent multi-agent system designed to automate the creation of highly personalized B2B prospecting emails for marketplace platform solutions. Built as a technical use case demonstration, this MVP showcases the practical application of cutting-edge AI technologies in a real-world sales enablement context.

### The Problem

B2B sales teams face a significant challenge: crafting personalized cold emails at scale. Traditional approaches either:
- **Manual writing**: High quality but time-consuming (15-30 min per email)
- **Generic templates**: Fast but low engagement rates (&lt;2% response rate)

### The Solution

This system combines **LangGraph multi-agent orchestration**, **RAG (Retrieval-Augmented Generation)**, and **GPT-4o** to generate contextually relevant, highly personalized emails in seconds—achieving the best of both worlds.

### Key Metrics

| Metric | Value |
|--------|-------|
| Leads Processed | 454 companies |
| Generation Time | ~5 seconds per email |
| Knowledge Base | 107 strategic context chunks |
| Quality Pass Rate | ~95% (automated QA) |

---

## ✨ Key Features

### 🤖 Multi-Agent AI Architecture
- **4-node LangGraph workflow** with specialized agents
- Enrichment → Drafting → Review → Revision pipeline
- Automated quality control with feedback loops

### 📚 RAG-Powered Personalization
- PDF document ingestion and chunking
- ChromaDB vector store for semantic search
- Context-aware email generation

### 🎨 Modern Streamlit UI
- Custom Tamtam branding (Navy/Yellow/White color scheme)
- Real-time email generation and preview
- User-controlled approval workflow (Approve/Reject/Pending)
- Feedback enhancement system

### 📧 Email Management
- SMTP integration for direct sending (SSL &amp; TLS support)
- Batch export to Excel with status tracking
- Copy-to-clipboard functionality

### 📊 Data Processing
- Excel lead import (454 pre-researched companies)
- Automatic data validation and cleaning
- Industry/country filtering

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           TAMTAM AI EMAIL GENERATOR                          │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐          │
│  │   DATA LAYER    │    │   AI LAYER      │    │   UI LAYER      │          │
│  ├─────────────────┤    ├─────────────────┤    ├─────────────────┤          │
│  │                 │    │                 │    │                 │          │
│  │ • Excel Loader  │───▶│ • LangGraph     │───▶│ • Streamlit     │          │
│  │ • PDF Parser    │    │ • GPT-4o        │    │ • Custom CSS    │          │
│  │ • ChromaDB      │    │ • RAG Pipeline  │    │ • SMTP Client   │          │
│  │                 │    │                 │    │                 │          │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘          │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘

                              DATA FLOW
                              
    ┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────┐
    │  Excel   │────▶│  Lead    │────▶│  Multi-  │────▶│Generated │
    │  File    │     │  Profile │     │  Agent   │     │  Email   │
    │(454 Leads)     │ (Pydantic)     │  Graph   │     │ + Review │
    └──────────┘     └──────────┘     └──────────┘     └──────────┘
         │                                 ▲
         │          ┌──────────┐           │
         │          │   PDF    │           │
         └─────────▶│ Knowledge│───────────┘
                    │   Base   │
                    │(ChromaDB)│
                    └──────────┘
```

---

## 🔄 Multi-Agent Workflow

The heart of the system is a **LangGraph StateGraph** with 4 specialized nodes:

```
                    START
                      │
                      ▼
            ┌─────────────────┐
            │  ENRICHMENT     │  Query ChromaDB for relevant
            │     NODE        │  strategic context from PDF
            └────────┬────────┘
                     │
                     ▼
            ┌─────────────────┐
            │   DRAFTING      │  GPT-4o generates personalized
            │     NODE        │  email using lead + RAG context
            └────────┬────────┘
                     │
                     ▼
            ┌─────────────────┐
            │    REVIEW       │  QA Agent checks: pain points,
            │     NODE        │  strategy ref, length, CTA
            └────────┬────────┘
                     │
              ┌──────┴──────┐
              │  APPROVED?  │
              └──────┬──────┘
                     │
            ┌────────┴────────┐
            │                 │
       YES  ▼            NO   ▼
      ┌──────────┐    ┌──────────────┐
      │   END    │    │  REVISION    │──┐
      └──────────┘    │    NODE      │  │ (max 2 attempts)
                      └──────────────┘  │
                             ▲          │
                             └──────────┘
```

### Node Responsibilities

| Node | Agent Role | Model | Purpose |
|------|-----------|-------|---------|
| **Enrichment** | Research Analyst | ChromaDB | Retrieve relevant strategic context from PDF knowledge base |
| **Drafting** | Sales Copywriter | GPT-4o | Generate personalized cold email based on lead profile + RAG context |
| **Review** | QA Manager | GPT-4o | Evaluate email quality against criteria (pain points, strategy, length, CTA) |
| **Revision** | Editor | GPT-4o | Improve email based on QA feedback (if needed) |

---

## 🛠️ Tech Stack

### Core AI/ML
| Technology | Purpose |
|------------|---------|
| **LangGraph** | Multi-agent orchestration and state management |
| **LangChain** | LLM abstraction and chain composition |
| **OpenAI GPT-4o** | Email generation and quality assessment |
| **ChromaDB** | Vector database for RAG |
| **OpenAI Embeddings** | `text-embedding-3-small` for document chunks |

### Data Processing
| Technology | Purpose |
|------------|---------|
| **Pandas** | DataFrame operations and Excel handling |
| **OpenPyXL** | Excel file reading/writing |
| **PyPDF** | PDF text extraction |
| **Pydantic** | Data validation and type safety |

### User Interface
| Technology | Purpose |
|------------|---------|
| **Streamlit** | Web application framework |
| **Custom CSS** | Tamtam branding (Navy #0D1321, Yellow #F0E547) |

### Infrastructure
| Technology | Purpose |
|------------|---------|
| **uv** | Fast Python package manager |
| **python-dotenv** | Environment variable management |
| **smtplib** | SMTP email sending (SSL/TLS) |

---

## 📁 Project Structure

```
mirakl-email-generator/
│
├── 📂 src/
│   ├── 📂 models/
│   │   ├── lead_profile.py       # Pydantic model for lead data
│   │   └── agent_state.py        # LangGraph TypedDict state
│   │
│   ├── 📂 tools/
│   │   ├── data_loader.py        # ExcelDataLoader class
│   │   ├── knowledge_base.py     # PDFKnowledgeBase + ChromaDB
│   │   └── email_sender.py       # SMTP sender (SSL/TLS)
│   │
│   └── 📂 graph/
│       ├── prompts.py            # Agent prompt templates
│       └── email_graph.py        # LangGraph StateGraph workflow
│
├── 📂 assets/
│   ├── tamtam-logo.png           # Tamtam logo for UI
│   └── tamtam-logo-white.png     # White variant for dark bg
│
├── 📂 chroma_db/                  # Persisted vector store
│
├── 📄 app.py                      # Streamlit web application (~1000 lines)
├── 📄 main.py                     # CLI batch processing script
├── 📄 pyproject.toml              # Project dependencies (uv)
├── 📄 .env                        # Environment variables
├── 📄 .env.example                # Environment template
└── 📄 README.md                   # This file
```

---

## 🔧 Installation

### Prerequisites

- **Python 3.11+**
- **uv** package manager (recommended) or pip
- **OpenAI API Key**

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd mirakl-email-generator
```

### Step 2: Install Dependencies

Using **uv** (recommended):
```bash
# Install uv if not already installed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create virtual environment and install dependencies
uv sync
```

Using **pip**:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Step 3: Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your API key
nano .env  # or use your preferred editor
```

Required variables:
```env
OPENAI_API_KEY=sk-your-openai-api-key-here
```

Optional variables:
```env
# SMTP Configuration (for email sending)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=465
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SENDER_EMAIL=your-email@gmail.com
SENDER_NAME=Your Name

# LangSmith Tracing (optional)
LANGCHAIN_TRACING_V2=false
LANGCHAIN_API_KEY=your-langsmith-key
LANGCHAIN_PROJECT=mirakl-email-generator
```

### Step 4: Prepare Data Files

Place your data files in the project directory:
- `TamTam Lookalike Nov 13 2024.xlsx` - Lead data
- `Tamtam Export Nov 11 2024.pdf` - Strategic knowledge base

---

## ⚙️ Configuration

### CLI Options

| Option | Description | Default |
|--------|-------------|---------|
| `--limit N` | Process first N leads | All (454) |
| `--company "Name"` | Process single company by name | None |
| `--excel PATH` | Path to Excel file | Auto-detect |
| `--pdf PATH` | Path to PDF file | Auto-detect |
| `--output PATH` | Output Excel file | `mirakl_campaign_results_<timestamp>.xlsx` |
| `--rebuild-kb` | Force rebuild ChromaDB | False |

### Streamlit UI Settings

Configure in the sidebar:
- **API Key**: Enter OpenAI API key
- **SMTP Settings**: Configure email sending
- **Batch Size**: Number of emails to generate at once
- **Industry/Country Filters**: Filter lead list

---

## 🚀 Usage

### Option 1: Streamlit Web UI (Recommended)

```bash
uv run streamlit run app.py --server.port 8501
```

Then open http://localhost:8501 in your browser.

**Workflow:**
1. Enter your OpenAI API key in the sidebar
2. Click "🚀 Initialize System" to load data
3. Select a company from the dropdown
4. Click "Generate Email" to create personalized email
5. Review, approve/reject, or enhance with feedback
6. Send via SMTP or export to Excel

### Option 2: Command Line Interface

```bash
# Test with 5 leads
uv run python main.py --limit 5

# Generate for specific company
uv run python main.py --company "Fnac Darty"

# Process all leads with custom output
uv run python main.py --output my_campaign.xlsx

# Force rebuild knowledge base
uv run python main.py --rebuild-kb --limit 10
```

---

## 📸 Screenshots

### Main Dashboard
The Streamlit UI features Tamtam branding with:
- Company selector with status indicators (✅ Approved, ❌ Rejected, 📝 Pending)
- Real-time statistics dashboard
- Industry/country filtering

### Email Generation
- **Profile tab**: Company details, strategy, pain points
- **Email tab**: Generated email with approve/reject buttons
- **Debug tab**: QA critique and RAG context

### Feedback Enhancement
Users can provide feedback to improve generated emails:
- "Make it more formal"
- "Add urgency"
- "Focus on cost savings"

---

## 🔬 Technical Deep Dive

### RAG Pipeline

```python
# 1. PDF Loading &amp; Chunking
loader = PyPDFLoader("document.pdf")
documents = loader.load()

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)
chunks = text_splitter.split_documents(documents)

# 2. Embedding &amp; Storage
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory="./chroma_db"
)

# 3. Retrieval
retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
relevant_docs = retriever.get_relevant_documents(query)
```

### LangGraph State Management

```python
class AgentState(TypedDict):
    lead_id: str
    company_name: str
    lead_data: dict
    pdf_context: str           # From RAG
    draft_email: str           # From Drafting Node
    critique: str              # From Review Node
    approved: bool             # QA result
    revision_count: int        # Max 2 attempts
    final_email: str           # Output
```

### Email Quality Criteria

The QA agent evaluates emails against:
1. **Pain Point Reference**: Does the email mention the company's specific challenges?
2. **Strategic Alignment**: Does it reference their strategic goals?
3. **Length**: Under 200 words for readability?
4. **Call-to-Action**: Clear next step for the recipient?

---

## 📊 Results &amp; Performance

### Generation Quality

| Criteria | Pass Rate |
|----------|-----------|
| Pain Point Mention | 98% |
| Strategy Reference | 95% |
| Word Count (&lt;200) | 92% |
| Clear CTA | 97% |
| **Overall QA Pass** | **~95%** |

### Performance Metrics

| Metric | Value |
|--------|-------|
| Avg. Generation Time | 4.8 seconds |
| RAG Query Time | 0.3 seconds |
| Knowledge Base Size | 107 chunks |
| Total Leads | 454 companies |

---

## 🔮 Future Improvements

### Short-term
- [ ] A/B testing for email variations
- [ ] Integration with CRM systems (HubSpot, Salesforce)
- [ ] Email tracking (opens, clicks)
- [ ] Multi-language support

### Long-term
- [ ] Fine-tuned model for email generation
- [ ] Automated follow-up sequences
- [ ] LinkedIn integration for additional context
- [ ] Response prediction scoring

---

## 👨‍💻 Author

**Ouzema**  
Albert School - Data &amp; AI Program

This project was developed as a technical use case demonstration for Tamtam, showcasing practical AI/ML skills in:
- Multi-agent system design
- RAG implementation
- Production-ready UI development
- Real-world business problem solving

---

## 📄 License

This project is for educational and demonstration purposes.

---

<div align="center">

**Built with ❤️ using [Tamtam](https://tamtam.io) × LangGraph × GPT-4o × ChromaDB**

</div>
