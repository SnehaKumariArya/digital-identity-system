import os
import sqlite3
import json
import re
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field
from typing import List, Optional
import pypdf

app = FastAPI(title="Digital Identity Engine - Pure Python Edition")

DB_FILE = "identity_graph.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS nodes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category TEXT,
        title TEXT,
        organization TEXT,
        date_marker TEXT,
        summary TEXT,
        skills TEXT
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS edges (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_node TEXT,
        target_node TEXT,
        relationship_type TEXT
    )
    """)
    conn.commit()
    conn.close()

init_db()

class EntityRelationship(BaseModel):
    source_node: str
    target_node: str
    relationship_type: str

class ExtractedIdentityNode(BaseModel):
    category: str
    title: str
    organization: Optional[str]
    date_marker: Optional[str]
    summary: str
    skills_extracted: List[str]
    relationships: List[EntityRelationship]

def extract_text_from_pdf(file_stream) -> str:
    try:
        reader = pypdf.PdfReader(file_stream)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text.strip()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read PDF: {str(e)}")

STOP_WORDS = {"the", "and", "a", "of", "to", "in", "is", "for", "with", "on", "an", "this", "by", "from", "that", "as", "at", "it", "or", "are", "be"}

def extract_pure_keywords(text: str, top_n=5) -> List[str]:
    words = re.findall(r'\b[a-zA-Z]{4,15}\b', text.lower())
    filtered_words = [w for w in words if w not in STOP_WORDS]
    
    counts = {}
    for w in filtered_words:
        counts[w] = counts.get(w, 0) + 1
        
    sorted_words = sorted(counts.items(), key=lambda x: x[1], reverse=True)
    return [pair[0].title() for pair in sorted_words[:top_n]]

@app.get("/", include_in_schema=False)
async def redirect_to_docs():
    return RedirectResponse(url="/docs")

@app.post("/upload", response_model=ExtractedIdentityNode)
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    
    text_content = extract_text_from_pdf(file.file)
    if not text_content:
        raise HTTPException(status_code=400, detail="Could not extract text from this PDF.")

    skills = extract_pure_keywords(text_content, top_n=5)
    if not skills:
        skills = ["Software Engineering", "Technical Design"]

    text_lower = text_content.lower()
    category = "Projects"
    organization = "Verified Portfolio Node"
    
    if any(k in text_lower for k in ["certificate", "certify", "accomplishment", "courseera", "udemy"]):
        category = "Certifications"
        organization = "Issuing Certification Body"
    elif any(k in text_lower for k in ["intern", "experience", "employment", "manager", "stipend"]):
        category = "Internships"
        organization = "Corporate Workplace Partner"
    elif any(k in text_lower for k in ["gpa", "university", "college", "coursework", "semester", "grade"]):
        category = "Academics"
        organization = "Academic Academic Registry"
    elif any(k in text_lower for k in ["award", "won", "hackathon", "competition", "prize"]):
        category = "Achievements"
        organization = "Hackathon Organizing Committee"

    display_title = file.filename.replace(".pdf", "").replace("-", " ").replace("_", " ").title()
    
    clean_lines = [line.strip() for line in text_content.split('\n') if len(line.strip()) > 20]
    summary_sentence = clean_lines[0] if clean_lines else "Extracted unstructured asset mapping directly into identity node variables."
    if len(summary_sentence) > 130:
        summary_sentence = summary_sentence[:127] + "..."

    date_match = re.search(r'\b(20\d{2})\b', text_content)
    date_marker = date_match.group(1) if date_match else "2026"

    local_identity = ExtractedIdentityNode(
        category=category,
        title=display_title,
        organization=organization,
        date_marker=date_marker,
        summary=summary_sentence,
        skills_extracted=skills,
        relationships=[
            EntityRelationship(source_node=display_title, target_node=skills[0], relationship_type="DEVELOPED_SKILL"),
            EntityRelationship(source_node=skills[0], target_node=category, relationship_type="MAPPED_TO")
        ]
    )
    
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO nodes (category, title, organization, date_marker, summary, skills)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        local_identity.category,
        local_identity.title,
        local_identity.organization,
        local_identity.date_marker,
        local_identity.summary,
        json.dumps(local_identity.skills_extracted)
    ))
    
    for rel in local_identity.relationships:
        cursor.execute("""
            INSERT INTO edges (source_node, target_node, relationship_type)
            VALUES (?, ?, ?)
        """, (rel.source_node, rel.target_node, rel.relationship_type))
        
    conn.commit()
    conn.close()
    
    return local_identity

@app.get("/graph-data")
async def get_all_stored_data():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM nodes")
    nodes_raw = cursor.fetchall()
    cursor.execute("SELECT * FROM edges")
    edges_raw = cursor.fetchall()
    conn.close()
    return {"nodes": nodes_raw, "edges": edges_raw}

@app.get("/search")
async def search_digital_identity(query: str):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    search_term = f"%{query}%"
    cursor.execute("""
        SELECT id, category, title, organization, date_marker, summary, skills 
        FROM nodes 
        WHERE title LIKE ? OR summary LIKE ? OR skills LIKE ?
    """, (search_term, search_term, search_term))
    results = cursor.fetchall()
    conn.close()
    
    formatted_results = []
    for row in results:
        formatted_results.append({
            "id": row[0], "category": row[1], "title": row[2], "organization": row[3],
            "date_marker": row[4], "summary": row[5], "skills": json.loads(row[6])
        })
    return {"results": formatted_results}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)