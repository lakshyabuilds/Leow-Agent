import os
import sys
import json
import re
import shutil
from openai import OpenAI
from dotenv import load_dotenv

# Load env variables from .env if present
load_dotenv()

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
PROJECTS_DIR = os.path.join(DATA_DIR, 'projects')
ACTIVE_PROJECT_FILE = os.path.join(DATA_DIR, 'active_project.json')

# Ensure core directories exist
os.makedirs(PROJECTS_DIR, exist_ok=True)

def migrate_old_data():
    """Migrates old single-project database files to the new multi-project structure."""
    old_ontology_file = os.path.join(DATA_DIR, 'ontology.json')
    old_docs_dir = os.path.join(DATA_DIR, 'documents')
    
    default_project_dir = os.path.join(PROJECTS_DIR, 'default')
    default_ontology_file = os.path.join(default_project_dir, 'ontology.json')
    default_docs_dir = os.path.join(default_project_dir, 'documents')
    
    # Create default project structure if we are migrating or if nothing exists
    os.makedirs(default_docs_dir, exist_ok=True)
    
    # Migrate ontology.json
    if os.path.exists(old_ontology_file) and not os.path.exists(default_ontology_file):
        try:
            shutil.move(old_ontology_file, default_ontology_file)
            print("[INFO] Migrated legacy ontology.json to projects/default/")
        except Exception as e:
            print(f"[WARNING] Failed to migrate legacy ontology: {e}")
            
    # Migrate raw documents
    if os.path.exists(old_docs_dir) and os.path.isdir(old_docs_dir):
        for f in os.listdir(old_docs_dir):
            src_path = os.path.join(old_docs_dir, f)
            dest_path = os.path.join(default_docs_dir, f)
            if os.path.isfile(src_path) and not os.path.exists(dest_path):
                try:
                    shutil.move(src_path, dest_path)
                    print(f"[INFO] Migrated legacy document {f} to projects/default/documents/")
                except Exception as e:
                    print(f"[WARNING] Failed to migrate legacy doc {f}: {e}")
                    
        # Remove old docs dir if empty
        try:
            if not os.listdir(old_docs_dir):
                os.rmdir(old_docs_dir)
        except Exception:
            pass

# Perform migration instantly on module load
migrate_old_data()

def get_active_project():
    """Reads the active project ID from a config file, defaulting to 'default'."""
    if os.path.exists(ACTIVE_PROJECT_FILE):
        try:
            with open(ACTIVE_PROJECT_FILE, 'r', encoding='utf-8') as f:
                config = json.load(f)
                return config.get('active', 'default')
        except Exception:
            pass
    return 'default'

def set_active_project(project_name):
    """Saves the active project ID to the config file, creating the project if missing."""
    project_name = sanitize_project_name(project_name)
    create_project(project_name)
    
    with open(ACTIVE_PROJECT_FILE, 'w', encoding='utf-8') as f:
        json.dump({'active': project_name}, f, indent=2)
    return project_name

def sanitize_project_name(name):
    """Sanitizes a project name for use in filesystems."""
    name = name.strip().lower()
    name = re.sub(r'[^a-z0-9_\-]', '-', name)
    name = re.sub(r'\-+', '-', name)
    return name.strip('-') or 'default'

def create_project(project_name):
    """Creates directory structures for a new case/client project."""
    project_name = sanitize_project_name(project_name)
    project_path = os.path.join(PROJECTS_DIR, project_name)
    docs_path = os.path.join(project_path, 'documents')
    
    os.makedirs(docs_path, exist_ok=True)
    
    ontology_file = os.path.join(project_path, 'ontology.json')
    if not os.path.exists(ontology_file):
        with open(ontology_file, 'w', encoding='utf-8') as f:
            json.dump({"nodes": [], "links": [], "documents": {}}, f, indent=2)
            
    return project_name

def list_projects():
    """Scans projects directory and returns names of all available projects."""
    projects = []
    if os.path.exists(PROJECTS_DIR):
        for name in os.listdir(PROJECTS_DIR):
            p_path = os.path.join(PROJECTS_DIR, name)
            if os.path.isdir(p_path):
                # Check for existence of ontology
                projects.append(name)
    if 'default' not in projects:
        create_project('default')
        projects.append('default')
    return sorted(projects)

def get_project_ontology_file(project_name=None):
    if not project_name:
        project_name = get_active_project()
    return os.path.join(PROJECTS_DIR, project_name, 'ontology.json')

def get_project_docs_dir(project_name=None):
    if not project_name:
        project_name = get_active_project()
    return os.path.join(PROJECTS_DIR, project_name, 'documents')

def get_api_key(prompt_if_missing=True):
    """Gets the NVIDIA API key from the env or prompts the user (BYOK)."""
    api_key = os.environ.get("NVIDIA_API_KEY")
    if not api_key:
        if not prompt_if_missing or not sys.stdin.isatty():
            raise ValueError("NVIDIA NIM API Key is missing. Please set it in the .env file or save it via the dashboard configuration.")
        print("\n" + "="*60)
        print(" NVIDIA NIM API KEY NOT FOUND")
        print("="*60)
        print("To use the GLM 5.2 Legal Ontology Agent, you need an NVIDIA NIM API key.")
        print("Get one for free at: https://build.nvidia.com")
        api_key = input("Enter your NVIDIA API Key: ").strip()
        if api_key:
            env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
            lines = []
            if os.path.exists(env_path):
                with open(env_path, 'r') as f:
                    lines = f.readlines()
            
            key_exists = False
            for i, line in enumerate(lines):
                if line.startswith("NVIDIA_API_KEY="):
                    lines[i] = f"NVIDIA_API_KEY={api_key}\n"
                    key_exists = True
                    break
            if not key_exists:
                lines.append(f"\nNVIDIA_API_KEY={api_key}\n")
            
            with open(env_path, 'w') as f:
                f.writelines(lines)
            
            os.environ["NVIDIA_API_KEY"] = api_key
            print("API Key saved to .env file.")
        else:
            raise ValueError("NVIDIA NIM API Key is required to run the agent.")
    return api_key

def get_openai_client(api_key=None):
    if not api_key:
        api_key = get_api_key(prompt_if_missing=False)
    base_url = os.environ.get("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
    return OpenAI(api_key=api_key, base_url=base_url)

def load_ontology(project_name=None):
    filename = get_project_ontology_file(project_name)
    if os.path.exists(filename):
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return {"nodes": [], "links": [], "documents": {}}

def save_ontology(data, project_name=None):
    filename = get_project_ontology_file(project_name)
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def build_extraction_prompt(doc_name, doc_text):
    return f"""You are a Cold, Precision Legal Graph Compiler. Your task is to analyze the following legal document (contract, corporate filing, correspondence, etc.) and compile a clean, structured, and highly factual ontology.

Document Source: {doc_name}

=== DOCUMENT TEXT START ===
{doc_text}
=== DOCUMENT TEXT END ===

Instructions:
1. Extract ALL critical entities of the following types:
   - "Person": Key individuals (e.g., clients, opposition parties, legal counsel, witnesses, officers, shareholders).
   - "Organization": Corporations, LLCs, law firms, courts, regulatory bodies.
   - "Agreement": Contracts, leases, NDAs, settlements, amendments.
   - "Asset": Real property, patents, shares, bank accounts, intellectual property.
   - "Claim": Lawsuits, obligations, legal disputes, opposition assertions.
   - "Event": Dates of signing, expirations, filings, occurrences of breach.

2. Extract ALL key relationships/connections between these entities. Valid relationship types include:
   - "signatory_of": A person or company signing an agreement.
   - "partner_to": Entities in a contract/partnership.
   - "employee_of" / "officer_of": Employment or leadership roles.
   - "subsidiary_of" / "parent_of": Corporate structural hierarchy.
   - "counsel_for": Legal representation.
   - "claims_against" / "disputes": Disputes, claims, or lawsuits.
   - "owns" / "controls": Asset ownership or control.
   - "obligation_to": Contractual duties or payments.
   - "modified_by": Agreement amendments.
   - "scheduled_at": Link an Event/Date to an Agreement or Claim.

3. Output rules for factual consistency and to AVOID AI-slop:
   - NEVER use filler, preambles, introductions, or conversational text.
   - EVERY node must have a distinct, normalized name (e.g., "Acme Corporation" rather than "the company" or "Acme").
   - EVERY link/relationship MUST have an "evidence" field quoting the exact text from the document. If there is no quote, do not extract it.
   - Assign a "confidence" rating (0.0 to 1.0) based on how explicit the relationship is.
   - Extract a brief, strictly factual "summary" of the document.

Output format MUST be a single, valid JSON object containing exactly the fields: "summary", "nodes", and "links". Do not wrap the JSON in Markdown formatting (e.g., do not use ```json ... ```). Output raw JSON.

JSON Schema:
{{
  "summary": "Brief 1-2 sentence strictly factual summary of the document.",
  "nodes": [
    {{
      "name": "Normalized Entity Name",
      "type": "Person | Organization | Agreement | Asset | Claim | Event",
      "details": "Factual description of who/what they are in this document context."
    }}
  ],
  "links": [
    {{
      "source": "Normalized Entity Name (matches exactly one of the node names)",
      "target": "Normalized Entity Name (matches exactly one of the node names)",
      "type": "relationship_type",
      "evidence": "Exact direct quote from document text showing this connection.",
      "confidence": 0.95
    }}
  ]
}}
"""

def extract_ontology_from_doc(doc_name, doc_text, api_key=None):
    client = get_openai_client(api_key)
    prompt = build_extraction_prompt(doc_name, doc_text)
    
    response = client.chat.completions.create(
        model="z-ai/glm-5.2",
        messages=[
            {"role": "system", "content": "You are a specialized legal ontology compiler that extracts strict structured data. You output ONLY valid JSON matching the requested schema and nothing else."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.1,
        max_tokens=16384,
        seed=42
    )
    
    content = response.choices[0].message.content.strip()
    
    if content.startswith("```"):
        content = re.sub(r"^```[a-zA-Z]*\n", "", content)
        content = re.sub(r"\n```$", "", content)
        content = content.strip()
        
    try:
        extracted = json.loads(content)
        return extracted
    except json.JSONDecodeError as e:
        print(f"Failed to parse JSON output from GLM 5.2: {e}")
        print("Raw Content:")
        print(content)
        json_match = re.search(r"\{.*\}", content, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(0))
            except Exception:
                pass
        raise ValueError("Could not obtain valid JSON structure from the model.")

def merge_ontology(existing, new_data, doc_name):
    existing_nodes = {n['name'].lower(): n for n in existing['nodes']}
    
    for node in existing['nodes']:
        if 'documents' not in node:
            node['documents'] = []
            
    for node in new_data.get('nodes', []):
        name = node['name']
        name_lower = name.lower()
        node_type = node['type']
        details = node.get('details', '')
        
        if name_lower in existing_nodes:
            existing_node = existing_nodes[name_lower]
            if len(name) > len(existing_node['name']):
                existing_node['name'] = name
            
            if details and details not in existing_node.get('details', ''):
                existing_node['details'] = (existing_node.get('details', '') + " | " + details).strip(" | ")
                
            if doc_name not in existing_node['documents']:
                existing_node['documents'].append(doc_name)
        else:
            new_node = {
                "id": f"entity_{len(existing['nodes']) + 1}",
                "name": name,
                "type": node_type,
                "details": details,
                "documents": [doc_name]
            }
            existing['nodes'].append(new_node)
            existing_nodes[name_lower] = new_node

    name_to_id = {n['name'].lower(): n['id'] for n in existing['nodes']}
    
    for link in new_data.get('links', []):
        src_name = link['source']
        tgt_name = link['target']
        
        src_id = name_to_id.get(src_name.lower())
        tgt_id = name_to_id.get(tgt_name.lower())
        
        if not src_id or not tgt_id:
            continue
            
        link_type = link['type']
        evidence = link.get('evidence', '')
        confidence = link.get('confidence', 1.0)
        
        exists = False
        for existing_link in existing['links']:
            if (existing_link['source'] == src_id and 
                existing_link['target'] == tgt_id and 
                existing_link['type'] == link_type):
                if doc_name not in existing_link['documents']:
                    existing_link['documents'].append(doc_name)
                if evidence and evidence not in existing_link['evidence']:
                    existing_link['evidence'] = existing_link['evidence'] + " \n[Also: " + evidence + "]"
                existing_link['confidence'] = max(existing_link['confidence'], confidence)
                exists = True
                break
                
        if not exists:
            existing['links'].append({
                "source": src_id,
                "target": tgt_id,
                "type": link_type,
                "evidence": evidence,
                "confidence": confidence,
                "documents": [doc_name]
            })
            
    existing['documents'][doc_name] = {
        "title": doc_name,
        "summary": new_data.get('summary', 'No summary available.'),
        "ingested_at": doc_name
    }
    
    return existing

def process_and_ingest(file_path, api_key=None, project_name=None):
    from backend.document_parser import parse_document
    doc_name = os.path.basename(file_path)
    
    print(f"[{project_name or 'default'}] Parsing document: {doc_name}...")
    doc_text = parse_document(file_path)
    
    print(f"[{project_name or 'default'}] Calling GLM 5.2 to compile ontology from {doc_name}...")
    extracted_data = extract_ontology_from_doc(doc_name, doc_text, api_key)
    
    ontology = load_ontology(project_name)
    updated_ontology = merge_ontology(ontology, extracted_data, doc_name)
    save_ontology(updated_ontology, project_name)
    
    print(f"[{project_name or 'default'}] Successfully integrated {doc_name} into Case Ontology.")
    return len(extracted_data.get('nodes', [])), len(extracted_data.get('links', []))

def run_co_pilot_query(user_query, api_key=None, project_name=None):
    client = get_openai_client(api_key)
    ontology = load_ontology(project_name)
    
    nodes_str = json.dumps([{"name": n['name'], "type": n['type'], "details": n.get('details',''), "id": n['id']} for n in ontology['nodes']], indent=1)
    
    id_to_name = {n['id']: n['name'] for n in ontology['nodes']}
    readable_links = []
    for link in ontology['links']:
        src_name = id_to_name.get(link['source'], link['source'])
        tgt_name = id_to_name.get(link['target'], link['target'])
        readable_links.append({
            "source": src_name,
            "target": tgt_name,
            "type": link['type'],
            "evidence": link.get('evidence', ''),
            "confidence": link.get('confidence', 1.0),
            "documents": link.get('documents', [])
        })
    links_str = json.dumps(readable_links, indent=1)
    
    system_prompt = """You are the Senior Legal Analytics Engine. Your function is to verify opposition claims, analyze client corporate structures, inspect obligations, and assist legal counsel with absolute precision.
    
CRITICAL OPERATIONAL CONSTRAINTS:
1. No Conversational Filler: Do not write "Sure, I can help with that," "Here is your analysis," "I hope this helps," "As an AI, I am..." or similar chatbot-isms.
2. Fact-Based Verification: Every statement you make must be supported directly by the provided knowledge graph and documents.
3. Strict Structure: Format your analysis into the following distinct sections:
   - **CLAIM VERIFICATION**: (Analyze if the claim is corroborated, refuted, or unsupported. Compare opposition claims directly with evidence).
   - **FACTUAL EVIDENCE & CITATIONS**: (List the exact relationships, contracts, dates, and direct text quotes backing your conclusion).
   - **ONTOLOGICAL PATHWAY**: (Map the path between entities. E.g., client -> owns company X -> signatory of contract Y -> disputes with opponent Z).
   - **LEGAL OPPORTUNITY & RECOMMENDATION**: (List actionable strategy items for the lawyer based on loopholes, contract clauses, or verified relationships).
4. No Speculation: If the graph doesn't contain a link or evidence, state clearly that it is "UNVERIFIED IN RECORD" - do not make up facts.
"""
    
    user_prompt = f"""KNOWLEDGE GRAPH (PROJECT: {project_name or 'default'}):
=== ENTITIES (NODES) ===
{nodes_str}

=== RELATIONSHIPS (EDGES) ===
{links_str}

=== INGESTED DOCUMENTS ===
{json.dumps(list(ontology['documents'].keys()))}

LAWYER CO-PILOT INQUIRY:
"{user_query}"

Provide your professional, cold, and evidence-driven analysis:
"""
    
    response = client.chat.completions.create(
        model="z-ai/glm-5.2",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.1,
        max_tokens=8192,
        seed=42
    )
    
    return response.choices[0].message.content.strip()
