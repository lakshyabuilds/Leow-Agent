import os
import shutil
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional

from backend.ontology_engine import (
    load_ontology,
    save_ontology,
    process_and_ingest,
    run_co_pilot_query,
    get_api_key,
    list_projects,
    create_project,
    get_active_project,
    set_active_project,
    get_project_docs_dir
)

app = FastAPI(title="Legal Ontology Multi-Project API")

# Enable CORS for frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str
    api_key: Optional[str] = None

class KeyRequest(BaseModel):
    api_key: str

class ProjectCreateRequest(BaseModel):
    name: str

class ActiveProjectRequest(BaseModel):
    active: str

@app.get("/api/projects")
def get_projects():
    try:
        return {"projects": list_projects()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/projects/create")
def post_create_project(request: ProjectCreateRequest):
    if not request.name.strip():
        raise HTTPException(status_code=400, detail="Project name cannot be empty.")
    try:
        sanitized_name = create_project(request.name)
        # Automatically make it active on creation
        set_active_project(sanitized_name)
        return {"status": "success", "project": sanitized_name}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/projects/active")
def get_active():
    return {"active": get_active_project()}

@app.post("/api/projects/active")
def post_active(request: ActiveProjectRequest):
    try:
        sanitized = set_active_project(request.active)
        return {"status": "success", "active": sanitized}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/ontology")
def get_ontology():
    project = get_active_project()
    return load_ontology(project)

@app.get("/api/documents")
def get_documents():
    project = get_active_project()
    ont = load_ontology(project)
    return list(ont.get("documents", {}).values())

@app.post("/api/ingest")
async def ingest_file(file: UploadFile = File(...), api_key: Optional[str] = Form(None)):
    project = get_active_project()
    dest_dir = get_project_docs_dir(project)
    
    file_path = os.path.join(dest_dir, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    try:
        nodes_cnt, links_cnt = process_and_ingest(file_path, api_key=api_key, project_name=project)
        return {
            "status": "success",
            "message": f"Successfully ingested {file.filename} into project '{project}'",
            "entities_added": nodes_cnt,
            "relationships_added": links_cnt
        }
    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/query")
def post_query(request: QueryRequest):
    project = get_active_project()
    try:
        answer = run_co_pilot_query(request.query, api_key=request.api_key, project_name=project)
        return {"answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/byok/status")
def check_byok():
    try:
        key = os.environ.get("NVIDIA_API_KEY")
        return {"configured": bool(key)}
    except Exception:
        return {"configured": False}

@app.post("/api/byok/save")
def save_byok_key(request: KeyRequest):
    if not request.api_key.strip():
        raise HTTPException(status_code=400, detail="API Key cannot be empty.")
    
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
    lines = []
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            lines = f.readlines()
            
    key_exists = False
    for i, line in enumerate(lines):
        if line.startswith("NVIDIA_API_KEY="):
            lines[i] = f"NVIDIA_API_KEY={request.api_key.strip()}\n"
            key_exists = True
            break
    if not key_exists:
        lines.append(f"\nNVIDIA_API_KEY={request.api_key.strip()}\n")
        
    with open(env_path, 'w') as f:
        f.writelines(lines)
        
    os.environ["NVIDIA_API_KEY"] = request.api_key.strip()
    return {"status": "success", "message": "API key updated successfully."}

@app.post("/api/clear")
def clear_database():
    project = get_active_project()
    save_ontology({"nodes": [], "links": [], "documents": {}}, project)
    docs_dir = get_project_docs_dir(project)
    if os.path.exists(docs_dir):
        for f in os.listdir(docs_dir):
            fp = os.path.join(docs_dir, f)
            try:
                if os.path.isfile(fp):
                    os.unlink(fp)
            except Exception:
                pass
    return {"status": "success", "message": f"Database and ingested files cleared for project '{project}'."}

# Mount static frontend
frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'frontend')
if os.path.exists(frontend_dir):
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")
else:
    os.makedirs(frontend_dir, exist_ok=True)
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")
