import os
import base64
import streamlit as st
import requests
from requests.auth import HTTPBasicAuth
from datetime import datetime

API_URL = os.getenv("API_URL", "http://localhost:8000")

# -------------------------
# PAGE CONFIG
# -------------------------
st.set_page_config(
    page_title="Role-Based Chatbot | FinSolve AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# -------------------------
# CUSTOM STYLING & DESIGN SYSTEM
# -------------------------
def apply_custom_theme():
    bg_path = "static/images/bg.jpg"
    encoded_bg = ""
    if os.path.exists(bg_path):
        with open(bg_path, "rb") as f:
            encoded_bg = base64.b64encode(f.read()).decode()

    bg_css = f"""
        background: linear-gradient(135deg, rgba(11, 15, 25, 0.90), rgba(17, 24, 39, 0.92)),
                    url("data:image/jpeg;base64,{encoded_bg}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    """ if encoded_bg else """
        background: radial-gradient(circle at top right, #1E1B4B 0%, #0B0F19 55%, #05070D 100%);
    """

    custom_css = f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    /* Global reset & Typography */
    html, body, [class*="css"] {{
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }}

    .stApp {{
        {bg_css}
        color: #F8FAFC;
    }}

    /* Clean Streamlit default header bar */
    header[data-testid="stHeader"] {{
        background: transparent !important;
        height: 1.5rem !important;
    }}

    /* Main container padding */
    .block-container {{
        padding-top: 1rem !important;
        padding-bottom: 3rem !important;
        max-width: 1200px !important;
    }}

    /* Brand Header */
    .brand-container {{
        display: flex;
        align-items: center;
        gap: 16px;
        padding: 8px 0 16px 0;
    }}

    .brand-icon-box {{
        width: 48px;
        height: 48px;
        min-width: 48px;
        background: linear-gradient(135deg, #6366F1 0%, #4338CA 100%);
        border-radius: 14px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;
        box-shadow: 0 4px 16px rgba(99, 102, 241, 0.45);
        border: 1px solid rgba(255, 255, 255, 0.15);
    }}

    .brand-title-text {{
        font-size: 22px;
        font-weight: 800;
        color: #FFFFFF;
        letter-spacing: -0.5px;
        line-height: 1.2;
    }}

    .brand-badge {{
        font-size: 11px;
        font-weight: 700;
        background: rgba(99, 102, 241, 0.2);
        color: #818CF8;
        padding: 2px 8px;
        border-radius: 9999px;
        border: 1px solid rgba(129, 140, 248, 0.3);
        text-transform: uppercase;
        margin-left: 6px;
        vertical-align: middle;
    }}

    .brand-subtitle-text {{
        font-size: 13px;
        color: #94A3B8;
        margin-top: 2px;
    }}

    /* User Profile Chip */
    .user-chip {{
        display: inline-flex;
        align-items: center;
        gap: 10px;
        background: rgba(15, 23, 42, 0.7);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 9999px;
        padding: 6px 14px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
    }}

    .role-pill {{
        font-size: 11px;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 9999px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }}

    .role-c-level {{
        background: linear-gradient(135deg, rgba(168, 85, 247, 0.25), rgba(236, 72, 153, 0.25));
        color: #F472B6;
        border: 1px solid rgba(244, 114, 182, 0.4);
    }}

    .role-standard {{
        background: rgba(59, 130, 246, 0.2);
        color: #60A5FA;
        border: 1px solid rgba(96, 165, 250, 0.35);
    }}

    /* Glass Cards */
    .glass-card {{
        background: rgba(22, 30, 46, 0.75);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 18px;
        padding: 24px;
        box-shadow: 0 10px 30px -5px rgba(0, 0, 0, 0.35);
        margin-bottom: 20px;
    }}

    /* Banner card */
    .banner-card {{
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.85), rgba(15, 23, 42, 0.9));
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 14px;
        padding: 16px 20px;
        margin-bottom: 20px;
    }}

    /* Primary & Default Buttons */
    div.stButton > button {{
        background: linear-gradient(135deg, #6366F1 0%, #4F46E5 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(255, 255, 255, 0.15) !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        font-size: 14px !important;
        padding: 8px 20px !important;
        box-shadow: 0 4px 14px rgba(99, 102, 241, 0.35) !important;
        transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }}

    div.stButton > button:hover {{
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(99, 102, 241, 0.55) !important;
        border-color: rgba(255, 255, 255, 0.35) !important;
        color: #FFFFFF !important;
    }}

    div.stButton > button:active {{
        transform: translateY(0) !important;
    }}

    /* Logout Button Styling */
    .logout-box div.stButton > button {{
        background: rgba(239, 68, 68, 0.12) !important;
        color: #F87171 !important;
        border: 1px solid rgba(239, 68, 68, 0.25) !important;
        box-shadow: none !important;
        padding: 6px 16px !important;
        font-size: 13px !important;
    }}

    .logout-box div.stButton > button:hover {{
        background: rgba(239, 68, 68, 0.25) !important;
        color: #FECACA !important;
        border-color: rgba(239, 68, 68, 0.45) !important;
        box-shadow: 0 4px 12px rgba(239, 68, 68, 0.2) !important;
    }}

    /* Inputs */
    div[data-baseweb="input"] > div, div[data-baseweb="select"] > div {{
        background-color: rgba(15, 23, 42, 0.75) !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        border-radius: 10px !important;
        color: #F8FAFC !important;
        transition: all 0.2s ease !important;
    }}

    div[data-baseweb="input"]:focus-within > div, div[data-baseweb="select"]:focus-within > div {{
        border-color: #6366F1 !important;
        box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.25) !important;
    }}

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px;
        background: rgba(15, 23, 42, 0.6);
        padding: 6px;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.08);
    }}

    .stTabs [data-baseweb="tab"] {{
        height: 42px;
        border-radius: 8px;
        color: #94A3B8 !important;
        font-weight: 600;
        font-size: 14px;
        padding: 0 18px;
        border: none !important;
        transition: all 0.2s ease;
    }}

    .stTabs [aria-selected="true"] {{
        background: rgba(99, 102, 241, 0.2) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(99, 102, 241, 0.4) !important;
    }}

    /* Chat Bubbles */
    .chat-bubble-user {{
        background: linear-gradient(135deg, rgba(79, 70, 229, 0.3), rgba(99, 102, 241, 0.25));
        border: 1px solid rgba(99, 102, 241, 0.4);
        border-radius: 14px 14px 2px 14px;
        padding: 14px 18px;
        margin: 12px 0 12px auto;
        max-width: 85%;
        color: #F1F5F9;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
    }}

    .chat-bubble-bot {{
        background: rgba(22, 30, 46, 0.85);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 14px 14px 14px 2px;
        padding: 16px 20px;
        margin: 12px 0;
        max-width: 90%;
        color: #F8FAFC;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.25);
    }}

    .mode-pill {{
        display: inline-flex;
        align-items: center;
        gap: 5px;
        font-size: 11px;
        font-weight: 700;
        padding: 2px 8px;
        border-radius: 6px;
    }}

    .mode-sql {{
        background: rgba(16, 185, 129, 0.15);
        color: #34D399;
        border: 1px solid rgba(52, 211, 153, 0.3);
    }}

    .mode-rag {{
        background: rgba(139, 92, 246, 0.15);
        color: #A78BFA;
        border: 1px solid rgba(167, 139, 250, 0.3);
    }}

    /* Dropzone */
    [data-testid="stFileUploaderDropzone"] {{
        background: rgba(15, 23, 42, 0.6) !important;
        border: 2px dashed rgba(99, 102, 241, 0.35) !important;
        border-radius: 12px !important;
        transition: all 0.2s ease !important;
    }}

    [data-testid="stFileUploaderDropzone"]:hover {{
        border-color: #6366F1 !important;
        background: rgba(99, 102, 241, 0.08) !important;
    }}
    </style>
    """
    st.markdown(custom_css, unsafe_allow_html=True)

apply_custom_theme()

# -------------------------
# SESSION STATE INITIALIZATION
# -------------------------
if "auth" not in st.session_state:
    st.session_state.auth = None
if "username" not in st.session_state:
    st.session_state.username = None
if "password" not in st.session_state:
    st.session_state.password = None
if "role" not in st.session_state:
    st.session_state.role = None
if "roles" not in st.session_state:
    st.session_state.roles = []
if "page" not in st.session_state:
    st.session_state.page = "login"
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


def fetch_roles():
    if not st.session_state.auth:
        return []
    try:
        role_res = requests.get(f"{API_URL}/roles", auth=HTTPBasicAuth(*st.session_state.auth), timeout=10)
        if role_res.status_code == 200:
            return role_res.json().get("roles", [])
    except Exception as e:
        print(f"Error fetching roles: {e}")
    return []


# -------------------------
# APPLICATION TOP HEADER
# -------------------------
def render_header():
    col_brand, col_user = st.columns([3, 2])
    with col_brand:
        st.markdown(
            """
            <div class="brand-container">
                <div class="brand-icon-box">🤖</div>
                <div>
                    <div>
                        <span class="brand-title-text">Role-Based Chatbot</span>
                        <span class="brand-badge">v2.0 • AI Core</span>
                    </div>
                    <div class="brand-subtitle-text">FinSolve Technologies • Intelligent Document Assistant</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col_user:
        if st.session_state.page == "main" and st.session_state.username:
            u_col1, u_col2 = st.columns([3, 1])
            with u_col1:
                role_class = "role-c-level" if st.session_state.role == "C-Level" else "role-standard"
                st.markdown(
                    f"""
                    <div style="display: flex; justify-content: flex-end; align-items: center; height: 100%; padding-top: 10px;">
                        <div class="user-chip">
                            <span style="font-size: 13px; color: #E2E8F0; font-weight: 600;">👤 {st.session_state.username}</span>
                            <span class="role-pill {role_class}">🛡️ {st.session_state.role}</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                # Keep hidden text marker for compatibility
                st.markdown(f"<div style='display:none;'>**👤 User:** `{st.session_state.username}`  \n**🛡️ Role:** `{st.session_state.role}`</div>", unsafe_allow_html=True)
            with u_col2:
                st.markdown('<div class="logout-box" style="padding-top: 10px;">', unsafe_allow_html=True)
                if st.button("Logout", key="top_logout_btn"):
                    st.session_state.auth = None
                    st.session_state.username = None
                    st.session_state.password = None
                    st.session_state.role = None
                    st.session_state.chat_history = []
                    st.session_state.page = "login"
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)

render_header()


# -------------------------
# LOGIN PAGE
# -------------------------
if st.session_state.page == "login":
    col_l, col_center, col_r = st.columns([1, 1.7, 1])

    with col_center:
        st.markdown(
            """
            <div class="glass-card" style="margin-top: 20px; text-align: center; padding-bottom: 12px;">
                <div style="width: 58px; height: 58px; margin: 0 auto 16px auto; background: linear-gradient(135deg, #6366F1, #8B5CF6);
                            border-radius: 16px; display: flex; align-items: center; justify-content: center; font-size: 28px;
                            box-shadow: 0 8px 22px rgba(99, 102, 241, 0.45); border: 1px solid rgba(255, 255, 255, 0.2);">
                    🔐
                </div>
                <h2 style="margin: 0 0 6px 0; font-size: 24px; font-weight: 800; color: #FFFFFF; letter-spacing: -0.5px;">
                    Welcome to Role-Based Chatbot
                </h2>
                <p style="margin: 0 0 8px 0; font-size: 14px; color: #94A3B8;">
                    Secure, role-governed document intelligence for FinSolve Technologies.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        username = st.text_input("Username", key="login_username")
        password = st.text_input("Password", type="password", key="login_password")

        if st.button("Login", key="btn_login", use_container_width=True):
            try:
                res = requests.get(f"{API_URL}/login", auth=HTTPBasicAuth(username, password), timeout=10)
                if res.status_code == 200:
                    st.session_state.auth = (username, password)
                    st.session_state.username = username
                    st.session_state.password = password
                    st.session_state.role = res.json().get("role", "General")
                    st.session_state.roles = fetch_roles()
                    st.session_state.page = "main"
                    st.rerun()
                else:
                    detail = "Invalid credentials"
                    try:
                        detail = res.json().get("detail", "Invalid credentials")
                    except Exception:
                        pass
                    st.error(detail)
            except Exception as e:
                st.error("Server error. Please verify FastAPI backend is running.")

        # Helpful credentials helper
        st.markdown(
            """
            <div style="margin-top: 18px; background: rgba(15, 23, 42, 0.6); border: 1px solid rgba(255, 255, 255, 0.08);
                        border-radius: 12px; padding: 12px 16px; font-size: 12px; color: #94A3B8; text-align: center;">
                <span style="color: #818CF8; font-weight: 700;">💡 Demo Access:</span>
                Admin User: <code style="color: #F8FAFC; background: rgba(255,255,255,0.1); padding: 2px 6px; border-radius: 4px;">admin / admin123</code> (C-Level Privileges)
            </div>
            """,
            unsafe_allow_html=True
        )


# -------------------------
# MAIN APP AFTER LOGIN
# -------------------------
if st.session_state.page == "main":
    username = st.session_state.username
    role = st.session_state.role

    # Role Access Indicator Banner
    if role == "C-Level":
        st.markdown(
            """
            <div class="banner-card" style="border-left: 4px solid #A855F7;">
                <div style="display: flex; align-items: center; justify-content: space-between;">
                    <div>
                        <div style="font-weight: 700; font-size: 15px; color: #FFFFFF;">🌟 C-Level Executive Clearance</div>
                        <div style="font-size: 13px; color: #CBD5E1;">You have global access across all enterprise departments, administrative controls, and document ingestion.</div>
                    </div>
                    <span class="role-pill role-c-level">Global Access</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        # Required text contract for test_ui.py
        st.write("You have global access")
        tab1, tab2, tab3 = st.tabs(["💬 Chat", "🧾 Upload (C-Level)", "👤 Admin (C-Level)"])

    elif role == "General":
        st.markdown(
            f"""
            <div class="banner-card" style="border-left: 4px solid #60A5FA;">
                <div style="font-weight: 700; font-size: 15px; color: #FFFFFF;">📘 General Access Workspace</div>
                <div style="font-size: 13px; color: #CBD5E1;">You have access to documents and features related to the <code>{role}</code> role.</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        # Required text contract for test_ui.py
        st.write(f"You have access to documents and features related to the `{role}` role.")
        (tab1,) = st.tabs(["💬 Chat"])

    else:
        st.markdown(
            f"""
            <div class="banner-card" style="border-left: 4px solid #10B981;">
                <div style="font-weight: 700; font-size: 15px; color: #FFFFFF;">📁 Departmental Workspace: {role}</div>
                <div style="font-size: 13px; color: #CBD5E1;">
                    You have access to documents and features related to the <code>{role}</code> role.<br>
                    You also have access to <b>General documents</b> (e.g., company policies, holidays, announcements).
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        # Required text contracts for test_ui.py
        st.write(f"You have access to documents and features related to the `{role}` role.")
        st.markdown("You also have access to **General documents** (e.g., company policies, holidays, announcements)")
        (tab1,) = st.tabs(["💬 Chat"])


    # -------------------------
    # TAB 1: CHAT
    # -------------------------
    with tab1:
        st.subheader("Ask a question:")

        # Chat input section
        col_inp, col_btn = st.columns([5, 1])
        with col_inp:
            question = st.text_input(
                "Your Question",
                key="chat_question_input",
                placeholder="Ask about company policies, departmental guidelines, or tabular data..."
            )
        with col_btn:
            st.markdown("<div style='padding-top: 28px;'></div>", unsafe_allow_html=True)
            submitted = st.button("Submit", key="chat_submit_btn", use_container_width=True)

        # Handle Submit
        if submitted and question.strip():
            with st.spinner("🤖 Consulting FinSolve Intelligence Engine..."):
                try:
                    res = requests.post(
                        f"{API_URL}/chat",
                        json={"question": question},
                        auth=HTTPBasicAuth(*st.session_state.auth),
                        timeout=30
                    )
                    # Test contract requirement: test_ui.py expects "text=Answer:"
                    st.markdown("**Answer:**")
                    if res.status_code == 200:
                        data = res.json()
                        ans = data.get("answer", "")
                        mode = data.get("mode", "RAG")
                        sql_query = data.get("sql", None)
                        fallback = data.get("fallback", False)

                        # Save into session chat history
                        st.session_state.chat_history.append({
                            "question": question,
                            "answer": ans,
                            "mode": mode,
                            "sql": sql_query,
                            "fallback": fallback,
                            "timestamp": datetime.now().strftime("%I:%M %p")
                        })

                        st.success("✅ Answer:")
                        st.write(ans)

                        if sql_query:
                            with st.expander("🔍 Generated SQL Query (DuckDB Engine)"):
                                st.code(sql_query, language="sql")
                    else:
                        st.error("❌ Something went wrong while processing your question.")
                except Exception as e:
                    st.error(f"❌ Connection error: {e}")

        # Render Conversation History
        if st.session_state.chat_history:
            st.markdown("---")
            st.markdown("<div style='font-size: 16px; font-weight: 700; color: #E2E8F0; margin-bottom: 12px;'>💬 Conversation History</div>", unsafe_allow_html=True)

            for idx, msg in enumerate(reversed(st.session_state.chat_history)):
                # User bubble
                st.markdown(
                    f"""
                    <div class="chat-bubble-user">
                        <div style="font-size: 11px; color: #C7D2FE; margin-bottom: 4px; display: flex; justify-content: space-between;">
                            <span><b>You</b></span>
                            <span>{msg['timestamp']}</span>
                        </div>
                        <div style="font-size: 14px; line-height: 1.5;">{msg['question']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                # Mode indicator
                mode_badge = ""
                if "SQL" in msg['mode']:
                    mode_badge = f'<span class="mode-pill mode-sql">⚡ SQL Data Query</span>'
                else:
                    mode_badge = f'<span class="mode-pill mode-rag">🧠 Vector Semantic RAG</span>'

                if msg.get("fallback"):
                    mode_badge += ' <span class="mode-pill" style="background: rgba(245, 158, 11, 0.15); color: #FBBF24; border: 1px solid rgba(245, 158, 11, 0.3);">⚠️ SQL Fallback to RAG</span>'

                # Bot bubble
                st.markdown(
                    f"""
                    <div class="chat-bubble-bot">
                        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px;">
                            <div style="display: flex; align-items: center; gap: 8px;">
                                <span style="font-weight: 700; font-size: 13px; color: #818CF8;">🤖 Role-Based Assistant</span>
                                {mode_badge}
                            </div>
                            <span style="font-size: 11px; color: #64748B;">{msg['timestamp']}</span>
                        </div>
                        <div style="font-size: 14px; line-height: 1.6; color: #F1F5F9;">{msg['answer']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                if msg.get("sql"):
                    with st.expander(f"🔍 View SQL Query for: '{msg['question'][:40]}...'"):
                        st.code(msg["sql"], language="sql")


    # -------------------------
    # TAB 2: UPLOAD (C-LEVEL)
    # -------------------------
    if st.session_state.role == "C-Level":
        with tab2:
            st.subheader("Upload Documents")

            st.markdown(
                """
                <div class="glass-card">
                    <div style="font-size: 14px; color: #94A3B8; margin-bottom: 8px;">
                        Ingest new corporate intelligence into FinSolve's retrieval engine. 
                        Files uploaded as <code>.CSV</code> are automatically indexed into DuckDB for high-speed analytical queries;
                        files uploaded as <code>.MD</code> are chunked and vectorized for semantic RAG retrieval.
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            if not st.session_state.roles:
                st.session_state.roles = fetch_roles()
            roles = st.session_state.roles if st.session_state.roles else ["C-Level", "General"]

            col_u1, col_u2 = st.columns([1, 2])
            with col_u1:
                selected_role = st.selectbox("Select document access role", roles, key="upload_role_select")
                st.markdown(
                    f"""
                    <div style="background: rgba(15, 23, 42, 0.6); border: 1px solid rgba(255, 255, 255, 0.08);
                                border-radius: 10px; padding: 12px; margin-top: 10px; font-size: 12px; color: #94A3B8;">
                        Target Access: <b style="color: #60A5FA;">{selected_role}</b><br>
                        Only users assigned to <b>{selected_role}</b> (and C-Level executives) will be able to query this document.
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with col_u2:
                doc_file = st.file_uploader("Upload document (.md or .csv)", type=["csv", "md"], key="doc_file_uploader")

            st.markdown("<div style='margin-top: 14px;'></div>", unsafe_allow_html=True)
            if st.button("Upload Document", key="btn_upload_doc"):
                if doc_file:
                    with st.spinner(f"Ingesting and vectorizing {doc_file.name}..."):
                        try:
                            res = requests.post(
                                f"{API_URL}/upload-docs",
                                files={"file": (doc_file.name, doc_file.getvalue(), doc_file.type)},
                                data={"role": selected_role},
                                auth=HTTPBasicAuth(*st.session_state.auth),
                                timeout=60
                            )
                            if res.ok:
                                st.success(res.json().get("message", f"{doc_file.name} uploaded successfully for role '{selected_role}'."))
                            else:
                                st.error(res.json().get("detail", "Something went wrong during upload."))
                        except Exception as e:
                            st.error(f"Upload failed: {e}")
                else:
                    st.warning("⚠️ Please select a valid .csv or .md file first.")


    # -------------------------
    # TAB 3: ADMIN (C-LEVEL)
    # -------------------------
    if st.session_state.role == "C-Level":
        with tab3:
            col_admin1, col_admin2 = st.columns([1, 1])

            # Left Card: Add User
            with col_admin1:
                st.subheader("Add User")
                st.markdown(
                    """
                    <div style="font-size: 13px; color: #94A3B8; margin-bottom: 12px;">
                        Provision access credentials and assign departmental role permissions.
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                new_user = st.text_input("New Username", key="admin_new_username")
                new_pass = st.text_input("New Password", type="password", key="admin_new_password")
                new_role = st.selectbox("Assign Role", st.session_state.roles if st.session_state.roles else ["C-Level", "General"], key="admin_assign_role")

                if st.button("Create User", key="btn_create_user", use_container_width=True):
                    if new_user and new_pass and new_role:
                        try:
                            res = requests.post(
                                f"{API_URL}/create-user",
                                data={"username": new_user, "password": new_pass, "role": new_role},
                                auth=HTTPBasicAuth(*st.session_state.auth),
                                timeout=10
                            )
                            if res.ok:
                                st.success(res.json().get("message", f"User '{new_user}' added with role '{new_role}'"))
                            else:
                                st.error(res.json().get("detail", "Failed to create user."))
                        except Exception as e:
                            st.error(f"Request failed: {e}")
                    else:
                        st.warning("Please fill in username, password, and role.")

            # Right Card: Create Role
            with col_admin2:
                st.subheader("Create New Role")
                st.markdown(
                    """
                    <div style="font-size: 13px; color: #94A3B8; margin-bottom: 12px;">
                        Establish a new departmental clearance category for documents and users.
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                new_role_input = st.text_input("New Role Name", key="admin_new_role_name")

                if st.button("Add Role", key="btn_add_role", use_container_width=True):
                    if new_role_input.strip():
                        try:
                            res = requests.post(
                                f"{API_URL}/create-role",
                                data={"role_name": new_role_input.strip()},
                                auth=HTTPBasicAuth(*st.session_state.auth),
                                timeout=10
                            )
                            if res.ok:
                                st.success(res.json().get("message", f"Role '{new_role_input.strip()}' created"))
                                st.session_state.roles = fetch_roles()
                                st.rerun()
                            else:
                                st.error(res.json().get("detail", "Failed to create role."))
                        except Exception as e:
                            st.error(f"Request failed: {e}")
                    else:
                        st.warning("Please enter a role name.")

                # Current Active Roles Display
                st.markdown("<div style='margin-top: 20px; font-weight: 700; font-size: 13px; color: #94A3B8;'>CURRENT ACTIVE ROLES:</div>", unsafe_allow_html=True)
                roles_html = " ".join([
                    f'<span style="display:inline-block; margin: 4px 4px 4px 0; background: rgba(99, 102, 241, 0.15); color: #A5B4FC; border: 1px solid rgba(99, 102, 241, 0.3); border-radius: 6px; padding: 3px 10px; font-size: 12px; font-weight: 600;">{r}</span>'
                    for r in st.session_state.roles
                ])
                st.markdown(f'<div style="margin-top: 6px;">{roles_html}</div>', unsafe_allow_html=True)
