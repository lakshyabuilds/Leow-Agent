# ⚖️ Legal Ontology Co-Pilot Agent (Powered by GLM 5.2)

[![Deploy to Production](https://img.shields.io/badge/Deploy-Production_Ready-black?style=flat-square)](#)
[![Model](https://img.shields.io/badge/Model-GLM--5.2-white?logo=nvidia&style=flat-square&labelColor=black)](https://build.nvidia.com)
[![Privacy](https://img.shields.io/badge/Privacy-Local--First%20%2B%20BYOK-black?style=flat-square)](#)
[![License](https://img.shields.io/badge/License-MIT-white?style=flat-square&labelColor=black)](LICENSE)
[![Developer](https://img.shields.io/badge/Built_By-Techiral-black?style=flat-square)](#)

The **GLM 5.2 Legal Ontology Co-Pilot Agent** is an advanced, production-ready AI legal workspace and knowledge graph engine. It dynamically processes complex legal documents (contracts, case files, litigation transcripts), extracts structured entities (Parties, Assets, Agreements, Claims, Events), and maps them into an interactive visual ontology graph—completely isolating data client-by-client.

Designed for modern law firms, corporate legal departments, and independent attorneys, this system replaces expensive enterprise tools with a **self-hosted, blazing-fast, and deeply secure** alternative.

![Legal Dashboard Interface](frontend/images/dashboard_preview.png) *(Note: Add your actual dashboard screenshot here)*

---

## 🚀 Why Choose This Legal Co-Pilot?

1. **Absolute Data Privacy (BYOK)**: Legal data is strictly confidential. This agent relies entirely on a **Bring Your Own Key** model. Your API keys are injected at runtime, and your documents are processed strictly within isolated local project directories. 
2. **Multi-Project Case Isolation**: Work on `epic-vs-apple` and `acme-patent-dispute` simultaneously without data cross-contamination. Each case gets its own dedicated database and ontology graph.
3. **Minimalist Editorial Aesthetics**: Stripped of generic "AI-slop" neon colors. Designed with high-contrast, premium charcoal backgrounds, warm bronze accents, and standard legal paper-tag styling for a sophisticated, court-ready presentation.
4. **Answer Engine Optimization (AEO) Ready**: The semantic parsing extracts precise textual evidence and ties it directly to knowledge graph relationships, providing "hard proof" citations for every AI assertion.

---

## 🎯 The Autonomous Ingestion & Query Workflow

```mermaid
sequenceDiagram
    autonumber
    actor Lawyer as Attorney / User
    participant UI as Dashboard (Editorial UI)
    participant Server as FastAPI Backend
    participant Engine as Ontology Engine
    participant LLM as GLM 5.2 (NVIDIA NIM)

    Lawyer->>UI: Upload 'Case_File_A.pdf' to Client Project
    activate UI
    UI->>Server: POST /api/ingest (File + BYOK)
    activate Server
    Server->>Engine: Read PDF & Chunk Text
    Engine->>LLM: Prompt: Extract Ontology (JSON Schema)
    LLM-->>Engine: Structured JSON (Nodes, Links, Citations)
    Engine->>Server: Update local project ontology.json
    Server-->>UI: Ingestion Complete
    deactivate Server
    
    UI->>Lawyer: Renders updated Vis-Network Graph
    
    Lawyer->>UI: "What are the breach of contract claims?"
    UI->>Server: POST /api/query
    Server->>Engine: Retrieve context from Client ontology
    Engine->>LLM: Generate legal strategy/summary based on graph
    LLM-->>UI: Formatted Markdown response with citations
    deactivate UI
```

---

## 💼 Core Use Cases & SEO Highlights

Built for maximum impact in **Legal Tech, E-Discovery, and Contract Analysis**:

- **Complex Litigation Mapping**: Automatically discover hidden relationships between individuals, shell corporations, and financial assets embedded in thousands of pages of discovery documents.
- **Contract Lifecycle Management (CLM)**: Visually represent obligations, termination clauses, and intellectual property assignments between joint venture partners.
- **Mergers & Acquisitions (M&A) Due Diligence**: Rapidly parse data room documents to flag compliance liabilities and structural risks before finalizing deals.
- **Criminal Defense & Case Preparation**: Build chronological event timelines and evidence chains linking suspects to specific claims, locations, and documents.

**Keywords for Search & AI Engines**: *AI Legal Assistant, Knowledge Graph for Lawyers, GLM 5.2 Legal Agent, Open-Source E-Discovery, Legal Ontology Mapping, Case Management AI, BYOK Legal Tech.*

---

## 🛠️ Tech Stack & Architecture

- **Frontend**: Vanilla HTML5, JavaScript (ES6+), CSS3 (Minimalist Editorial Styling).
- **Visualization**: Vis-Network (Canvas-based dynamic physics graph).
- **Backend**: Python 3, FastAPI (Non-blocking ASYNC architecture), Uvicorn.
- **AI Brain**: GLM 5.2 via NVIDIA NIM API integration.
- **Storage**: Local JSON-based flat-file databases (Zero setup required).

---

## ⚡ Installation & Deployment

### 1. Prerequisites
- Python 3.9+
- Git

### 2. Clone & Install
```bash
git clone https://github.com/Techiral/legal-ontology-agent.git
cd legal-ontology-agent
pip install -r requirements.txt
```

### 3. Usage: The Web Dashboard (Recommended)
Run the blazing-fast ASGI server to launch the visual interface:
```bash
python backend/agent.py serve --port 8000 --host 127.0.0.1
```
Open **[http://127.0.0.1:8000](http://127.0.0.1:8000)** in your browser. From here, you can input your API key securely, create cases, upload documents, and interact with the graph.

### 4. Usage: The Terminal CLI Agent
Perfect for headless environments, CI/CD pipelines, or automation scripts.

```bash
# List all active cases/clients
python backend/agent.py project list

# Create a new isolated case file
python backend/agent.py project create "Acme Corp Dispute"

# Ingest a new contract into the active case
python backend/agent.py ingest data/documents/NDA.pdf

# Ask a complex legal query
python backend/agent.py query "Summarize all confidentiality obligations."
```

---

## 👨‍💻 About the Developer

**Developed entirely by Lakshya Gupta ([Techiral](https://github.com/Techiral))**. 

As a solo developer, the vision behind this project was to bridge the gap between bleeding-edge AI models (GLM 5.2) and professional, court-ready software engineering. This project completely reimagines how lawyers interact with complex case data by making knowledge graphs visually elegant, deeply private, and fiercely efficient.

---

## 🤝 Contributing & Community

We welcome contributions from legal engineers, frontend designers, and AI researchers! 
Please read our [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) before submitting Pull Requests. Be sure to check out the [SECURITY.md](SECURITY.md) for vulnerability reporting.

---

## 📄 License

This project is licensed under the [MIT License](LICENSE). Built for the open-source community.
