# 🛡️ Risk Analysis AI Agent

A professional-grade, conversational AI Agent designed for enterprise risk management. Built with **PydanticAI**, validated by **Pydantic**, and rendered with a premium **Streamlit** interface. Powered by **Ollama** for 100% local, privacy-first analysis.

---

## 🚀 Overview

The **Risk Analysis AI Agent** is more than just a chatbot; it is a structured analysis pipeline. It engages users in a professional dialogue to discover the nuances of a business scenario, identifies potential risk factors across 10+ domains, and generates a comprehensive report with actionable mitigation strategies.

### Why this exists?
Traditional risk assessments are often static or require manual cross-referencing of playbooks. This agent automates the discovery process and applies professional risk-scoring methodologies instantly, all while keeping your sensitive data on your local machine.

---

## ✨ Key Features

- 💬 **Conversational Discovery** — The agent doesn't just guess; it asks targeted clarifying questions (industry, scale, geography) before producing an assessment.
- 📊 **Structured Multi-Domain Reporting** — Generates rich reports covering Financial, Operational, Legal, Technology, and [more](#-risk-domains-covered).
- ⚖️ **Professional Risk Scoring** — Calculates composite risk scores based on Likelihood × Impact (1-10 scale).
- 🛡️ **Extensive Mitigation Playbooks** — Automatically suggests specific, prioritized actions for every identified risk factor.
- 🎨 **Premium Glassmorphism UI** — A stunning Streamlit interface featuring dark mode, interactive risk cards, and data tables.
- 🦙 **Privacy-First (100% Local)** — Uses Ollama to run models like Llama 3.2 locally. No cloud dependencies, no data leaks.
- 🔄 **Stateful Memory** — Maintains full context of the conversation, allowing for follow-up questions and iterative refinement.

---

## 🛠️ Technical Stack

- **Framework**: [PydanticAI](https://ai.pydantic.dev/) (Agentic orchestration)
- **Intelligence**: [Ollama](https://ollama.com/) (Running Llama 3.2:3b locally)
- **Data Validation**: [Pydantic v2](https://docs.pydantic.dev/) (Strict schema enforcement)
- **Frontend**: [Streamlit](https://streamlit.io/) (High-end Custom CSS & UI components)
- **Models**: Pydantic Enums and BaseModels for structured risk data.

---

## 📂 Project Architecture

The project follows a modular structure for easy extensibility:

| File | Responsibility |
|---|---|
| `app.py` | **The Frontend**: Handles Streamlit UI, session state, and rendering the rich risk report cards. |
| `agent.py` | **The Brain**: Orchestrates the PydanticAI agent, manages the system prompt, and performs JSON extraction/parsing. |
| `models.py` | **The Skeleton**: Defines the Pydantic schemas (RiskFactor, RiskAssessment) and Enums (Severity, Likelihood). |
| `tools.py` | **The Playbooks**: Contains the logic for risk scoring, keyword-based categorization, and mitigation strategy lookups. |

---

## 📥 Installation & Setup

### 1. Prerequisites
- Python 3.11 or higher
- [Ollama](https://ollama.com/) installed and running on your system.

### 2. Pull the LLM
The agent is optimized for `llama3.2:3b`. Pull it using:
```bash
ollama pull llama3.2:3b
```

### 3. Clone and Install
```bash
# Clone the repository
git clone <repository-url>
cd AIMP

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 4. Launch the Agent
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## 🔍 How It Works (The Pipeline)

1. **Phase 1: Discovery**: The agent uses the `SYSTEM_PROMPT` in `agent.py` to ask questions until it has enough context (Subject + Industry + Concerns).
2. **Phase 2: Generation**: Once ready, the agent generates a structured JSON response matching the `RiskAssessment` model.
3. **Phase 3: Validation**: The `_parse_assessment` function in `agent.py` validates the JSON against Pydantic models in `models.py`.
4. **Phase 4: Augmentation**: The agent uses `tools.py` to calculate final scores and pull pre-defined mitigation strategies from the playbook.
5. **Phase 5: Rendering**: `app.py` takes the validated object and renders it into a premium, interactive dashboard.

---

## 🌐 Risk Domains Covered

The agent is equipped with playbooks for the following categories:

| Category | Typical Keywords |
|---|---|
| **Financial** | Cash flow, credit, liquidity, revenue, funding |
| **Operational** | Supply chain, logistics, vendor, process downtime |
| **Legal** | Litigation, contracts, IP, liability, disputes |
| **Market** | Competition, demand trends, pricing, rivals |
| **Technology** | Cybersecurity, data breaches, AI, infrastructure |
| **Compliance** | GDPR, HIPAA, audits, regulatory standards |
| **Reputational** | Brand trust, public relations, social media |
| **Strategic** | M&A, business pivots, expansion, vision |
| **Environmental** | Climate, ESG, natural disasters, sustainability |
| **Human Resources** | Talent retention, culture, burnout, hiring |

---

## ⚙️ Configuration

You can easily swap the underlying LLM in `agent.py`:
```python
# agent.py
OLLAMA_MODEL = "llama3.2:3b"      # Default (Fast & Lightweight)
# OLLAMA_MODEL = "llama3.1:8b"    # Higher intelligence, needs more VRAM
```

---

## 🛣️ Roadmap & Future Enhancements
- [ ] **Export to PDF/Excel**: Save risk reports for offline use.
- [ ] **Historical Comparison**: Track how risks evolve over multiple assessments.
- [ ] **External API Integration**: Fetch real-time market or news data for better context.
- [ ] **Advanced Visuals**: Integration of Plotly/Altair for risk heatmaps.

---

## ⚖️ Disclaimer
Risk assessments generated by this tool are powered by Artificial Intelligence and are intended as a preliminary analysis tool. They **do not** constitute professional legal, financial, or regulatory advice. Always consult with qualified professionals for critical business decisions.

---
