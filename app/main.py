import sys
import sqlite3
import pandas as pd
import os
from pathlib import Path
from pydantic import BaseModel
import duckdb

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends
from fastapi import BackgroundTasks
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from passlib.hash import bcrypt
from langchain_core.documents import Document

from .rag_utils.rag_module import run_indexer, vectorstore, get_rag_chain
from .rag_utils.query_classifier import detect_query_type_llm
from .rag_utils.csv_query import ask_csv
from .rag_utils.rag_chain import ask_rag

app = FastAPI()
security = HTTPBasic()
load_dotenv()

# -------------------------
# === DUCKDB SETUP ===
# -------------------------
DUCKDB_DIR = Path("static/data")
DUCKDB_DIR.mkdir(parents=True, exist_ok=True)
DUCKDB_PATH = DUCKDB_DIR / "structured_queries.duckdb"


def get_duckdb_conn():
    if hasattr(app.state, "TEST_DUCKDB_PATH"):
        return duckdb.connect(app.state.TEST_DUCKDB_PATH)
    return duckdb.connect(str(DUCKDB_PATH))


# -------------------------
# === SQLITE DATABASE SETUP ===
# -------------------------
def get_sqlite_conn():
    if hasattr(app.state, "TEST_DB_PATH"):
        return sqlite3.connect(app.state.TEST_DB_PATH, check_same_thread=False)
    return sqlite3.connect("roles_docs.db", check_same_thread=False)


def setup_db():
    conn = get_sqlite_conn()
    c = conn.cursor()
    c.executescript(
        """
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT
    );

    CREATE TABLE IF NOT EXISTS roles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        role_name TEXT UNIQUE
    );

    CREATE TABLE IF NOT EXISTS documents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT,
        role TEXT,
        filepath TEXT NOT NULL,
        headers_str TEXT,
        embedded INTEGER DEFAULT 0
    );
    """
    )
    conn.commit()
    conn.close()


def create_default_user():
    conn_local = get_sqlite_conn()
    c_local = conn_local.cursor()
    c_local.execute("INSERT OR IGNORE INTO roles (role_name) VALUES (?)", ("C-Level",))
    hashed_pw = bcrypt.hash("admin123")
    try:
        c_local.execute(
            "INSERT OR IGNORE INTO users (username, password, role) VALUES (?, ?, ?)",
            ("admin", hashed_pw, "C-Level"),
        )
        conn_local.commit()
        print("✅ Default C-Level user created.")
    except sqlite3.IntegrityError:
        print("⚠️ User already exists.")
    conn_local.close()


setup_db()
create_default_user()


# -------------------------
# === AUTHENTICATION ===
# -------------------------
def authenticate(credentials: HTTPBasicCredentials = Depends(security)):
    conn = get_sqlite_conn()
    c = conn.cursor()
    username = credentials.username
    password = credentials.password
    print("username: ", username)
    print("password: ", password)
    c.execute("SELECT password, role FROM users WHERE username = ?", (username,))
    row = c.fetchone()
    print("DB row:", row)
    conn.close()
    if not row or not bcrypt.verify(password, row[0]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"username": username, "role": row[1]}


class ChatRequest(BaseModel):
    question: str


# -------------------------
# === ROUTES ===
# -------------------------
@app.get("/login")
def login(user=Depends(authenticate)):
    return {"message": f"Welcome {user['username']}!", "role": user["role"]}


@app.get("/roles")
def get_roles(user=Depends(authenticate)):
    conn = get_sqlite_conn()
    c = conn.cursor()
    c.execute("SELECT role_name FROM roles")
    roles = [r[0] for r in c.fetchall()]
    conn.close()
    return {"roles": roles}


@app.post("/create-user")
def create_user(
    username: str = Form(...),
    password: str = Form(...),
    role: str = Form(...),
    user=Depends(authenticate),
):
    if user["role"] != "C-Level":
        raise HTTPException(status_code=403, detail="Only C-Level can create users.")

    conn = get_sqlite_conn()
    c = conn.cursor()
    c.execute("SELECT 1 FROM roles WHERE role_name = ?", (role,))
    if not c.fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="Invalid role")

    hashed = bcrypt.hash(password)
    try:
        c.execute(
            "INSERT OR IGNORE INTO users (username, password, role) VALUES (?, ?, ?)",
            (username, hashed, role),
        )
        conn.commit()
        conn.close()
        return {"message": f"User '{username}' added with role '{role}'"}
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=400, detail="User already exists")


@app.post("/create-role")
def create_role(role_name: str = Form(...), user=Depends(authenticate)):
    if user["role"] != "C-Level":
        raise HTTPException(status_code=403, detail="Only C-Level can create roles.")

    conn = get_sqlite_conn()
    c = conn.cursor()
    try:
        c.execute("INSERT OR IGNORE INTO roles (role_name) VALUES (?)", (role_name,))
        conn.commit()
        conn.close()
        return {"message": f"Role '{role_name}' created"}
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=400, detail="Role already exists")


UPLOAD_DIR = "static/uploads"


@app.post("/upload-docs")
async def upload_docs(file: UploadFile = File(...), role: str = Form(...)):
    try:
        filename = file.filename
        extension = Path(filename).suffix.lower()

        role_dir = os.path.join(UPLOAD_DIR, role)
        os.makedirs(role_dir, exist_ok=True)
        filepath = os.path.join(role_dir, filename)

        data = await file.read()
        with open(filepath, "wb") as f:
            f.write(data)

        headers_str = None
        if extension == ".csv":
            from io import BytesIO

            df = pd.read_csv(BytesIO(data))
            content = df.to_string(index=False)
            df1 = pd.read_csv(filepath)
            table_name = Path(filepath).stem.replace("-", "_")
            headers = df1.columns.tolist()
            headers_str = ",".join(headers)

            with get_duckdb_conn() as duck_conn:
                duck_conn.execute(
                    f"CREATE OR REPLACE TABLE {table_name} AS SELECT * FROM df1"
                )
                duck_conn.execute(
                    "INSERT INTO tables_metadata (table_name, role) VALUES (?, ?)",
                    (table_name, role),
                )

        elif extension == ".md":
            content = data.decode("utf-8")
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type")

        conn = get_sqlite_conn()
        c = conn.cursor()
        c.execute(
            "INSERT INTO documents (filename, role, filepath, headers_str, embedded) VALUES (?, ?, ?, ?, ?)",
            (filename, role, filepath, headers_str, 0),
        )
        conn.commit()
        conn.close()

        run_indexer()
        print("Files indexed successfully")
        return JSONResponse(
            content={"message": f"{filename} uploaded successfully for role '{role}'."}
        )

    except Exception as e:
        import traceback

        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Upload failed: {e}")


@app.post("/chat")
async def chat(req: ChatRequest, user=Depends(authenticate)):
    role = user["role"]
    username = user["username"]
    question = req.question
    mode = detect_query_type_llm(question)
    print(f"Detected mode: {mode}")
    result = {}
    fallback_used = False
    if mode == "SQL":
        try:
            result = await ask_csv(question, role, username, return_sql=True)
            if result.get("error") or not result.get("answer", "").strip():
                raise ValueError("SQL query blocked or failed")
        except Exception as e:
            print(f"[SQL Fallback Triggered] Error: {e}")
            try:
                result = await ask_rag(question, role)
            except Exception as rag_e:
                print(f"[RAG Error after fallback]: {rag_e}")
                result = {"answer": "I could not retrieve an answer at this time. Please ensure document indexing and API keys are set up."}
            fallback_used = True
            mode = "SQL -> fallback to RAG"
    else:
        try:
            result = await ask_rag(question, role)
        except Exception as e:
            print(f"[RAG Error]: {e}")
            result = {"answer": "I could not retrieve an answer at this time. Please ensure document indexing and API keys are set up."}
    return {
        "user": username,
        "role": role,
        "mode": mode,
        "fallback": fallback_used,
        "answer": result.get("answer", "No answer found."),
        **({"sql": result["sql"]} if "sql" in result else {}),
    }
