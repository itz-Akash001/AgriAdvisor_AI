import hashlib
import hmac
import os
import secrets
import time
from pathlib import Path

import streamlit as st

from crop_data import crop_data
from database import (
    init_db, create_user, get_user, list_documents, delete_document,
    save_feedback, get_feedback_stats, save_search,
    get_search_history, clear_search_history,
)
from rag_engine import ingest_upload, retrieve, build_grounded_answer

BASE_DIR = Path(__file__).parent
KB_DIR = BASE_DIR / "data" / "knowledge_base"
KB_DIR.mkdir(parents=True, exist_ok=True)

st.set_page_config(page_title="AgriAdvisor AI | Smart Farming", page_icon="🌱", layout="wide")
init_db()

ADMIN_USERNAME = os.getenv("AGRIADMIN_USERNAME", "")
ADMIN_PASSWORD = os.getenv("AGRIADMIN_PASSWORD", "")
try:
    ADMIN_USERNAME = st.secrets.get("AGRIADMIN_USERNAME", ADMIN_USERNAME)
    ADMIN_PASSWORD = st.secrets.get("AGRIADMIN_PASSWORD", ADMIN_PASSWORD)
except Exception:
    pass

for key, default in {
    "auth_role": None, "auth_username": None, "upload_widget_version": 0,
    "last_result": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');
:root{--forest:#123b27;--leaf:#397a35;--cream:#f6f8f1;--ink:#203329;--muted:#526653;--line:#d9e3d5}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif;color:var(--ink)}.stApp{background:var(--cream);color:var(--ink)}
/* Strong, consistent text contrast across Streamlit pages and widgets. */
.stApp, .stApp p, .stApp label, .stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stCaptionContainer"]{color:#203329}
.stApp label, .stApp [data-testid="stWidgetLabel"] p{color:#203329!important;font-weight:600!important}
.stApp h1,.stApp h2,.stApp h3,.stApp h4{color:#fff!important;background:#123b27!important;padding:.35rem .65rem!important;border-radius:8px!important;display:block!important}
.stApp [data-testid="stCaptionContainer"]{color:#526653!important}
.stApp input,.stApp textarea,.stApp [data-baseweb="select"]>div{color:#203329!important;background:#fff!important}
.stApp input::placeholder,.stApp textarea::placeholder{color:#68796c!important;opacity:1}
.stApp [data-testid="stMetricValue"],.stApp [data-testid="stMetricLabel"]{color:#123b27!important}
[data-testid="stAppViewContainer"] .main .block-container{max-width:1280px;padding-top:2rem!important;padding-bottom:3rem!important}
h1,h2,h3{color:#fff!important;background:var(--forest);letter-spacing:-.02em;padding:.35rem .65rem;border-radius:8px}h1,h2{font-family:'Playfair Display',serif}
[data-testid="stMetric"]{background:#fff;border:1px solid var(--line);padding:1rem;border-radius:16px}
div.stButton>button,div.stFormSubmitButton>button{border-radius:10px;font-weight:700;min-height:2.6rem}
div.stButton>button[kind="primary"],div.stFormSubmitButton>button[kind="primary"]{background:var(--forest)!important;color:#fff!important;border-color:var(--forest)!important}
div.stButton>button[kind="primary"] *,div.stFormSubmitButton>button[kind="primary"] *{color:#fff!important;-webkit-text-fill-color:#fff!important;opacity:1!important}
div.stButton>button[kind="primary"]:disabled,div.stFormSubmitButton>button[kind="primary"]:disabled{background:#123b27!important;color:#fff!important;-webkit-text-fill-color:#fff!important;opacity:1!important;cursor:not-allowed}
div.stButton>button[kind="primary"]:disabled p,div.stButton>button[kind="primary"]:disabled span,div.stButton>button[kind="primary"]:disabled div{color:#fff!important;-webkit-text-fill-color:#fff!important;opacity:1!important}
.app-header{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;background:#fff;border:1px solid var(--line);border-radius:18px;padding:18px 24px;margin-bottom:24px}
.brand-name{color:var(--forest);font-size:1.55rem;font-weight:800}.brand-ai{color:var(--leaf)}.brand-tagline,.header-meta{color:#526650;font-size:.78rem;letter-spacing:.08em;margin-top:3px}
.hero{border-radius:23px;padding:3rem;color:#fff;background:linear-gradient(90deg,#082718f0,#08271870),url('https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=1800&q=85') center/cover;min-height:260px;display:flex;flex-direction:column;justify-content:center}
.hero h1{color:white!important;font-family:'DM Sans',sans-serif;font-size:clamp(2.2rem,5vw,3.6rem);margin:.7rem 0}.hero p{color:#f1f5ec;max-width:680px;line-height:1.7}
.feature-card,.content-box{background:#fff;border:1px solid var(--line);border-radius:16px;padding:1.2rem;margin:.5rem 0 1rem;color:#111!important}.feature-card p,.content-box p,.feature-card li,.content-box li,.muted{color:#111!important}.feature-card h1,.feature-card h2,.feature-card h3,.content-box h1,.content-box h2,.content-box h3{color:#fff!important;background:#123b27!important}footer{visibility:hidden}
.login-wrap{max-width:1100px;margin:3vh auto;background:rgba(255,255,255,.97);backdrop-filter:blur(10px);border:1px solid rgba(255,255,255,.85);border-radius:24px;padding:2rem;box-shadow:0 18px 55px #102b1c45;color:#203329!important}.login-wrap h1,.login-wrap h2{color:#fff!important;background:#123b27!important;padding:.4rem .7rem!important;border-radius:8px!important}.login-wrap h3{color:#111!important;background:#fff!important;padding:.35rem .5rem!important;border-radius:8px!important}.login-wrap p,.login-wrap label,.login-wrap [data-testid="stWidgetLabel"] p{color:#111!important}.login-wrap [data-baseweb="tab"] button{color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;font-weight:700!important;text-shadow:0 1px 3px rgba(0,0,0,.9)!important;opacity:1!important}.login-wrap [data-baseweb="tab"] button *, .login-wrap [data-baseweb="tab"] [data-testid="stMarkdownContainer"], .login-wrap [data-baseweb="tab"] p, .login-wrap [data-baseweb="tab"] span{color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;opacity:1!important;text-shadow:0 1px 3px rgba(0,0,0,.9)!important}.login-wrap [role="tab"], .login-wrap [role="tab"] *{color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;opacity:1!important;text-shadow:0 1px 3px rgba(0,0,0,.9)!important}.login-wrap input{background:#fff!important;color:#172d20!important;border:1px solid #b8c9b8!important}.login-wrap input::placeholder{color:#657568!important}.login-screen{background:linear-gradient(120deg,rgba(5,35,19,.58),rgba(16,66,34,.28)),url('https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=2000&q=90') center/cover fixed;min-height:100vh;padding:2rem 1rem;border-radius:18px}.login-screen h1,.login-screen h3{color:#fff!important;background:#123b27!important;padding:.4rem .7rem!important;border-radius:8px!important}

/* Ensure User Login / Admin Login tab labels are readable on the farm background */
.stTabs [data-baseweb="tab"],
.stTabs [data-baseweb="tab"] *,
.stTabs button[role="tab"],
.stTabs button[role="tab"] *,
div[data-testid="stTabs"] button,
div[data-testid="stTabs"] button * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    opacity: 1 !important;
    text-shadow: 0 1px 3px rgba(0, 0, 0, 0.75) !important;
}
.stTabs [data-baseweb="tab"][aria-selected="true"],
.stTabs [data-baseweb="tab"][aria-selected="true"] * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    font-weight: 700 !important;
}
.stTabs [data-baseweb="tab-highlight"] {
    background-color: #d43b4b !important;
}


/* Final override: both login tabs must remain white in active and inactive states */
.login-wrap div[data-testid="stTabs"] button[role="tab"],
.login-wrap div[data-testid="stTabs"] button[role="tab"] *,
.login-wrap div[data-baseweb="tab-list"] button,
.login-wrap div[data-baseweb="tab-list"] button *,
.login-wrap button[role="tab"] p,
.login-wrap button[role="tab"] span {
    color: #fff !important;
    -webkit-text-fill-color: #fff !important;
    opacity: 1 !important;
    text-shadow: 0 1px 4px rgba(0,0,0,.95) !important;
}

</style>
""", unsafe_allow_html=True)


def password_digest(password: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 310_000)


def logout():
    for key in ("auth_role", "auth_username", "last_result", "open_admin_dashboard", "main_navigation"):
        st.session_state.pop(key, None)
    st.rerun()


def render_login():
    st.markdown('<div class="login-wrap">', unsafe_allow_html=True)
    st.markdown("<div style='text-align:center'><div style='font-size:3rem'>🌱</div><h1 style='margin-bottom:0'>AgriAdvisor AI</h1><p style='color:#718071'>SMARTER FARMING • BETTER DECISIONS</p><h3>Welcome! Sign in to continue</h3></div>", unsafe_allow_html=True)
    # Force Streamlit/BaseWeb tab labels to white. Streamlit's tab button itself
    # carries data-baseweb="tab" (it is not a child of that element).
    st.markdown("""
    <style>
    button[data-baseweb="tab"],
    button[data-baseweb="tab"] *,
    [data-testid="stTabs"] button,
    [data-testid="stTabs"] button *,
    [role="tab"],
    [role="tab"] *,
    [data-baseweb="tab-list"] *,
    [data-baseweb="tab-panel"] ~ * {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        opacity: 1 !important;
        font-weight: 700 !important;
        text-shadow: 0 1px 4px #000000 !important;
    }
    button[data-baseweb="tab"] p,
    button[data-baseweb="tab"] span,
    button[data-baseweb="tab"] div {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        opacity: 1 !important;
    }
    </style>
    """, unsafe_allow_html=True)
    user_tab, admin_tab = st.tabs(["👨‍🌾 User Login", "🛡️ Admin Login"])
    with user_tab:
        login_col, signup_col = st.columns(2)
        with login_col:
            st.markdown('<h3 style="color:#111!important;background:#fff!important;padding:.35rem .5rem;border-radius:8px">User Login</h3>', unsafe_allow_html=True)
            with st.form("user_login_form"):
                username = st.text_input("Username", key="user_login_name")
                password = st.text_input("Password", type="password", key="user_login_password")
                submitted = st.form_submit_button("Login as User", type="primary", use_container_width=True)
            if submitted:
                record = get_user(username) if username.strip() else None
                if record and hmac.compare_digest(password_digest(password, record["password_salt"]), record["password_hash"]):
                    st.session_state.auth_role = "user"
                    st.session_state.auth_username = record["username"]
                    st.rerun()
                else:
                    st.error("Incorrect username or password.")
        with signup_col:
            st.markdown('<h3 style="color:#111!important;background:#fff!important;padding:.35rem .5rem;border-radius:8px">Create User Account</h3>', unsafe_allow_html=True)
            with st.form("user_signup_form"):
                st.text_input("Choose username", key="new_user_name")
                st.text_input("Choose password", type="password", key="new_user_password")
                st.text_input("Confirm password", type="password", key="confirm_user_password")
                st.form_submit_button("Create Account", use_container_width=True, on_click=handle_user_signup)
            if st.session_state.get("signup_feedback"):
                feedback_type, feedback_message = st.session_state.pop("signup_feedback")
                if feedback_type == "success":
                    st.success(feedback_message)
                else:
                    st.error(feedback_message)
    with admin_tab:
        st.markdown('<h3 style="color:#111!important;background:#fff!important;padding:.35rem .5rem;border-radius:8px">Administrator Login</h3>', unsafe_allow_html=True)
        st.caption("Administrator credentials are configured by the project owner.")
        with st.form("admin_login_form"):
            admin_name = st.text_input("Admin username")
            admin_pass = st.text_input("Admin password", type="password")
            admin_submit = st.form_submit_button("Login as Admin", type="primary", use_container_width=True)
        if admin_submit:
            if not ADMIN_USERNAME or not ADMIN_PASSWORD:
                st.error("Admin credentials are not configured. Set AGRIADMIN_USERNAME and AGRIADMIN_PASSWORD before starting Streamlit.")
            elif hmac.compare_digest(admin_name, ADMIN_USERNAME) and hmac.compare_digest(admin_pass, ADMIN_PASSWORD):
                st.session_state.auth_role = "admin"
                st.session_state.auth_username = ADMIN_USERNAME
                st.rerun()
            else:
                st.error("Invalid administrator username or password.")
    st.markdown('</div>', unsafe_allow_html=True)



def handle_user_signup():
    username = st.session_state.get("new_user_name", "").strip()
    password = st.session_state.get("new_user_password", "")
    confirmation = st.session_state.get("confirm_user_password", "")

    try:
        if len(username) < 3:
            st.session_state.signup_feedback = ("error", "Username must contain at least 3 characters.")
        elif len(password) < 8:
            st.session_state.signup_feedback = ("error", "Password must contain at least 8 characters.")
        elif password != confirmation:
            st.session_state.signup_feedback = ("error", "Passwords do not match.")
        elif get_user(username):
            st.session_state.signup_feedback = ("error", "That username is already registered.")
        else:
            salt = secrets.token_bytes(16)
            create_user(username, salt, password_digest(password, salt))
            st.session_state.signup_feedback = ("success", "Account created. You can now log in.")
    except Exception:
        st.session_state.signup_feedback = ("error", "Could not create the account. Try another username.")
    finally:
        # Clear the signup fields after every submission, including duplicate-name
        # and validation errors, so passwords are never left visible in the form.
        st.session_state["new_user_name"] = ""
        st.session_state["new_user_password"] = ""
        st.session_state["confirm_user_password"] = ""


if not st.session_state.auth_role:
    st.markdown("""
    <style>
    .stApp {
      background: linear-gradient(120deg,rgba(5,35,19,.72),rgba(16,66,34,.42)),
      url('https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=2200&q=90') center/cover fixed;
    }
    [data-testid="stAppViewContainer"], [data-testid="stHeader"] { background: transparent; }
    [data-testid="stMainBlockContainer"] { padding-top: 2rem; }
    
/* Login screen: Streamlit renders widgets outside the surrounding markdown
   wrapper, so target the actual app DOM rather than relying on .login-wrap. */
[data-testid="stAppViewContainer"] [data-baseweb="tab"] button,
[data-testid="stAppViewContainer"] [data-baseweb="tab"] button *,
[data-testid="stAppViewContainer"] label,
[data-testid="stAppViewContainer"] [data-testid="stWidgetLabel"] *,
[data-testid="stAppViewContainer"] [data-testid="stCaptionContainer"] *,
[data-testid="stAppViewContainer"] .stMarkdown p,
[data-testid="stAppViewContainer"] h3,
[data-testid="stAppViewContainer"] h3[style] {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    font-weight: 700 !important;
    text-shadow: 0 1px 3px rgba(0,0,0,.95) !important;
}
[data-testid="stAppViewContainer"] h3,
[data-testid="stAppViewContainer"] h3[style] {
    background: #123b27 !important;
    border-radius: 8px !important;
    padding: .4rem .65rem !important;
}
[data-testid="stAppViewContainer"] [data-baseweb="tab"] button {
    opacity: 1 !important;
}
[data-testid="stAppViewContainer"] input {
    color: #172d20 !important;
    -webkit-text-fill-color: #172d20 !important;
    background: #ffffff !important;
    text-shadow: none !important;
}
/* Retain the wrapper rules as a fallback for Streamlit versions that nest it. */
.login-wrap [data-baseweb="tab"] button,
.login-wrap [data-baseweb="tab"] button p,
.login-wrap [data-baseweb="tab"] button div,
.login-wrap label,
.login-wrap [data-testid="stWidgetLabel"] p,
.login-wrap [data-testid="stCaptionContainer"],
.login-wrap [data-testid="stCaptionContainer"] p,
.login-wrap .stMarkdown p {
    color: #ffffff !important;
    font-weight: 600 !important;
    text-shadow: 0 1px 3px rgba(0,0,0,.9) !important;
}
.login-wrap input {
    color: #172d20 !important;
    background: #ffffff !important;
    text-shadow: none !important;
}
.login-wrap div.stFormSubmitButton > button[kind="primary"] {
    color: #ffffff !important;
    font-weight: 700 !important;
}
.login-wrap div.stFormSubmitButton > button:not([kind="primary"]) {
    color: #172d20 !important;
    font-weight: 700 !important;
}


/* Keep upload actions visibly labelled on the agricultural background. */
.stApp [data-testid="stButton"] button,
.stApp [data-testid="stFormSubmitButton"] button {
    color: #ffffff !important;
    font-weight: 700 !important;
    opacity: 1 !important;
}
.stApp [data-testid="stButton"] button:disabled {
    color: #ffffff !important;
    opacity: .78 !important;
}

</style>
    """, unsafe_allow_html=True)
    render_login()
    st.stop()

role = st.session_state.auth_role
username = st.session_state.auth_username
history_key = f"account:{username.casefold()}"

with st.sidebar:
    st.markdown("## 🌱 AgriAdvisor AI")
    st.caption("Evidence-grounded crop knowledge")
    st.success(f"{role.title()} signed in: {username}")
    st.divider()
    pages = ["Home", "AI Advisor", "Upload Documents", "My Search History", "Crop Library", "About"]
    if role == "admin":
        pages.append("Admin Dashboard")
    page = st.radio("Navigation", pages, key="main_navigation")
    st.divider()
    if st.button("Log out", use_container_width=True):
        logout()
    st.caption("Educational prototype • Verify critical farming decisions with local experts")

# A subtle agricultural photograph is used on every authenticated page.
# The translucent overlay keeps text, forms and tables readable.
page_backgrounds = {
    "Home": "photo-1500382017468-9049fed747ef",
    "AI Advisor": "photo-1499529112087-3cb3b73cec95",
    "Upload Documents": "photo-1500382017468-9049fed747ef",
    "My Search History": "photo-1470252649378-9c29740c9fa8",
    "Crop Library": "photo-1464226184884-fa280b87c399",
    "About": "photo-1500382017468-9049fed747ef",
    "Admin Dashboard": "photo-1500382017468-9049fed747ef",
}
background_id = page_backgrounds.get(page, "photo-1500382017468-9049fed747ef")
st.markdown(f"""
<style>
.stApp {{
  background: linear-gradient(rgba(246,248,241,.78),rgba(246,248,241,.84)),
  url('https://images.unsplash.com/{background_id}?auto=format&fit=crop&w=2000&q=85') center/cover fixed;
}}
[data-testid="stAppViewContainer"], [data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stSidebar"] {{ background: rgba(250,252,247,.97); }}
[data-testid="stVerticalBlockBorderWrapper"] {{ background: rgba(255,255,255,.96); color: #111 !important; }}
[data-testid="stVerticalBlockBorderWrapper"] p, [data-testid="stVerticalBlockBorderWrapper"] li, [data-testid="stVerticalBlockBorderWrapper"] label, [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] {{ color: #111 !important; }}
[data-testid="stVerticalBlockBorderWrapper"] h1, [data-testid="stVerticalBlockBorderWrapper"] h2, [data-testid="stVerticalBlockBorderWrapper"] h3, [data-testid="stVerticalBlockBorderWrapper"] h4 {{ color: #fff !important; background: #123b27 !important; }}
.stApp, .stApp p, .stApp label, .stApp [data-testid="stMarkdownContainer"] {{ color: #203329; }}
.stApp h1, .stApp h2, .stApp h3, .stApp h4 {{ color: #fff !important; background: #123b27 !important; padding: .35rem .65rem !important; border-radius: 8px !important; }}
.stApp [data-testid="stWidgetLabel"] p {{ color: #203329 !important; font-weight: 600; }}
.stApp [data-testid="stCaptionContainer"] {{ color: #526653 !important; }}
.stApp input, .stApp textarea, .stApp [data-baseweb="select"] > div {{ color: #203329 !important; background: #fff !important; }}
</style>
""", unsafe_allow_html=True)

st.markdown("""<div class="app-header"><div><div class="brand-name">🌱 AgriAdvisor <span class="brand-ai">AI</span></div><div class="brand-tagline">SMARTER FARMING • BETTER DECISIONS</div></div><div class="header-meta">GENAI&nbsp; • &nbsp;RAG&nbsp; • &nbsp;AGRICULTURE</div></div>""", unsafe_allow_html=True)

if page == "Home":
    docs = list_documents()
    st.markdown("""<section class="hero"><div>AGRICULTURE • KNOWLEDGE • INNOVATION</div><h1>Grow smarter.<br>Farm with confidence.</h1><p>Explore crop information and ask questions using an evidence-grounded agricultural knowledge assistant.</p></section>""", unsafe_allow_html=True)
    a,b,c = st.columns(3)
    a.metric("Crop profiles", len(crop_data)); b.metric("Uploaded documents", len(docs)); c.metric("Knowledge chunks", sum(d["chunk_count"] for d in docs))
    st.subheader("Explore AgriAdvisor AI")
    x,y,z = st.columns(3)
    with x: st.markdown('<div class="feature-card"><h3>🌾 Crop Library</h3><p>Explore growing seasons, suitable soil, cultivation methods and common crop problems.</p></div>', unsafe_allow_html=True)
    with y: st.markdown('<div class="feature-card"><h3>🤖 AI Advisor</h3><p>Ask agricultural questions and receive answers based on retrieved knowledge sources.</p></div>', unsafe_allow_html=True)
    with z: st.markdown('<div class="feature-card"><h3>📚 Upload Documents</h3><p>Upload trusted agricultural PDF, DOCX and TXT references.</p></div>', unsafe_allow_html=True)

elif page == "AI Advisor":
    st.title("🤖 AI Crop Advisor")
    st.write("Ask a question. The system searches uploaded, indexed agricultural documents.")
    with st.form("question_form", clear_on_submit=True):
        c1,c2,c3 = st.columns(3)
        with c1: crop = st.selectbox("Crop", ["Not specified"] + list(crop_data.keys()))
        with c2: district = st.text_input("District / location", placeholder="e.g. Nadia, West Bengal")
        with c3: language = st.selectbox("Answer language", ["English", "বাংলা", "हिन्दी"])
        question = st.text_area("Your agricultural question", placeholder="Example: What are common symptoms of late blight in potato?")
        submitted = st.form_submit_button("Search knowledge and answer", type="primary", use_container_width=True)
    if submitted:
        if not question.strip():
            st.warning("Please enter a question.")
        else:
            query = f"{crop}. {district}. {question}" if crop != "Not specified" else f"{district}. {question}"
            with st.spinner("Searching uploaded agricultural documents..."):
                hits = retrieve(query, top_k=5)
                time.sleep(.05)
                answer, band, reason = build_grounded_answer(question, hits, language)
            save_search(history_key, crop, district, language, question, answer, band)
            st.session_state.last_result = {"question":question,"answer":answer,"hits":hits,"band":band,"reason":reason}
    if st.session_state.last_result:
        result = st.session_state.last_result
        st.subheader("Advisory response")
        if result["band"] == "Low": st.warning(f"Evidence level: {result['band']} — {result['reason']}")
        else: st.success(f"Evidence level: {result['band']} — based on retrieved passages.")
        st.markdown(result["answer"])
        st.markdown("#### Retrieved source passages")
        for i,hit in enumerate(result["hits"],1):
            with st.expander(f"[{i}] {hit.get('title','Untitled')} • {hit.get('source','Unknown')} • page {hit.get('page','N/A')}"):
                st.write(hit.get("text","No passage text available."))
        if result["hits"]:
            f1,f2=st.columns(2)
            with f1:
                if st.button("👍 Helpful",use_container_width=True): save_feedback(result["question"],"helpful"); st.success("Feedback saved.")
            with f2:
                if st.button("👎 Not helpful",use_container_width=True): save_feedback(result["question"],"not_helpful"); st.info("Feedback saved.")
    st.warning("Safety: Verify crop disease and plant-protection decisions with a qualified local agricultural expert.")

elif page == "Upload Documents":
    st.title("📚 Upload Agricultural Documents")
    st.write("This upload page is available to both signed-in users and administrators.")
    st.info("Supported formats: PDF, DOCX and TXT. Every successful upload is stored, indexed automatically and made available to the AI Advisor immediately. No review or activation step is required.")
    upload_key = f"document_upload_{st.session_state.upload_widget_version}"
    uploads = st.file_uploader("Choose agricultural documents", type=["pdf", "docx", "txt"], accept_multiple_files=True, key=upload_key)
    if st.button("📤 Upload Documents", key="upload_documents_submit", type="primary", disabled=not uploads, use_container_width=True):
        successful, failed = [], []
        progress = st.progress(0)
        for i, uploaded in enumerate(uploads):
            try:
                result = ingest_upload(uploaded, KB_DIR)
                successful.append(f"{uploaded.name} ({result['chunks']} text chunks)")
            except Exception as exc:
                failed.append(f"{uploaded.name}: {exc}")
            progress.progress((i + 1) / len(uploads))
        st.session_state.upload_success = successful
        st.session_state.upload_errors = failed
        st.session_state.upload_widget_version += 1
        st.rerun()
    for item in st.session_state.pop("upload_success", []):
        st.success(f"Document uploaded successfully: {item}")
    for item in st.session_state.pop("upload_errors", []):
        st.error(f"Upload failed: {item}")
    st.caption("The upload field clears automatically after a successful submission. The document remains stored in the Knowledge Base.")

elif page == "My Search History":
    st.title("🕘 My Search History")
    st.caption("Your search history is linked to your user account and is available when you sign in again.")
    history = get_search_history(history_key)
    if not history: st.info("You have not searched anything yet.")
    else:
        st.write(f"**{len(history)}** recent searches")
        for item in history:
            label = f"{item['created_at']} · {item['crop'] or 'Crop not specified'} · {item['question']}"
            with st.expander(label):
                st.caption(f"Location: {item['district'] or 'Not specified'} · Language: {item['language']} · Evidence: {item['evidence_level']}")
                st.markdown(item["answer"])
        if st.button("Clear my search history"):
            clear_search_history(history_key)
            st.success("Your search history has been cleared.")
            st.rerun()

elif page == "Crop Library":
    st.title("🌾 Crop Library")
    f1,f2=st.columns(2)
    with f1:
        categories=["All categories"]+sorted({v.get("category","Other") for v in crop_data.values()})
        category=st.selectbox("Category",categories)
    with f2:
        search=st.text_input("Search crop",placeholder="Type a crop name")
    filtered=[name for name,info in crop_data.items() if search.lower() in name.lower() and (category=="All categories" or info.get("category")==category)]
    st.metric("Matching crops",len(filtered))
    if filtered:
        selected=st.selectbox("Select crop",filtered,format_func=lambda n:f"{crop_data[n].get('emoji','🌱')} {n}")
        info=crop_data[selected]
        st.subheader(f"{info.get('emoji','🌱')} {selected}")
        a,b=st.columns(2)
        with a: st.markdown("**Growing season**"); st.write(info.get("season","Not specified"))
        with b: st.markdown("**Suitable soil**"); st.write(info.get("soil","Not specified"))
        t1,t2,t3,t4=st.tabs(["Cultivation","Pests & diseases","Climate & water","Farmer tips"])
        with t1:
            for i,step in enumerate(info.get("steps",[]),1): st.write(f"{i}. {step}")
            st.markdown("**Varieties**"); st.write(info.get("varieties","Consult local extension services.")); st.markdown("**Sowing**"); st.write(info.get("sowing","Follow local crop calendar."))
        with t2:
            for problem in info.get("problems",[]): st.write("• "+problem)
            st.caption("Monitoring list only; not a diagnosis.")
        with t3: st.markdown("**Climate**"); st.write(info.get("climate","Not specified")); st.markdown("**Water**"); st.write(info.get("water","Not specified"))
        with t4:
            for tip in info.get("tips",[]): st.write("✓ "+tip)
    else: st.warning("No matching crop found.")

elif page == "About":
    st.title("About AgriAdvisor AI")
    st.write("AgriAdvisor AI is a Streamlit-based agricultural knowledge assistant with account login, document ingestion, hybrid retrieval and evidence-grounded answers.")
    st.info("Educational prototype. Scanned PDFs may need OCR. Confirm important crop decisions with local agricultural experts.")

elif page == "Admin Dashboard" and role == "admin":
    st.title("⚙️ Admin Dashboard")
    st.caption("Administrator-only document retrieval and deletion.")
    with st.expander("➕ Upload a new agricultural document", expanded=False):
        admin_uploads = st.file_uploader("Choose PDF, DOCX or TXT files", type=["pdf", "docx", "txt"], accept_multiple_files=True, key=f"admin_upload_{st.session_state.upload_widget_version}")
        if st.button("Upload selected documents", key="admin_upload_submit", type="primary", disabled=not admin_uploads):
            admin_ok, admin_errors = [], []
            for admin_file in admin_uploads:
                try:
                    result = ingest_upload(admin_file, KB_DIR)
                    admin_ok.append(f"{admin_file.name} ({result['chunks']} chunks)")
                except Exception as exc:
                    admin_errors.append(f"{admin_file.name}: {exc}")
            st.session_state.admin_upload_success = admin_ok
            st.session_state.admin_upload_errors = admin_errors
            st.session_state.upload_widget_version += 1
            st.rerun()
        for item in st.session_state.pop("admin_upload_success", []):
            st.success(f"Document uploaded successfully: {item}")
        for item in st.session_state.pop("admin_upload_errors", []):
            st.error(f"Upload failed: {item}")
    docs = list_documents()
    stats = get_feedback_stats()
    a,b,c = st.columns(3)
    a.metric("Uploaded documents", len(docs))
    b.metric("Knowledge chunks", sum(d["chunk_count"] for d in docs))
    c.metric("Feedback records", sum(stats.values()))
    st.subheader("Uploaded document inventory")
    if not docs:
        st.info("No documents have been uploaded yet. Users and admins can upload from the Upload Documents page.")
    for doc in docs:
        with st.container(border=True):
            left, right = st.columns([5,1])
            with left:
                st.markdown(f"**{doc['title']}**")
                st.caption(f"{doc['file_type'].upper()} · {doc['chunk_count']} chunks · Uploaded {doc['created_at']} · AI status: {doc['status']}")
                stored_file = Path(doc["path"])
                if stored_file.is_file():
                    mime = {"pdf":"application/pdf", "docx":"application/vnd.openxmlformats-officedocument.wordprocessingml.document", "txt":"text/plain"}.get(doc["file_type"], "application/octet-stream")
                    st.download_button("⬇️ Download document", data=stored_file.read_bytes(), file_name=doc["title"], mime=mime, key=f"download_{doc['id']}")
                else:
                    st.error("Stored file is missing. Check the data/knowledge_base folder.")
            with right:
                if st.button("Delete", key=f"delete_{doc['id']}", type="secondary"):
                    st.session_state.confirm_delete_id = doc["id"]
            if st.session_state.get("confirm_delete_id") == doc["id"]:
                st.warning(f"Permanently delete {doc['title']} and its indexed content?")
                yes,no = st.columns(2)
                with yes:
                    if st.button("Confirm delete", key=f"confirm_{doc['id']}", type="primary"):
                        stored_path = delete_document(doc["id"])
                        if stored_path:
                            try: Path(stored_path).unlink(missing_ok=True)
                            except OSError: pass
                        st.session_state.pop("confirm_delete_id", None)
                        st.success("Document deleted successfully.")
                        st.rerun()
                with no:
                    if st.button("Cancel", key=f"cancel_{doc['id']}"):
                        st.session_state.pop("confirm_delete_id", None)
                        st.rerun()
    st.subheader("Feedback summary")
    st.json(stats)

st.divider()
st.caption("AgriAdvisor AI • Evidence-grounded agricultural knowledge • Educational prototype")
