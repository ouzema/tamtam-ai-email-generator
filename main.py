#!/usr/bin/env python3
"""
Main execution script for the Mirakl AI Cold Email Generator.

Usage:
    uv run python main.py                    # Process all leads
    uv run python main.py --limit 5          # Process first 5 leads
    uv run python main.py --company "Fnac"   # Process specific company
"""

import os
import sys
import argparse
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
import pandas as pd

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.tools.data_loader import ExcelDataLoader, save_results_to_excel
from src.tools.knowledge_base import ingest_pdf_knowledge
from src.graph.email_graph import create_email_graph, run_email_generation
from src.models.lead_profile import LeadProfile


def main():
    """Main execution function."""
    
    # Parse arguments
    parser = argparse.ArgumentParser(description="Mirakl AI Cold Email Generator")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of leads to process")
    parser.add_argument("--company", type=str, default=None, help="Process specific company by name")
    parser.add_argument("--excel", type=str, default="../TamTam Lookalike Nov 13 2024.xlsx", help="Path to Excel file")
    parser.add_argument("--pdf", type=str, default="../Tamtam Export Nov 11 2024.pdf", help="Path to PDF file")
    parser.add_argument("--output", type=str, default=None, help="Output file path")
    parser.add_argument("--rebuild-kb", action="store_true", help="Force rebuild knowledge base")
    args = parser.parse_args()
    
    # Load environment variables
    load_dotenv()
    
    # Check for OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ Error: OPENAI_API_KEY not found in environment variables")
        print("   Create a .env file with: OPENAI_API_KEY=sk-your-key-here")
        sys.exit(1)
    
    print("=" * 60)
    print("🚀 MIRAKL AI COLD EMAIL GENERATOR")
    print("=" * 60)
    
    # --- Step 1: Initialize Knowledge Base ---
    print("\n📚 Step 1: Initializing Knowledge Base...")
    
    pdf_path = Path(__file__).parent / args.pdf
    if not pdf_path.exists():
        print(f"❌ Error: PDF file not found at {pdf_path}")
        sys.exit(1)
    
    # Delete existing ChromaDB if rebuilding
    chroma_path = Path(__file__).parent / "chroma_db"
    if args.rebuild_kb and chroma_path.exists():
        import shutil
        shutil.rmtree(chroma_path)
        print("   Cleared existing knowledge base")
    
    knowledge_base = ingest_pdf_knowledge(
        pdf_path=str(pdf_path),
        persist_directory=str(chroma_path),
        chunk_size=500,
        chunk_overlap=50
    )
    
    # --- Step 2: Load Excel Leads ---
    print("\n📊 Step 2: Loading Excel Leads...")
    
    excel_path = Path(__file__).parent / args.excel
    if not excel_path.exists():
        print(f"❌ Error: Excel file not found at {excel_path}")
        sys.exit(1)
    
    loader = ExcelDataLoader(str(excel_path))
    print(f"   Found {loader.total_leads} leads in file")
    
    # Get leads to process
    if args.company:
        lead = loader.get_lead_by_name(args.company)
        if not lead:
            print(f"❌ Error: Company '{args.company}' not found")
            sys.exit(1)
        leads = [lead]
    elif args.limit:
        leads = loader.get_sample_leads(args.limit)
    else:
        leads = loader.get_lead_profiles()
    
    print(f"   Processing {len(leads)} lead(s)")
    
    # --- Step 3: Create Graph Workflow ---
    print("\n🔄 Step 3: Creating LangGraph Workflow...")
    graph = create_email_graph(knowledge_base)
    print("   Graph compiled successfully")
    
    # --- Step 4: Process Each Lead ---
    print("\n✉️  Step 4: Generating Emails...")
    print("-" * 60)
    
    results = []
    emails = []
    
    for i, lead in enumerate(leads, 1):
        print(f"\n[{i}/{len(leads)}] Processing: {lead.company_name}")
        
        # Convert LeadProfile to dict for the graph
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
            # Run the workflow
            final_state = run_email_generation(graph, lead_data)
            
            email = final_state.get("generated_email", "Error: No email generated")
            word_count = final_state.get("email_word_count", 0)
            revisions = final_state.get("revision_count", 0)
            approved = final_state.get("is_approved", False)
            
            print(f"   ✅ Generated ({word_count} words, {revisions} revisions, {'approved' if approved else 'not approved'})")
            
            results.append({
                "lead": lead,
                "email": email,
                "word_count": word_count,
                "revisions": revisions,
                "approved": approved,
                "error": final_state.get("error_message"),
            })
            emails.append(email)
            
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
            results.append({
                "lead": lead,
                "email": f"Error: {str(e)}",
                "word_count": 0,
                "revisions": 0,
                "approved": False,
                "error": str(e),
            })
            emails.append(f"Error: {str(e)}")
    
    # --- Step 5: Save Results ---
    print("\n" + "-" * 60)
    print("\n💾 Step 5: Saving Results...")
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = args.output or f"mirakl_campaign_results_{timestamp}.xlsx"
    output_path = Path(__file__).parent / output_path
    
    save_results_to_excel(leads, emails, str(output_path))
    
    # --- Summary ---
    print("\n" + "=" * 60)
    print("📈 SUMMARY")
    print("=" * 60)
    print(f"   Total leads processed: {len(results)}")
    print(f"   Successful emails: {sum(1 for r in results if not r['error'])}")
    print(f"   Approved emails: {sum(1 for r in results if r['approved'])}")
    print(f"   Output file: {output_path}")
    print("\n✨ Done!")
    
    return results


if __name__ == "__main__":
    main()
