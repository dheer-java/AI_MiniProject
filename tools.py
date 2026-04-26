"""Agent tools for the Risk Analysis AI Agent."""
from typing import Literal
from models import LikelihoodLevel, RiskCategory, SeverityLevel

# Risk scoring
def calculate_risk_score(likelihood_score: int, impact_score: int) -> dict:
    """
    Calculate a composite risk score and assign a qualitative label.

    Args:
        likelihood_score: 1–10 (1 = very rare, 10 = near certain)
        impact_score:     1–10 (1 = minimal, 10 = catastrophic)

    Returns:
        dict with 'score' (float), 'label' (str), and 'color' (str for UI)
    """
    score = round((likelihood_score * impact_score) / 10, 2)

    if score <= 2:
        label, color = "Minimal", "#22c55e"
    elif score <= 4:
        label, color = "Low", "#84cc16"
    elif score <= 6:
        label, color = "Moderate", "#f59e0b"
    elif score <= 8:
        label, color = "High", "#f97316"
    else:
        label, color = "Critical", "#ef4444"

    return {"score": score, "label": label, "color": color}

# Risk categorization keywords
_CATEGORY_KEYWORDS: dict[RiskCategory, list[str]] = {
    RiskCategory.FINANCIAL: [
        "cash flow", "debt", "revenue", "profit", "loss", "credit", "investment",
        "funding", "liquidity", "currency", "forex", "bankruptcy", "capital",
    ],
    RiskCategory.OPERATIONAL: [
        "process", "supply chain", "vendor", "operations", "logistics", "efficiency",
        "downtime", "outage", "maintenance", "workflow", "capacity",
    ],
    RiskCategory.LEGAL: [
        "lawsuit", "litigation", "contract", "liability", "intellectual property",
        "patent", "dispute", "regulation", "regulatory", "penalty", "fine",
    ],
    RiskCategory.MARKET: [
        "competition", "market share", "demand", "pricing", "consumer", "trends",
        "disruption", "competitor", "saturation", "growth", "market",
    ],
    RiskCategory.REPUTATIONAL: [
        "brand", "public relations", "scandal", "media", "perception", "trust",
        "customer satisfaction", "social media", "pr", "reputation",
    ],
    RiskCategory.TECHNOLOGY: [
        "cyber", "hack", "data breach", "software", "system", "infrastructure",
        "cloud", "ai", "automation", "it", "security", "network", "privacy",
    ],
    RiskCategory.COMPLIANCE: [
        "gdpr", "hipaa", "pci", "iso", "audit", "compliance", "standard",
        "policy", "rulebook", "governance",
    ],
    RiskCategory.STRATEGIC: [
        "strategy", "vision", "mergers", "acquisitions", "expansion", "pivot",
        "business model", "decision", "leadership", "planning",
    ],
    RiskCategory.ENVIRONMENTAL: [
        "climate", "carbon", "environment", "sustainability", "esg", "emission",
        "natural disaster", "flood", "earthquake", "pollution",
    ],
    RiskCategory.HUMAN_RESOURCES: [
        "talent", "employees", "hiring", "retention", "culture", "burnout",
        "workforce", "team", "management", "hr", "salary", "compensation",
    ],
}


def categorize_risk(description: str) -> dict:
    """
    Categorize a risk based on keyword analysis of its description.

    Returns:
        dict with 'primary_category', 'secondary_categories', and 'confidence'
    """
    desc_lower = description.lower()
    scores: dict[RiskCategory, int] = {}

    for category, keywords in _CATEGORY_KEYWORDS.items():
        hit_count = sum(1 for kw in keywords if kw in desc_lower)
        if hit_count > 0:
            scores[category] = hit_count

    if not scores:
        return {
            "primary_category": RiskCategory.OPERATIONAL,
            "secondary_categories": [],
            "confidence": "Low",
        }

    sorted_cats = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    primary = sorted_cats[0][0]
    secondary = [cat for cat, _ in sorted_cats[1:3]]
    confidence = "High" if sorted_cats[0][1] >= 3 else ("Medium" if sorted_cats[0][1] == 2 else "Low")

    return {
        "primary_category": primary,
        "secondary_categories": secondary,
        "confidence": confidence,
    }

# Mitigation playbooks
_MITIGATIONS: dict[RiskCategory, dict[SeverityLevel, list[str]]] = {
    RiskCategory.FINANCIAL: {
        SeverityLevel.LOW: ["Monitor cash flow monthly", "Maintain a 3-month reserve fund"],
        SeverityLevel.MEDIUM: [
            "Diversify revenue streams",
            "Establish a revolving credit facility",
            "Implement expense controls",
        ],
        SeverityLevel.HIGH: [
            "Engage financial restructuring advisors",
            "Explore emergency bridge financing",
            "Conduct immediate cost-cutting review",
            "Negotiate extended payment terms with creditors",
        ],
        SeverityLevel.CRITICAL: [
            "Initiate bankruptcy protection review",
            "Engage turnaround management firm",
            "Conduct asset sale evaluation",
            "Secure emergency liquidity from existing investors",
        ],
    },
    RiskCategory.TECHNOLOGY: {
        SeverityLevel.LOW: ["Ensure regular software updates", "Enable automatic backups"],
        SeverityLevel.MEDIUM: [
            "Conduct annual penetration testing",
            "Implement MFA across all systems",
            "Deploy endpoint detection and response (EDR)",
        ],
        SeverityLevel.HIGH: [
            "Develop and test an incident response plan",
            "Engage a managed security service provider (MSSP)",
            "Implement zero-trust network architecture",
            "Conduct employee security awareness training",
        ],
        SeverityLevel.CRITICAL: [
            "Immediate third-party security audit",
            "Isolate compromised systems",
            "Engage crisis cybersecurity firm",
            "Notify regulators and affected parties per breach notification laws",
        ],
    },
    RiskCategory.LEGAL: {
        SeverityLevel.LOW: ["Review contracts annually", "Consult legal counsel on key agreements"],
        SeverityLevel.MEDIUM: [
            "Retain experienced legal counsel",
            "Implement contract management software",
            "Conduct IP audit",
        ],
        SeverityLevel.HIGH: [
            "Engage specialized litigation firm",
            "Explore early settlement options",
            "Strengthen indemnification clauses in future contracts",
        ],
        SeverityLevel.CRITICAL: [
            "Immediate crisis legal team engagement",
            "Board-level legal review",
            "Explore D&O insurance claims",
            "Prepare public disclosure strategy",
        ],
    },
    RiskCategory.MARKET: {
        SeverityLevel.LOW: ["Monitor market trends quarterly", "Gather customer feedback regularly"],
        SeverityLevel.MEDIUM: [
            "Diversify customer base",
            "Invest in competitive differentiation",
            "Develop new product/service lines",
        ],
        SeverityLevel.HIGH: [
            "Commission independent market research",
            "Pivot go-to-market strategy",
            "Explore strategic partnerships or M&A",
        ],
        SeverityLevel.CRITICAL: [
            "Initiate full strategic review",
            "Engage strategy consulting firm",
            "Evaluate market exit or consolidation options",
        ],
    },
    RiskCategory.OPERATIONAL: {
        SeverityLevel.LOW: ["Document key processes", "Establish basic KPI monitoring"],
        SeverityLevel.MEDIUM: [
            "Identify and qualify backup suppliers",
            "Implement process automation where possible",
            "Conduct business continuity planning",
        ],
        SeverityLevel.HIGH: [
            "Activate business continuity plan",
            "Diversify critical supply chain",
            "Deploy operational redundancy systems",
        ],
        SeverityLevel.CRITICAL: [
            "Invoke crisis management protocol",
            "Engage operations turnaround specialists",
            "Consider temporary service suspension to prevent cascade failures",
        ],
    },
    RiskCategory.COMPLIANCE: {
        SeverityLevel.LOW: ["Assign a compliance officer", "Conduct annual compliance training"],
        SeverityLevel.MEDIUM: [
            "Implement a compliance management system",
            "Conduct internal audits quarterly",
            "Engage compliance consultants",
        ],
        SeverityLevel.HIGH: [
            "Engage regulatory counsel immediately",
            "Develop remediation roadmap for identified gaps",
            "Increase audit frequency",
        ],
        SeverityLevel.CRITICAL: [
            "Self-report to regulator where required",
            "Engage crisis compliance firm",
            "Implement a board-level compliance committee",
        ],
    },
}

# Default for categories not explicitly mapped
_DEFAULT_MITIGATIONS = {
    SeverityLevel.LOW: ["Monitor the risk regularly", "Document risk in risk register"],
    SeverityLevel.MEDIUM: [
        "Develop a risk mitigation plan",
        "Assign a risk owner",
        "Review quarterly",
    ],
    SeverityLevel.HIGH: [
        "Prioritize immediate mitigation action",
        "Escalate to senior leadership",
        "Engage external experts",
    ],
    SeverityLevel.CRITICAL: [
        "Invoke crisis management protocol immediately",
        "Board-level escalation",
        "Engage specialized crisis management firm",
    ],
}


def get_mitigation_strategies(risk_category: str, severity: str) -> list[str]:
    """
    Return a list of mitigation strategies for a given risk category and severity.

    Args:
        risk_category: One of the RiskCategory enum values (as string)
        severity:      One of the SeverityLevel enum values (as string)

    Returns:
        List of mitigation strategy strings
    """
    try:
        cat = RiskCategory(risk_category)
        sev = SeverityLevel(severity)
    except ValueError:
        return _DEFAULT_MITIGATIONS.get(SeverityLevel.MEDIUM, [])

    category_playbook = _MITIGATIONS.get(cat, {})
    return category_playbook.get(sev, _DEFAULT_MITIGATIONS.get(sev, []))
