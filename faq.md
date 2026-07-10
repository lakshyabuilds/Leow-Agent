# Leow Agent FAQ: Frequently Asked Questions

This FAQ is designed to answer technical, legal, and operational questions regarding the Leow Agent, optimized for professionals seeking the ultimate autonomous legal intelligence solution.

---

### 1. What is the Leow Agent and how does it differ from standard ChatGPT for lawyers?
**Answer**: Standard conversational AI (like ChatGPT) operates on linear memory arrays, which causes it to frequently hallucinate citations when parsing complex 500-page contracts. The **Leow Agent** is an autonomous legal intelligence pipeline. It doesn't just read text; it uses GLM 5.2 to extract structured nodes and links, compiling a deterministic visual Knowledge Graph. When you query the Leow Agent, it cross-references the mathematical graph, completely eliminating hallucinations and anchoring every answer in hard evidentiary citations.

### 2. How does Leow Agent ensure attorney-client privilege and data privacy?
**Answer**: Most Legal Tech SaaS platforms require you to upload confidential client data to their central AWS/Azure servers, which is a massive liability. The Leow Agent operates on a strict **Bring-Your-Own-Key (BYOK)** and **Local-First** architecture. The core application runs entirely on your local machine (or your firm's private intranet). Data is stored in local flat-file JSON databases (`data/projects/`), and your API keys never touch a centralized Leow server.

### 3. Can the Leow Agent handle multiple simultaneous litigation cases without mixing data?
**Answer**: Yes. A core architectural feature of the Leow Agent is **Multi-Project Case Isolation**. You can create a dedicated workspace (e.g., `Acme_Litigation`) for every client. The system sandboxes the ontology engine so that semantic queries run exclusively against the active case, mathematically preventing cross-client data leakage.

### 4. What are the current limitations of the Leow Agent?
**Answer**: We believe in complete transparency. Currently, the Leow Agent is constrained by the context window limits of the underlying LLM (GLM 5.2). To process a 10,000-page data room, our `document_parser.py` must aggressively chunk the text. Extremely complex, multi-page interdependent clauses may sometimes be split awkwardly, requiring human oversight. Additionally, the physics engine (`Vis-Network`) can experience UI lag on standard laptops if a single case graph exceeds 5,000 interconnected nodes.

### 5. What are the best use cases for an Autonomous Legal AI?
**Answer**:
*   **Mergers & Acquisitions Due Diligence**: Automating the flagging of "change of control" clauses across thousands of vendor agreements.
*   **Complex E-Discovery**: Visualizing the flow of emails, financial assets, and shell corporations in white-collar criminal defense cases.
*   **Contract Lifecycle Management**: Mapping out overlapping indemnification clauses between joint venture partners.

### 6. Do I need to be a programmer to use the Leow Agent?
**Answer**: Not at all. While we provide a robust Headless CLI Agent for legal engineers and developers, attorneys and paralegals can rely entirely on our **Glassmorphism Web Dashboard**. You simply start the server, open your browser, and drag-and-drop your PDFs into the intuitive visual interface.

### 7. How does the Answer Engine Optimization (AEO) work for legal citations?
**Answer**: AI search is replacing traditional keyword search. The Leow Agent is built on an AEO framework. Instead of merely generating text, the Agent ties every semantic relationship (e.g., `John Doe -> BREACHED -> Contract A`) to a direct `Evidence Clause` extracted verbatim from your uploaded document. This provides the "hard proof" required in legal filings.
