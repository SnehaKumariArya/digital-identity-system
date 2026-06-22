# 🎓 Student AI Digital Identity System

An intelligent, self-organizing digital footprint engine designed for the **Wooble Hackathon '26**. This system transforms a student's scattered academic fragments—resumes, certificates, internship letters, and project reports—into a structured, searchable, and interconnected knowledge graph, powering automated portfolio generation with zero manual input.

---

## 🚀 The Core Problem & Solution

### The Problem
Throughout an academic journey, valuable milestones (PDFs, certificates, letters) accumulate across folders, emails, and cloud drives. Traditional storage systems can save files, but they treat documents as isolated assets. They do not understand a person's interconnected professional growth.

### The Solution
This platform introduces an **AI Data Ingestion Engine** built on a decoupled full-stack architecture. By reading text layers locally and applying rule-based classification metrics and semantic token mapping, it organizes files instantly into structured chronological timelines and dependency relation networks. 

> **The Success Metric:** *"I never have to search through folders again."*

---

## ✨ Key Features

* **📥 Automated Data Ingestion:** Accepting standard PDF documents directly through an interactive drag-and-drop boundary.
* **🧠 Zero-Dependency Local NLP Layer:** Features a pure-Python, zero-cost keyword tokenizer and categorical text anchor system to bypass external cloud-quota blockages.
* **🕒 Chronological Journey Timeline:** Auto-sorts professional development milestones based on parsed timeline markers.
* **🔍 Global Discovery Filter:** Features direct SQL-indexed keyword matching across metadata summaries, custom skill badges, and node properties simultaneously.
* **🕸️ Relationship Dependency Mapping:** Dynamically draws structural connection links (e.g., `Document Node ───[DEVELOPED_SKILL]───> Skill Badge`) to map personal growth.

---

## 🛠️ Tech Stack & Architecture

* **Backend Interface:** FastAPI (Python)
* **Frontend Dashboard:** Streamlit UI Components
* **Data Persistence Layer:** SQLite (Graph-relational metadata indexing schema)
* **Parsing Utilities:** PyPDF (Text layer parsing manipulation)

---

## 📁 Project Structure

```text
├── main.py              # FastAPI Backend Core, Local NLP Tokenizer, and Database Logic
├── app.py               # Streamlit Multi-Tab Frontend Dashboard Interface
├── .gitignore           # Configuration preventing local tracking files (.db, __pycache__)
└── README.md            # Hackathon Documentation & Pitch