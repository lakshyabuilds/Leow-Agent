# Contributing to the Leow Agent

Thank you for your interest in contributing to the **Leow Agent**. We are building a fundamentally new way for legal professionals to interact with complex data. 

Because the Leow Agent sits at the precise intersection of cutting-edge Artificial Intelligence (GLM 5.2), high-performance Full-Stack Web Development, and complex Legal Theory, we need contributors from a wide variety of disciplines. 

This document outlines exactly *how* you can contribute based on your role, what we need, and the **tangible, realistic wins** you will get out of your contribution.

---

## 🧠 For AI / NLP Engineers

**The Problem**: Legal documents are notoriously dense. While GLM 5.2 is incredibly smart, strict JSON schema adherence and relation extraction across a 500-page document require masterful prompt engineering and context window chunking.

**What You Can Contribute**:
*   **Chunking Algorithms**: Improve our text-chunking logic in `document_parser.py` to prevent splitting sentences halfway through crucial liability clauses.
*   **Prompt Engineering**: Refine the system prompt in `ontology_engine.py` to extract more nuanced relationships (e.g., distinguishing between `FINANCIALLY_LIABLE_FOR` and `LEGALLY_REPRESENTS`).
*   **Vector Integration**: Build an optional FAISS or ChromaDB integration for hybrid RAG (Retrieval-Augmented Generation) alongside the graph database.

**The Win for You**:
*   **Resume Leverage**: Demonstrating the ability to force an LLM to output deterministic, strict JSON structures for enterprise (Legal) use-cases is one of the most highly sought-after skills in AI engineering today. 
*   **Architecture Proof**: You will have public code proving you know how to build *Agentic Pipelines* rather than just basic chat wrappers.

---

## ⚖️ For Legal Professionals (Attorneys, Paralegals, Law Students)

**The Problem**: Engineers don't know the law. If our AI categorizes a "Force Majeure" event as a standard "Breach of Contract," the graph becomes legally inaccurate and useless in court.

**What You Can Contribute**:
*   **Ontology Design**: Help us expand the `types` of nodes and links we support. Should we add `Statute`, `Precedent`, or `Jurisdiction` nodes? Tell us in the GitHub Issues.
*   **Testing and Validation**: Upload redacted, anonymized (or public domain) case files and test the query engine. Submit issues when the Leow Agent hallucinates or misinterprets a legal doctrine.
*   **Workflow Design**: Write feature requests explaining *how* you would use this in a deposition. We build the features you design.

**The Win for You**:
*   **Legal-Tech Authority**: The legal industry is aggressively moving towards AI. Being a named contributor to a high-profile open-source Legal AI project instantly positions you as a forward-thinking, tech-literate attorney—a massive differentiator for partner-track reviews or lateral firm moves.
*   **Tailored Tools**: By guiding our development, you ensure the final product perfectly fits *your* daily workflow.

---

## 💻 For Frontend / UI Developers

**The Problem**: We are fighting the generic "AI-slop" aesthetic. We want the Leow Agent to feel like a high-end, $10,000/month enterprise tool (think Bloomberg Terminal meets modern Apple UI). 

**What You Can Contribute**:
*   **Graph Physics**: Tweak the `Vis-Network` settings in `app.js` to handle 10,000+ node graphs without frame drops. Implement web workers if necessary.
*   **Glassmorphism Polish**: Enhance the CSS (`index.css`). Add subtle loading skeletons, smoother transitions, and responsive mobile layouts for attorneys checking cases on an iPad.
*   **Data Export**: Build UI features to export the canvas graph as a high-res PNG or PDF for trial exhibits.

**The Win for You**:
*   **Portfolio Centerpiece**: A complex, physics-based, data-visualization dashboard is the ultimate portfolio piece. It proves you can handle state management, canvas rendering, and premium UX design far beyond standard CRUD apps.

---

## Standard Pull Request Process

```mermaid
graph TD
    A[Fork Repository] --> B[Branch: feat/your-feature]
    B --> C[Write Code & Tests]
    C --> D[Update Documentation]
    D --> E[Submit Pull Request]
    E --> F[Code Review within 48h]
    F -->|Approved| G[Merge into Main]
    F -->|Changes Needed| C
```

1.  **Fork & Branch**: Fork the repository and create a branch (`feat/your-feature-name` or `fix/your-fix`).
2.  **Code Standards**: Ensure your Python follows PEP 8 and JavaScript is modern ES6+.
3.  **Document**: If you add a feature, update the `README.md` and `tutorial.md` accordingly.
4.  **Submit PR**: Open a Pull Request and clearly explain *what* problem it solves and *how* to test it.

We review all PRs within 48 hours. Welcome to the team!

## Development Setup
```bash
git clone https://github.com/lakshyabuilds/Leow-Agent.git
cd Leow-Agent
pip install -r requirements.txt
python backend/agent.py serve
```
