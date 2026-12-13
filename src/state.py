from typing import List, Dict, Any, Optional, TypedDict

class HiringRequest(TypedDict):
    role: str
    location: str
    seniority: Optional[str]
    remote_or_onsite: Optional[str]
    currency: Optional[str]

class SearchPlan(TypedDict):
    title_variants: List[str]
    location: str
    max_days_old: int
    target_postings: int

class MarketScoutState(TypedDict):
    # Step 1: Intake
    request: HiringRequest
    raw_input_text: str

    # Step 2: Clarification
    is_clear: bool
    clarifying_questions: List[str]
    clarifying_answers: Optional[str]

    # Step 3: Search & Fetch
    search_plan: SearchPlan
    postings: List[Dict[str, Any]]
    fetch_attempts: int
    search_broadened: bool

    # Step 4 & 5: Analysis & Brief
    analysis_results: Dict[str, Any]
    final_brief_json: Dict[str, Any]
    final_brief_markdown: str

    # Run notes & Metadata
    run_notes: Dict[str, Any]
