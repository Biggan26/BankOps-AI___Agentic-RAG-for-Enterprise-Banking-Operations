import streamlit as st
import requests
import uuid
import pandas as pd

# Set Page Config
st.set_page_config(
    page_title="BankOps AI — Copilot",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API Base URL
API_URL = "http://localhost:8000/api/v1"

# Initialize Session State
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())[:8].upper()
if "messages" not in st.session_state:
    st.session_state.messages = []
if "last_trace" not in st.session_state:
    st.session_state.last_trace = []
if "last_citations" not in st.session_state:
    st.session_state.last_citations = []
if "last_tools" not in st.session_state:
    st.session_state.last_tools = {}

# Custom CSS for styling
st.markdown("""
<style>
    .reportview-container { background: #f0f2f6; }
    .stChatInputContainer { padding-bottom: 20px; }
    .citation-box {
        background-color: #f1f8ff;
        border-left: 5px solid #0366d6;
        padding: 10px;
        margin: 5px 0;
        border-radius: 4px;
    }
    .trace-step {
        background-color: #f6f8fa;
        border-left: 3px solid #24292e;
        padding: 6px 12px;
        margin: 4px 0;
        font-family: monospace;
        font-size: 0.9em;
    }
    .tool-output {
        background-color: #fff8e1;
        border-left: 5px solid #ffb300;
        padding: 10px;
        border-radius: 4px;
        font-family: monospace;
    }
</style>
""", unsafe_allow_name=True)

# Sidebar layout
with st.sidebar:
    st.image("https://img.icons8.com/color/96/bank.png", width=80)
    st.title("BankOps AI")
    st.caption("Enterprise Copilot for Banking Support")
    st.divider()
    
    # Session Manager
    session_input = st.text_input("Active Session ID:", st.session_state.session_id)
    if session_input != st.session_state.session_id:
        st.session_state.session_id = session_input
        st.session_state.messages = []
        st.session_state.last_trace = []
        st.session_state.last_citations = []
        st.session_state.last_tools = {}
        
    if st.button("Reset Chat Session"):
        st.session_state.session_id = str(uuid.uuid4())[:8].upper()
        st.session_state.messages = []
        st.session_state.last_trace = []
        st.session_state.last_citations = []
        st.session_state.last_tools = {}
        st.rerun()

    st.divider()
    
    # User Role Config (RBAC tool testing)
    st.subheader("Operator Permissions")
    role_options = ["customer_support", "branch_operator", "fraud_analyst", "operations_manager", "admin"]
    selected_role = st.selectbox(
        "Select User Role:",
        options=role_options,
        index=0,
        help="Simulate banking operator roles to test tool permissions check constraints."
    )
    
    st.divider()
    
    # Quick Examples
    st.subheader("Sample Scenarios")
    examples = {
        "KYC Issue": "Customer C102 kyc has expired. What should we do?",
        "Lost Card": "Customer C102 lost their card. Block it.",
        "Failed payment": "Bob says UPI transfer TXN202 failed but account was debited.",
        "Complaint Escalation": "Case CASE-99999 has been pending for three days. Verify SLA.",
        "Fraud Alert": "Suspicious transaction detected. Escalate alert FRD-55555."
    }
    for label, text in examples.items():
        if st.button(label, use_container_width=True):
            # Simulate input injection
            st.session_state.query_injection = text
            st.rerun()

# Split Main UI into 2 columns (Chat | Observability panels)
col_chat, col_obs = st.columns([1.1, 0.9])

with col_chat:
    st.title("🏦 Banking Copilot Chat")
    st.caption("Ask questions or issue operations commands. The agent uses RAG and secure database tools.")
    
    # Render messages history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
            
    # Chat Input
    query = ""
    # Inject example query if clicked
    if "query_injection" in st.session_state:
        query = st.session_state.pop("query_injection")
    
    user_input = st.chat_input("Enter query here...", key="chat_input_val")
    if user_input:
        query = user_input
        
    if query:
        # User message
        st.session_state.messages.append({"role": "user", "content": query})
        with st.chat_message("user"):
            st.write(query)
            
        # Agent call spinner
        with st.chat_message("assistant"):
            with st.spinner("Agent thinking... invoking tools and RAG..."):
                try:
                    payload = {
                        "query": query,
                        "session_id": st.session_state.session_id,
                        "role": selected_role
                    }
                    res = requests.post(f"{API_URL}/chat", json=payload)
                    
                    if res.status_code == 200:
                        data = res.json()
                        answer = data["answer"]
                        
                        # Store trace details in session state for right panel
                        st.session_state.last_trace = data.get("trace", [])
                        st.session_state.last_citations = data.get("citations", [])
                        st.session_state.last_tools = data.get("tool_results", {})
                        
                        st.write(answer)
                        st.session_state.messages.append({"role": "assistant", "content": answer})
                        st.rerun()
                    else:
                        st.error(f"Error {res.status_code}: {res.json().get('detail', 'Unknown error')}")
                except Exception as e:
                    st.error(f"Failed to connect to API backend: {e}. Make sure FastAPI is running on port 8000.")

with col_obs:
    st.title("📊 Observability & System Status")
    
    tab_trace, tab_rag, tab_db, tab_lookup = st.tabs([
        "🕵️ Agent Trace",
        "📖 RAG Policies",
        "🗄️ Tool Output",
        "🔍 SQL Lookup"
    ])
    
    with tab_trace:
        st.subheader("Orchestrator Execution Trace")
        st.caption("Steps executed during the last agent reasoning turn:")
        if st.session_state.last_trace:
            for step in st.session_state.last_trace:
                st.markdown(
                    f"<div class='trace-step'><b>[{step['step'].upper()}]</b>: {step['description']}</div>",
                    unsafe_allow_name=True
                )
                if step.get("details"):
                    st.json(step["details"])
        else:
            st.info("No active trace logs. Send a chat message to track agent execution.")

    with tab_rag:
        st.subheader("Retrieved Policy Documents")
        st.caption("Standard Operating Procedures (SOPs) retrieved from Qdrant Vector Store:")
        if st.session_state.last_citations:
            for idx, cit in enumerate(st.session_state.last_citations):
                with st.expander(f"Reference [{idx+1}]: {cit['title']}"):
                    st.markdown(f"**Source File:** `{cit['source']}`")
                    st.markdown(f"<div class='citation-box'>{cit['snippet']}</div>", unsafe_allow_name=True)
        else:
            st.info("No retrieved policies. Policies show up when query matches KYC, card block, failed transaction, or playbooks.")

    with tab_db:
        st.subheader("Database Tools Results")
        st.caption("SQL query outputs and mutation statuses returned by tool registry calls:")
        if st.session_state.last_tools:
            st.json(st.session_state.last_tools)
        else:
            st.info("No database tools executed in the last turn.")

    with tab_lookup:
        st.subheader("Manual Operational Database Search")
        st.caption("Perform direct search checks against PostgreSQL database tables:")
        
        search_type = st.radio("Search Table:", ["Customer Profile", "Transaction Details", "Support Case"], horizontal=True)
        
        search_id = st.text_input("Enter ID (e.g., C102, TXN202, CASE-99999):").strip()
        
        if st.button("Query Database"):
            if not search_id:
                st.warning("Please enter a valid search ID.")
            else:
                with st.spinner("Fetching from DB..."):
                    try:
                        if search_type == "Customer Profile":
                            res = requests.get(f"{API_URL}/customers/{search_id}")
                        elif search_type == "Transaction Details":
                            res = requests.get(f"{API_URL}/transactions/{search_id}")
                        else:
                            res = requests.get(f"{API_URL}/cases/{search_id}")
                            
                        if res.status_code == 200:
                            st.success("Record found!")
                            st.json(res.json())
                        else:
                            st.error(f"Not found: {res.json().get('detail', 'Unknown error')}")
                    except Exception as e:
                        st.error(f"Error querying API: {e}")
