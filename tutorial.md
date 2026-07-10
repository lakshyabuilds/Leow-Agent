# Leow Agent Tutorial: Mastering Autonomous Legal Intelligence

Welcome to the Leow Agent tutorial. This guide will walk you through setting up and mastering both the **Web Dashboard Agent** and the **Terminal CLI Agent**. 

Whether you are a solo practitioner preparing for a deposition or a corporate legal engineer building an automated pipeline, this guide will show you how to leverage the Leow Agent to instantly improve your firm's capabilities.

```mermaid
graph LR
    A[Legal Data] --> B{Choose Agent Interface}
    
    B -->|Web Dashboard| C[Visual Analysis]
    C --> D[Graph Interaction]
    C --> E[Drag-and-Drop Ingest]
    
    B -->|Terminal CLI| F[Automation Pipeline]
    F --> G[Batch Ingestion]
    F --> H[Headless Querying]
```

---

## Part 1: The Web Dashboard Agent (For Attorneys)

The Web Dashboard is a premium, glassmorphism UI designed for visual thinkers. It allows you to drag-and-drop documents, view the dynamic graph, and chat with the AI.

### Step 1: Launch the Server
In your terminal, run:
```bash
python backend/agent.py serve --port 8000 --host 127.0.0.1
```
Open your browser and navigate to `http://127.0.0.1:8000`.

### Step 2: Configure BYOK (Bring Your Own Key)
To guarantee strict data privacy, Leow Agent does not use a centralized server for AI processing.
1. Click the **API Configuration** button (🔑 icon) in the top right.
2. Enter your NVIDIA NIM API Key (which grants access to GLM 5.2).
3. Click Save. This key remains securely in your local environment.

### Step 3: Create a Dedicated Case Workspace
**Crucial Concept**: Leow Agent strictly isolates data. If you mix "Acme M&A" contracts with "Smith Divorce" files, the AI will hallucinate connections.
1. Click the `+` button in the top navigation bar.
2. Name your case (e.g., `Acme_Merger_2026`).
3. Click **Create Case**. The dashboard will instantly switch to this isolated database.

### Step 4: Ingest Documents
1. Drag and drop your PDFs or text files into the **Upload Zone**.
2. *What happens behind the scenes?* The Leow Agent reads the text, chunks it, and uses GLM 5.2 to extract entities (Organizations, People) and relationships (Obligations, Claims).
3. Watch the graph dynamically build itself in real-time!

### Step 5: Querying the Graph
Use the chat panel on the right to interrogate the case.
*   **Example 1**: "Who is financially liable if the non-compete is breached?"
*   **Example 2**: "Generate a chronological timeline of all claims made by John Doe."

The Leow Agent will answer using *only* the data in the graph, providing strict, hallucination-free legal citations.

---

## Part 2: The Terminal CLI Agent (For Legal Engineers)

For automation, CI/CD pipelines, or massive batch processing, the CLI is unmatched.

### Global Command Structure
The Leow CLI uses the `-p` or `--project` flag to ensure you never corrupt the wrong case file.

### Step 1: Manage Cases
List all active databases in your local directory:
```bash
python backend/agent.py project list
```
Create a new isolated case:
```bash
python backend/agent.py project create "Smith_Litigation"
```

### Step 2: Batch Ingestion
You can write a simple bash script to loop through a directory of 5,000 discovery documents and feed them to Leow Agent:
```bash
python backend/agent.py -p "Smith_Litigation" ingest data/discovery/doc_001.pdf
```
*Note: Because of our non-blocking asynchronous architecture, you can run multiple ingestion commands in parallel terminals.*

### Step 3: Headless Querying
Extract insights directly into your terminal or pipe them to a file:
```bash
python backend/agent.py -p "Smith_Litigation" query "Summarize all confidentiality clauses" > confidentiality_report.md
```

---

## How Legal Firms Improve with Leow Agent

1. **Zero-Leakage Compliance**: Because of the BYOK and local-file architecture, firms can finally use cutting-edge LLMs without violating strict corporate non-disclosure agreements (NDAs) that prohibit uploading files to public SaaS clouds.
2. **Billable Hour Multiplier**: A paralegal would take 40 hours to cross-reference names across 1,000 pages of discovery. Leow Agent compiles the network graph in minutes, allowing the paralegal to immediately begin drafting motions instead of merely reading.
3. **Courtroom Visuals**: The `Vis-Network` physics graph is so visually clean (thanks to our editorial styling) that attorneys can export the canvas and use it directly as a demonstrative exhibit for a judge or jury to explain complex corporate shell-structures.
