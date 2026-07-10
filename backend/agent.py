import os
import sys
import argparse
import uvicorn

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.ontology_engine import (
    get_api_key,
    process_and_ingest,
    run_co_pilot_query,
    load_ontology,
    list_projects,
    create_project,
    get_active_project,
    set_active_project
)

def print_banner(project=None):
    proj_display = f"ACTIVE CASE: {project.upper() if project else 'DEFAULT'}"
    banner = f"""
======================================================================
           LEOW AGENT: Autonomous Legal Intelligence (GLM 5.2)
           {proj_display}
======================================================================
"""
    print(banner)

def init_cmd():
    print("Initializing API configuration...")
    try:
        key = get_api_key(prompt_if_missing=True)
        if key:
            print("[SUCCESS] NVIDIA API Key configured successfully.")
    except Exception as e:
        print(f"[ERROR] Failed to initialize: {e}")

def ingest_cmd(path, project):
    if not os.path.exists(path):
        print(f"[ERROR] Path does not exist: {path}")
        return

    try:
        api_key = get_api_key(prompt_if_missing=True)
    except ValueError as e:
        print(f"[ERROR] {e}")
        return

    files_to_process = []
    if os.path.isfile(path):
        files_to_process.append(path)
    elif os.path.isdir(path):
        for root, _, files in os.walk(path):
            for file in files:
                ext = os.path.splitext(file.lower())[1]
                if ext in ['.pdf', '.docx', '.txt', '.md']:
                    files_to_process.append(os.path.join(root, file))
                    
    if not files_to_process:
        print("[WARNING] No support files (.pdf, .docx, .txt, .md) found at target path.")
        return
        
    print(f"[{project}] Found {len(files_to_process)} document(s) to ingest.")
    success_count = 0
    for file_path in files_to_process:
        try:
            print(f"\n[{project}] Processing: {os.path.basename(file_path)}")
            # Copy to project's raw documents folder before ingesting
            from backend.ontology_engine import get_project_docs_dir
            proj_docs_dir = get_project_docs_dir(project)
            dest_path = os.path.join(proj_docs_dir, os.path.basename(file_path))
            
            # Copy if not already inside the project's documents folder
            if os.path.abspath(file_path) != os.path.abspath(dest_path):
                import shutil
                shutil.copy2(file_path, dest_path)
                file_path = dest_path

            nodes, links = process_and_ingest(file_path, api_key, project)
            print(f"[SUCCESS] Extracted {nodes} entities and {links} relationships.")
            success_count += 1
        except Exception as e:
            print(f"[ERROR] Ingestion failed for {os.path.basename(file_path)}: {e}")
            
    print(f"\nFinished: Successfully ingested {success_count}/{len(files_to_process)} documents.")

def query_cmd(project, user_query=None):
    try:
        api_key = get_api_key(prompt_if_missing=True)
    except ValueError as e:
        print(f"[ERROR] {e}")
        return

    if user_query:
        print(f"[{project}] Querying GLM 5.2 Legal Brain Map for: '{user_query}'...")
        try:
            answer = run_co_pilot_query(user_query, api_key, project)
            print("\n" + "="*80)
            print(f" GLM 5.2 LEGAL COPILOT RESPONSE - CASE: {project.upper()}")
            print("="*80)
            print(answer)
            print("="*80 + "\n")
        except Exception as e:
            print(f"[ERROR] Query failed: {e}")
    else:
        print(f"\nStarting Interactive Copilot Session for Case: '{project}' with GLM 5.2. Type 'exit' to end.\n")
        while True:
            try:
                query_text = input(f"{project}-copilot> ").strip()
                if not query_text:
                    continue
                if query_text.lower() in ['exit', 'quit']:
                    break
                
                print("Thinking...")
                answer = run_co_pilot_query(query_text, api_key, project)
                print("\n" + "-"*80)
                print(answer)
                print("-"*80 + "\n")
            except KeyboardInterrupt:
                print("\nSession ended.")
                break
            except Exception as e:
                print(f"[ERROR] Query failed: {e}")

def stats_cmd(project):
    ontology = load_ontology(project)
    nodes = ontology.get("nodes", [])
    links = ontology.get("links", [])
    docs = ontology.get("documents", {})
    
    print("\n" + "="*50)
    print(f" CASE STATISTICS - '{project.upper()}'")
    print("="*50)
    print(f"Ingested Documents : {len(docs)}")
    print(f"Extracted Entities : {len(nodes)}")
    print(f"Relationships      : {len(links)}")
    print("="*50)
    
    if docs:
        print("\nIngested Files:")
        for doc_name, info in docs.items():
            print(f" - {doc_name}")
            
    if nodes:
        print("\nEntity Categories Count:")
        categories = {}
        for n in nodes:
            categories[n['type']] = categories.get(n['type'], 0) + 1
        for cat, cnt in categories.items():
            print(f" - {cat}: {cnt}")
    print("="*50 + "\n")

def project_cmd(action, name=None):
    if action == "list":
        projects = list_projects()
        active = get_active_project()
        print("\n" + "="*30)
        print(" LEGAL CASES / CLIENTS")
        print("="*30)
        for p in projects:
            marker = "  [ACTIVE]" if p == active else ""
            print(f" - {p}{marker}")
        print("="*30 + "\n")
        
    elif action == "create":
        if not name:
            print("[ERROR] Please specify a project name. Example: python agent.py project create apple-case")
            return
        sanitized = create_project(name)
        set_active_project(sanitized)
        print(f"[SUCCESS] Created case/project '{sanitized}' and set it as ACTIVE.")
        
    elif action == "switch":
        if not name:
            print("[ERROR] Please specify a project name. Example: python agent.py project switch apple-case")
            return
        projects = list_projects()
        sanitized_name = name.strip().lower().replace(" ", "-")
        if sanitized_name not in projects:
            print(f"[ERROR] Case '{sanitized_name}' does not exist. Create it first using: python agent.py project create {name}")
            return
        set_active_project(sanitized_name)
        print(f"[SUCCESS] Switched active case to: '{sanitized_name}'.")
        
    elif action == "active":
        print(f"\nActive case: '{get_active_project()}'\n")

def serve_cmd(port=8000, host="127.0.0.1", active_proj=None):
    if active_proj:
        set_active_project(active_proj)
    proj = get_active_project()
    print_banner(proj)
    print(f"Launching Legal Dashboard Server on http://{host}:{port}...")
    print("Ctrl+C to stop.")
    uvicorn.run("backend.server:app", host=host, port=port, log_level="info")

def main():
    # We parse the global --project flag before subparsers, or combine them
    # Custom parser structure so that global options work alongside subcommands
    parser = argparse.ArgumentParser(description="Leow Agent: Autonomous Legal Intelligence CLI")
    parser.add_argument("--project", "-p", help="Specify the case/project name to run commands on")
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # init
    subparsers.add_parser("init", help="Configure NVIDIA NIM API Key")

    # project management
    proj_parser = subparsers.add_parser("project", help="Manage case projects/clients")
    proj_parser.add_argument("action", choices=["list", "create", "switch", "active"], help="Project action")
    proj_parser.add_argument("name", nargs="?", default=None, help="Name of project (for create/switch)")

    # ingest
    ingest_parser = subparsers.add_parser("ingest", help="Ingest a legal document or folder of documents")
    ingest_parser.add_argument("path", help="Path to file or directory of documents")

    # query
    query_parser = subparsers.add_parser("query", help="Query the case ontology using GLM 5.2")
    query_parser.add_argument("text", nargs="?", default=None, help="Query text. If omitted, starts interactive chat.")

    # stats
    subparsers.add_parser("stats", help="Display stats of the active project")

    # serve
    serve_parser = subparsers.add_parser("serve", help="Start the local FastAPI server and host the dashboard")
    serve_parser.add_argument("--port", type=int, default=8000, help="Port to run the dashboard server on")
    serve_parser.add_argument("--host", default="127.0.0.1", help="Host address for the server")

    args = parser.parse_args()

    # Resolve active project
    active_proj = get_active_project()
    if args.project:
        # Override active project for this CLI session
        active_proj = set_active_project(args.project)

    if args.command == "init":
        init_cmd()
    elif args.command == "project":
        project_cmd(args.action, args.name)
    elif args.command == "ingest":
        ingest_cmd(args.path, active_proj)
    elif args.command == "query":
        query_cmd(active_proj, args.text)
    elif args.command == "stats":
        stats_cmd(active_proj)
    elif args.command == "serve":
        serve_cmd(args.port, args.host, active_proj)
    else:
        print_banner(active_proj)
        parser.print_help()

if __name__ == "__main__":
    main()
