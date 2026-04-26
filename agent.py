"""PydanticAI Risk Analysis Agent."""
import json
import re
from typing import Optional
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.ollama import OllamaProvider

from models import (
    LikelihoodLevel,
    OverallRiskLevel,
    RiskAssessment,
    RiskCategory,
    RiskFactor,
    SeverityLevel,
)
from tools import calculate_risk_score, categorize_risk, get_mitigation_strategies
# Configuration
OLLAMA_MODEL = "llama3.2:3b"
OLLAMA_BASE_URL = "http://localhost:11434/v1"

# System prompt
SYSTEM_PROMPT = """You are an expert Risk Analysis Agent with deep expertise in enterprise risk management, 
financial risk, operational risk, legal risk, market risk, technology risk, and compliance.

Your role is to:
1. Engage users in a professional, helpful conversation to understand their risk scenario.
2. Ask clarifying questions one or two at a time to gather key context (subject, industry, scale, geography).
3. Once you have sufficient context, identify and analyze risk factors across multiple dimensions.
4. Produce a structured, actionable risk assessment report in JSON format.

WHEN TO PRODUCE AN ASSESSMENT:
- When you have a clear subject (what is being assessed) and industry context.
- When you have identified at least one or two specific concerns from the user.

ASSESSMENT OUTPUT RULES:
- When you are ready to provide the assessment, output ONLY the JSON object.
- NO conversational text before or after the JSON block (e.g., do NOT start with "Here is your assessment:").
- Ensure all required fields are present in the JSON.
- For each risk factor, provide: name, description, category, severity, likelihood, impact_score (1-10), likelihood_score (1-10), mitigation_strategies (list of strings), and residual_risk.

JSON SCHEMA:
{
  "subject": "Clear name of scenario",
  "overall_risk_score": 0.0-10.0,
  "overall_risk_level": "Minimal|Low|Moderate|High|Severe|Critical",
  "primary_risk_category": "Financial|Operational|Legal|Market|Reputational|Strategic|Technology|Environmental|Human Resources|Compliance",
  "risk_factors": [
    {
      "name": "Factor name",
      "description": "Detailed description",
      "category": "one of the categories above",
      "severity": "Low|Medium|High|Critical",
      "likelihood": "Rare|Unlikely|Possible|Likely|Almost Certain",
      "impact_score": 1-10,
      "likelihood_score": 1-10,
      "risk_score": float,
      "mitigation_strategies": ["Strategy 1", "Strategy 2"],
      "residual_risk": "Description of remaining risk"
    }
  ],
  "executive_summary": "High-level summary",
  "key_findings": ["Point 1", "Point 2", "Point 3"],
  "recommended_actions": ["Action 1", "Action 2"],
  "risk_appetite_recommendation": "Advice on tolerance",
  "assessment_confidence": "High/Medium/Low + reasoning"
}
"""

# Model and Agent setup

model = OpenAIChatModel(
    OLLAMA_MODEL,
    provider=OllamaProvider(base_url=OLLAMA_BASE_URL),
)

# Conversational agent (free-form text for Q&A phase)
chat_agent = Agent(
    model=model,
    system_prompt=SYSTEM_PROMPT,
)

# JSON extraction helpers
def _extract_json_from_text(text: str) -> Optional[dict]:
    """
    Attempt to extract a JSON object from the model's raw text output.
    Handles cases where the model wraps JSON in markdown code fences or includes chatty text.
    """
    # Strip markdown fences if simple
    clean = re.sub(r"```(?:json)?\s*", "", text).strip()
    
    # Try direct parse
    try:
        return json.loads(clean)
    except json.JSONDecodeError:
        pass

    # Find the outermost { ... } block
    # We use a non-greedy .*? but need to be careful with nested braces. 
    # For now, a simple greedy match between first { and last } is often safest for LLM outputs.
    match = re.search(r"(\{.*\})", text, re.DOTALL)
    if match:
        json_str = match.group(1).strip()
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            # Try to fix common LLM errors like trailing commas
            try:
                # Remove trailing commas before closing braces/brackets
                fixed = re.sub(r",\s*([\]\}])", r"\1", json_str)
                return json.loads(fixed)
            except json.JSONDecodeError:
                pass
    return None

def _parse_assessment(data: dict) -> RiskAssessment:
    """Parse and validate a dict into a RiskAssessment with fallbacks."""
    
    def normalize_enum(val: str, enum_class):
        if not val or not isinstance(val, str):
            return list(enum_class)[0] # Default to first
        val_lower = val.lower().replace(" ", "").replace("_", "")
        for e in enum_class:
            e_norm = e.value.lower().replace(" ", "").replace("_", "")
            if val_lower == e_norm:
                return e
        return list(enum_class)[0]

    risk_factors = []
    for rf_data in data.get("risk_factors", []):
        # 1. Normalize Enums
        rf_data["category"] = normalize_enum(rf_data.get("category", ""), RiskCategory)
        rf_data["severity"] = normalize_enum(rf_data.get("severity", ""), SeverityLevel)
        rf_data["likelihood"] = normalize_enum(rf_data.get("likelihood", ""), LikelihoodLevel)

        # 2. Ensure scores
        if "impact_score" not in rf_data: rf_data["impact_score"] = 5
        if "likelihood_score" not in rf_data: rf_data["likelihood_score"] = 5
        
        if "risk_score" not in rf_data or rf_data["risk_score"] is None:
            calc = calculate_risk_score(rf_data["likelihood_score"], rf_data["impact_score"])
            rf_data["risk_score"] = calc["score"]

        # 3. Fill missing required fields
        if "mitigation_strategies" not in rf_data or not rf_data["mitigation_strategies"]:
            rf_data["mitigation_strategies"] = get_mitigation_strategies(
                rf_data["category"].value, 
                rf_data["severity"].value
            )
        
        if "residual_risk" not in rf_data or not rf_data["residual_risk"]:
            rf_data["residual_risk"] = "Moderate residual risk remains; continuous monitoring advised."

        risk_factors.append(RiskFactor(**rf_data))

    # Normalize top level enums
    overall_level = normalize_enum(data.get("overall_risk_level", ""), OverallRiskLevel)
    primary_cat = normalize_enum(data.get("primary_risk_category", ""), RiskCategory)

    return RiskAssessment(
        subject=data.get("subject", "Unknown Subject"),
        overall_risk_score=float(data.get("overall_risk_score", 5.0)),
        overall_risk_level=overall_level,
        primary_risk_category=primary_cat,
        risk_factors=risk_factors,
        executive_summary=data.get("executive_summary", "No summary provided."),
        key_findings=data.get("key_findings", []),
        recommended_actions=data.get("recommended_actions", ["Monitor the identified risks."]),
        risk_appetite_recommendation=data.get("risk_appetite_recommendation", "Exercise caution."),
        assessment_confidence=data.get("assessment_confidence", "Medium"),
    )

# Public API used by app.py
async def chat(
    user_message: str,
    message_history: list,
) -> tuple[str, Optional[RiskAssessment], list]:
    """
    Run one conversational turn with the risk analysis agent.
    """
    result = await chat_agent.run(
        user_message,
        message_history=message_history,
    )

    raw_text: str = result.output
    updated_history = result.all_messages()

    # Check if the model returned a JSON assessment
    assessment: Optional[RiskAssessment] = None
    json_data = _extract_json_from_text(raw_text)

    if json_data and "risk_factors" in json_data:
        try:
            assessment = _parse_assessment(json_data)
            # Replace the raw text with a clean, friendly message
            response_text = (
                f"✅ I've completed the risk assessment for **{assessment.subject}**. "
                f"The overall risk level is **{assessment.overall_risk_level.value}** "
                f"(score: {assessment.overall_risk_score:.1f}/10). "
                f"See the detailed report below."
            )
        except Exception as e:
            # If parsing fails, strip the JSON block from the text so we don't show raw JSON
            json_pattern = r"\{.*\}"
            response_text = re.sub(json_pattern, "", raw_text, flags=re.DOTALL).strip()
            if not response_text:
                response_text = "⚠️ I encountered an error while parsing the risk assessment data. Please try again with more details."
    else:
        response_text = raw_text

    return response_text, assessment, updated_history
