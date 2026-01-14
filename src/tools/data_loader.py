"""Data loading utilities for Excel files."""

import pandas as pd
from pathlib import Path
from typing import List, Dict, Any, Optional
from src.models.lead_profile import LeadProfile


class ExcelDataLoader:
    """Handles loading and processing of lead data from Excel files."""
    
    def __init__(self, filepath: str):
        self.filepath = Path(filepath)
        self._df: Optional[pd.DataFrame] = None
    
    @property
    def dataframe(self) -> pd.DataFrame:
        """Lazy load the dataframe."""
        if self._df is None:
            self._df = pd.read_excel(self.filepath)
        return self._df
    
    def get_raw_rows(self) -> List[Dict[str, Any]]:
        """Return all rows as list of dictionaries."""
        return self.dataframe.to_dict('records')
    
    def get_lead_profiles(self) -> List[LeadProfile]:
        """Return all rows as LeadProfile objects."""
        return [LeadProfile.from_excel_row(row) for row in self.get_raw_rows()]
    
    def get_lead_by_id(self, lead_id: int) -> Optional[LeadProfile]:
        """Get a specific lead by ID."""
        df = self.dataframe
        filtered = df[df['Id'] == lead_id]
        if filtered.empty:
            return None
        return LeadProfile.from_excel_row(filtered.iloc[0].to_dict())
    
    def get_lead_by_name(self, company_name: str) -> Optional[LeadProfile]:
        """Get a specific lead by company name (case-insensitive)."""
        df = self.dataframe
        filtered = df[df['Name'].str.lower() == company_name.lower()]
        if filtered.empty:
            return None
        return LeadProfile.from_excel_row(filtered.iloc[0].to_dict())
    
    def get_leads_by_country(self, country: str) -> List[LeadProfile]:
        """Get all leads from a specific country."""
        df = self.dataframe
        filtered = df[df['Country'].str.lower() == country.lower()]
        return [LeadProfile.from_excel_row(row) for row in filtered.to_dict('records')]
    
    def get_sample_leads(self, n: int = 5) -> List[LeadProfile]:
        """Get a sample of n leads for testing."""
        df = self.dataframe.head(n)
        return [LeadProfile.from_excel_row(row) for row in df.to_dict('records')]
    
    @property
    def total_leads(self) -> int:
        """Return total number of leads in the file."""
        return len(self.dataframe)


def load_excel_leads(filepath: str) -> List[Dict[str, Any]]:
    """
    Load leads from Excel file.
    
    Args:
        filepath: Path to the Excel file
        
    Returns:
        List of dictionaries, one per row
    """
    loader = ExcelDataLoader(filepath)
    return loader.get_raw_rows()


def save_results_to_excel(
    leads: List[LeadProfile],
    emails: List[str],
    output_path: str
) -> None:
    """
    Save generated emails back to Excel.
    
    Args:
        leads: List of LeadProfile objects
        emails: List of generated emails (same order as leads)
        output_path: Path for the output Excel file
    """
    data = []
    for lead, email in zip(leads, emails):
        data.append({
            'Id': lead.id,
            'Company': lead.company_name,
            'Country': lead.country,
            'Industry': lead.industry,
            'Revenue': lead.revenue,
            'Strategy': lead.strategy_summary[:200] if lead.strategy_summary else '',
            'Pain Points': lead.pain_points[:200] if lead.pain_points else '',
            'Use Case': lead.suggested_use_case[:200] if lead.suggested_use_case else '',
            'Generated_Email': email,
        })
    
    df = pd.DataFrame(data)
    df.to_excel(output_path, index=False)
    print(f"Results saved to {output_path}")
