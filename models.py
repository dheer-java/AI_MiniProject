"""Pydantic data models for the Risk Analysis AI Agent."""
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field

class SeverityLevel(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"

class LikelihoodLevel(str, Enum):
    RARE = "Rare"
    UNLIKELY = "Unlikely"
    POSSIBLE = "Possible"
    LIKELY = "Likely"
    ALMOST_CERTAIN = "Almost Certain"

class RiskCategory(str, Enum):
    FINANCIAL = "Financial"
    OPERATIONAL = "Operational"
    LEGAL = "Legal"
    MARKET = "Market"
    REPUTATIONAL = "Reputational"
    STRATEGIC = "Strategic"
    TECHNOLOGY = "Technology"
    ENVIRONMENTAL = "Environmental"
    HUMAN_RESOURCES = "Human Resources"
    COMPLIANCE = "Compliance"

class RiskFactor(BaseModel):
    """Represents a single identified risk factor."""
    name: str = Field(description="Short name of the risk factor")
    description: str = Field(description="Detailed description of the risk")
    category: RiskCategory = Field(description="Category this risk belongs to")
    severity: SeverityLevel = Field(description="Severity if the risk materializes")
    likelihood: LikelihoodLevel = Field(description="Probability of this risk occurring")
    impact_score: int = Field(ge=1, le=10, description="Impact score from 1 (minimal) to 10 (catastrophic)")
    likelihood_score: int = Field(ge=1, le=10, description="Likelihood score from 1 (very rare) to 10 (near certain)")
    risk_score: float = Field(description="Composite risk score (impact × likelihood / 10)")
    mitigation_strategies: List[str] = Field(description="List of recommended mitigation actions")
    residual_risk: str = Field(description="Description of remaining risk after mitigations are applied")

class OverallRiskLevel(str, Enum):
    MINIMAL = "Minimal"
    LOW = "Low"
    MODERATE = "Moderate"
    HIGH = "High"
    SEVERE = "Severe"
    CRITICAL = "Critical"

class RiskAssessment(BaseModel):
    """Complete structured risk assessment output from the agent."""
    subject: str = Field(description="What or who is being assessed (company, project, scenario)")
    overall_risk_score: float = Field(ge=0, le=10, description="Aggregate risk score from 0 to 10")
    overall_risk_level: OverallRiskLevel = Field(description="Overall qualitative risk level")
    primary_risk_category: RiskCategory = Field(description="The dominant risk category identified")
    risk_factors: List[RiskFactor] = Field(description="All identified risk factors")
    executive_summary: str = Field(description="2-3 sentence executive summary of the risk landscape")
    key_findings: List[str] = Field(description="Top 3-5 bullet-point findings")
    recommended_actions: List[str] = Field(description="Prioritized list of recommended actions")
    risk_appetite_recommendation: str = Field(
        description="Recommendation on risk appetite and tolerance for this scenario"
    )
    assessment_confidence: str = Field(
        description="Confidence level of this assessment (Low/Medium/High) and caveats"
    )

class ConversationContext(BaseModel):
    """Tracks gathered context during the conversation before assessment."""
    subject: Optional[str] = None
    industry: Optional[str] = None
    scale: Optional[str] = None
    geography: Optional[str] = None
    time_horizon: Optional[str] = None
    known_concerns: List[str] = Field(default_factory=list)
    additional_context: Optional[str] = None

    @property
    def is_sufficient(self) -> bool:
        """Check if we have enough context to produce a full assessment."""
        return bool(self.subject and self.industry)
