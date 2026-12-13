from typing import List, Optional
from pydantic import BaseModel, Field

class ClarityCheck(BaseModel):
    is_clear: bool = Field(description="True if the hiring request has enough specificity (role, location) to search immediately. False if ambiguous (e.g. 'Engineer, Texas').")
    questions: List[str] = Field(description="1-3 targeted clarifying questions if not clear, empty list if clear.")

class SearchPlanModel(BaseModel):
    title_variants: List[str] = Field(description="List of job title variants to search for.")
    location: str = Field(description="Cleaned location string.")
    max_days_old: int = Field(description="Max age of postings in days (default 30).")
    target_postings: int = Field(description="Target number of postings to gather.")

class MarketBriefOutput(BaseModel):
    summary: str = Field(description="2-3 sentences on the market for this role and location.")
    insights_demand: str = Field(description="Demand & volume insights with confidence tag and posting count.")
    insights_compensation: str = Field(description="Compensation range (median & middle 50%) and disclosure share with confidence tag.")
    insights_skills: str = Field(description="Most-requested skills with spelling variants merged, with confidence tag.")
    recommended_title: str = Field(description="Suggested job title to lead the JD with.")
    recommended_salary_band: str = Field(description="Suggested salary band.")
    recommended_top_skills: List[str] = Field(description="Top skills to include in the JD.")
    hiring_outlook: str = Field(description="One of: Favourable, Competitive, or Hard to fill.")
    hiring_outlook_reason: str = Field(description="One-line reason for the hiring outlook.")
