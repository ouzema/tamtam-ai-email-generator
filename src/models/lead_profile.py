"""Pydantic model for Lead Profile data from Excel."""

from pydantic import BaseModel, Field
from typing import Optional


class LeadProfile(BaseModel):
    """Lead profile containing company information from the Excel file."""
    
    id: int = Field(description="Company ID from TamTam")
    company_name: str = Field(description="Target Company Name")
    linkedin_url: Optional[str] = Field(default=None, description="LinkedIn company URL")
    website: Optional[str] = Field(default=None, description="Company website")
    country: Optional[str] = Field(default=None, description="Primary country")
    activity: Optional[str] = Field(default=None, description="Main business activity")
    industry: Optional[str] = Field(default=None, description="Industry sector")
    company_size: Optional[str] = Field(default=None, description="Employee count range")
    revenue: Optional[str] = Field(default=None, description="Company revenue")
    countries: Optional[str] = Field(default=None, description="Geographic presence")
    strategy_summary: Optional[str] = Field(default=None, description="Strategic goals summary")
    ecommerce_strategy: Optional[str] = Field(default=None, description="E-commerce strategy")
    pain_points: Optional[str] = Field(default=None, description="Business challenges")
    suggested_use_case: Optional[str] = Field(default=None, description="Mirakl product use cases")
    
    @classmethod
    def from_excel_row(cls, row: dict) -> "LeadProfile":
        """Create LeadProfile from an Excel row dictionary."""
        return cls(
            id=int(row.get("Id", 0)),
            company_name=str(row.get("Name", "Unknown")),
            linkedin_url=str(row.get("LinkedInURL", "")) if row.get("LinkedInURL") else None,
            website=str(row.get("Website", "")) if row.get("Website") else None,
            country=str(row.get("Country", "")) if row.get("Country") else None,
            activity=str(row.get("Activity", "")) if row.get("Activity") else None,
            industry=str(row.get("Industry", "")) if row.get("Industry") else None,
            company_size=str(row.get("CompanySize", "")) if row.get("CompanySize") else None,
            revenue=str(row.get("Revenue", "")) if row.get("Revenue") else None,
            countries=str(row.get("Countries", "")) if row.get("Countries") else None,
            strategy_summary=str(row.get("Strategy", "")) if row.get("Strategy") else None,
            ecommerce_strategy=str(row.get("E-commerce in Strat", "")) if row.get("E-commerce in Strat") else None,
            pain_points=str(row.get("Pain Points", "")) if row.get("Pain Points") else None,
            suggested_use_case=str(row.get("Products & use cases", "")) if row.get("Products & use cases") else None,
        )
    
    def get_context_summary(self) -> str:
        """Generate a summary for context retrieval queries."""
        parts = [f"Company: {self.company_name}"]
        if self.industry:
            parts.append(f"Industry: {self.industry}")
        if self.activity:
            parts.append(f"Activity: {self.activity}")
        return " | ".join(parts)
