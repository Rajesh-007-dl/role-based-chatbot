<div align="center">

# 🤖 Role-Based Chatbot
### Enterprise Document Assistant & Analytical Intelligence Engine

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.116+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.49+-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)
[![DuckDB](https://img.shields.io/badge/DuckDB-1.4+-FFF000?style=for-the-badge&logo=duckdb&logoColor=black)](https://duckdb.org)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-1.1+-FC521F?style=for-the-badge)](https://www.trychroma.com)
[![Playwright](https://img.shields.io/badge/Playwright-Tested-2EAD33?style=for-the-badge&logo=playwright&logoColor=white)](https://playwright.dev)

<p align="center">
  <b>An enterprise-ready AI chatbot featuring strict Role-Based Access Control (RBAC), hybrid Semantic Vector RAG (ChromaDB + Cohere Reranking), and High-Speed Analytical SQL Execution (DuckDB).</b>
</p>

[Key Features](#-key-features) • [Visual Showcase](#-visual-showcase) • [Architecture](#-architecture) • [Quick Start](#-quick-start) • [Testing](#-testing) • [Directory Structure](#-directory-structure)

</div>

---

## 📌 Overview

In modern corporate environments, data privacy and departmental confidentiality are paramount. **Role-Based Chatbot** solves this by providing a unified intelligent assistant that strictly respects organizational hierarchy:

- **Executive Clearance (C-Level)**: Global access across all enterprise documents, tabular datasets, departmental insights, and system administrative consoles.
- **Departmental Roles (HR, Engineering, Finance, Marketing, etc.)**: Scoped strictly to documents explicitly tagged for their department, plus general company policies.
- **Dual Query Routing**:
  - **Natural Language to SQL**: Converts analytical questions into fast SQL queries against tabular datasets (`.csv`) via **DuckDB**.
  - **Semantic Document RAG**: Vectorizes policy guides and reports (`.md`) via **ChromaDB** with **Cohere Reranker** for factual, hallucination-free retrieval.

---

## ✨ Key Features

- 🛡️ **Role-Based Access Control (RBAC)**: Secure multi-user authentication backed by SQLite and Bcrypt password hashing.
- ⚡ **Dual Intelligence Query Engine**:
  - Automatically classifies questions as **Structured SQL** or **Semantic RAG**.
  - Transparent execution: View the exact SQL query generated for analytical questions in an interactive code drawer.
- 🎨 **Modern Glassmorphic UI**:
  - Obsidian dark theme (`#0B0F19`) with radiant indigo/violet accents.
  - Typography powered by Google's `Plus Jakarta Sans` & `JetBrains Mono`.
  - Multi-turn persistent chat history with query execution badges (`⚡ SQL Query` vs `🧠 Vector RAG`).
- 📁 **Automated Document Ingestion Pipeline**:
  - Ingest `.md` documents with automatic semantic chunking and Chroma vector indexing.
  - Ingest `.csv` datasets automatically into isolated DuckDB tables for instant analytical querying.
- 👥 **Executive Admin Console (C-Level Only)**:
  - Dynamically create new organizational clearance roles.
  - Provision user accounts with assigned role clearances on the fly.
- 🧪 **Full Test Coverage**:
  - End-to-end browser automation tests via **Playwright**.
  - Comprehensive API endpoint and database tests via **Pytest**.

---

## 📸 Visual Showcase

### 1. 🔐 Modern Authentication Portal
A centered, frosted glass login interface equipped with real-time feedback and demo credential quick-access.

<p align="center">
  <img src="videos/Screenshot%202026-09-17%20220844.png" alt="Role-Based Chatbot Login Screen" width="95%" />
</p>

---

### 2. 💬 Executive Dashboard & Conversational Chat
Interactive chat console displaying role badges (`🛡️ C-Level`), user identity pills, query routing indicators, and persistent chat bubbles.

<p align="center">
  <img src="videos/Screenshot%202026-09-17%20220954.png" alt="Executive Dashboard" width="95%" />
</p>

---

### 3. 🧾 Role-Partitioned Document Ingestion
Upload `.md` documents or `.csv` spreadsheets mapped directly to target departmental clearances with real-time indexing.

<p align="center">
  <img src="videos/Screenshot%202026-09-17%20221022.png" alt="Upload Portal" width="95%" />
</p>

---

### 4. 👥 Executive Administration & Role Management
C-Level control panel for creating new security roles and provisioning employee credentials with granular permissions.

<p align="center">
  <img src="videos/Screenshot%202026-09-17%20221138.png" alt="Admin Control Center" width="95%" />
</p>

---

### 5. 🎥 End-to-End Workflow Demonstration

For a complete walkthrough of user authentication, role management, document ingestion, and intelligent query routing:

> 🎬 **Watch the walkthrough video**: [videos/36e32bb47b4f6cf28789e56b539f23e0.webm](videos/36e32bb47b4f6cf28789e56b539f23e0.webm)

```html
<video src="videos/36e32bb47b4f6cf28789e56b539f23e0.webm" controls="controls" width="100%"></video>
```

---

## 🏗️ Architecture

```mermaid
flowchart TD
    subgraph Frontend["Streamlit Modern Frontend (:8501)"]
        UI[Glassmorphism UI]
        ChatTab["💬 Chat & SQL Inspector"]
        UploadTab["🧾 Document Ingestion"]
        AdminTab["👤 User & Role Management"]
    end

    subgraph Backend["FastAPI Backend Engine (:8000)"]
        Auth[HTTP Basic Auth & RBAC]
        Classifier{"Query Classifier\n(LLM / Heuristic)"}
        
        subgraph Structured["Structured Data Engine"]
            Duck[(DuckDB Engine)]
            NL2SQL[NL to SQL Generator]
        end
        
        subgraph Unstructured["Unstructured RAG Engine"]
            Embeddings[HuggingFace MiniLM]
            VectorDB[(Chroma Vector Store)]
            Rerank[Cohere Reranker]
            LLM[Groq / Gemini LLM]
        end
        
        DB[(SQLite: roles_docs.db)]
    end

    UI --> Auth
    Auth --> Classifier
    Classifier -- "Structured / Tabular" --> NL2SQL --> Duck
    Classifier -- "Semantic / Policy" --> VectorDB --> Rerank --> LLM
    Duck --> UI
    LLM --> UI
    UploadTab --> DB
    AdminTab --> DB
```

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.11+** installed
- **uv** (recommended) or **pip**
- API Keys:
  - `GROQ_API_KEY` (for fast LLM responses)
  - `GOOGLE_API_KEY` / `GEMINI_API_KEY` (for query classification)
  - `COHERE_API_KEY` (optional, for reranking)

---

### 1. Clone the Repository
```bash
git clone https://github.com/Rajesh-007-dl/role-based-chatbot.git
cd role-based-chatbot
```

---

### 2. Environment Setup

Using **uv** (recommended):
```bash
# Create and sync virtual environment
uv sync
```

Or using standard **venv & pip**:
```bash
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On Linux/macOS:
source .venv/bin/activate

pip install -e .
```

---

### 3. Configure Environment Variables
Create a `.env` file in the root directory:
```env
GROQ_API_KEY="your-groq-api-key"
GOOGLE_API_KEY="your-google-gemini-api-key"
COHERE_API_KEY="your-cohere-api-key"
LANGCHAIN_API_KEY="your-langchain-smith-key"
```

---

### 4. Run the Application

#### Option A: Run Backend Server (FastAPI)
```bash
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
API documentation will be available at: `http://127.0.0.1:8000/docs`

#### Option B: Run Frontend Application (Streamlit)
In a separate terminal:
```bash
uv run streamlit run app/ui.py --server.port 8501
```
Open your browser and navigate to: **`http://localhost:8501`**

---

### 🔑 Default Credentials

| Username | Password | Role | Access Level |
| :--- | :--- | :--- | :--- |
| `admin` | `admin123` | **C-Level** | **Full Global Access** (Upload, Admin, Global Chat) |

*(Additional users and roles can be created directly from the Admin tab).*

---

## 🧪 Testing

The repository contains a full testing suite for both backend endpoints and end-to-end Playwright UI automation.

### 1. Run Backend Unit & Integration Tests
```bash
uv run pytest -v tests/test_chatbot.py
```
*Validates user login, role authorization, document uploads, and database seeding.*

### 2. Run End-to-End Playwright UI Tests
Make sure both backend (`:8000`) and frontend (`:8501`) servers are running, then run:
```bash
# Ensure Playwright browser binaries are installed:
uv run playwright install chromium

# Execute the test suite:
uv run pytest -v tests/test_ui.py
```
*Automates browser login as C-Level, role addition (`QA Team`), user creation (`qa_user`), file ingestion, permission isolation verification, and chat question answering.*

---

## 📂 Directory Structure

```text
role-based-chatbot/
├── .streamlit/
│   └── config.toml             # Custom theme settings (Obsidian & Indigo palette)
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI backend, routing & authentication
│   ├── ui.py                   # Streamlit modern glassmorphism frontend
│   ├── rag_utils/
│   │   ├── csv_query.py        # Natural language to DuckDB SQL execution
│   │   ├── query_classifier.py # Dynamic routing (SQL vs. Semantic RAG)
│   │   ├── rag_chain.py        # Retrieval QA chain with Cohere reranker
│   │   └── rag_module.py       # Chroma vector store indexer & embeddings
│   └── rag_evaluator/          # RAG metrics and evaluation scripts
├── static/
│   ├── data/                   # DuckDB storage (structured_queries.duckdb)
│   ├── images/                 # Theme wallpapers and assets
│   └── uploads/                # Role-segregated document storage
├── tests/
│   ├── conftest.py             # Pytest fixtures and database mocks
│   ├── sample_docs/            # Sample documents for automated test runs
│   ├── test_chatbot.py         # Backend API test suite
│   └── test_ui.py              # Playwright browser automation test suite
├── videos/                     # Demo screenshots and video recordings
│   ├── 36e32bb47b4f6cf28789e56b539f23e0.webm
│   ├── Screenshot 2026-09-17 220844.png
│   ├── Screenshot 2026-09-17 220954.png
│   ├── Screenshot 2026-09-17 221022.png
│   └── Screenshot 2026-09-17 221138.png
├── pyproject.toml              # Dependencies and project specifications
└── README.md                   # Project documentation
```

---

## 🔒 Security & RBAC Governance

- **Authentication**: HTTP Basic Auth with salted Bcrypt password hashing.
- **SQL Sanitization**: DuckDB queries are constrained strictly to `SELECT` operations, with regex checks blocking destructive commands (`DROP`, `DELETE`, `INSERT`, `ALTER`).
- **Table Clearance Verification**: Tables extracted from the generated SQL are verified against the user's role metadata prior to execution.
- **Vector Isolation**: Chroma metadata filters enforce that document chunks retrieved match the user's assigned role or `General` company scope.

---
