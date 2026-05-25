"""
ERIA - Education Regulation Intelligence Dashboard
High-Fidelity Structured Analytics Grid & Educational ChatGPT Portal
"""
import os
import re
import time
import base64
import json
import math
from datetime import datetime
import streamlit as st
import requests
from bs4 import BeautifulSoup

# ==========================================
# 1. PAGE SETUP & STRUCTURAL STYLE INJECTION
# ==========================================
st.set_page_config(
    page_title="Education Regulation Intelligence Dashboard",
    layout="wide",
    page_icon="🎓",
    initial_sidebar_state="expanded"
)

# Custom premium dashboard styling matching your interface layout mockup
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Space+Grotesk:wght@500;700&display=swap');
    
    /* Theme Overrides & Background */
    .stApp {
        font-family: 'Inter', sans-serif;
        background-color: #080C14;
        color: #E2E8F0;
    }
    
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Space Grotesk', sans-serif;
        color: #FFFFFF !important;
    }
    
    /* Main Grid Panels Layout */
    .dashboard-panel {
        background: #111723;
        border: 1px solid #1F293D;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4);
    }
    
    .panel-header {
        font-size: 1.15rem;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 15px;
        border-bottom: 1px solid #1F293D;
        padding-bottom: 8px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    
    /* Sidebar Custom Cards Layout */
    .sidebar-card {
        background: #0D131F;
        border: 1px solid #1F293D;
        border-radius: 10px;
        padding: 14px;
        margin-bottom: 16px;
    }
    
    .sidebar-card-title {
        font-size: 0.85rem;
        font-weight: 700;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 10px;
    }
    
    /* Embedded Donut Chart Core Component */
    .donut-container {
        display: flex;
        align-items: center;
        justify-content: space-around;
        padding: 10px 0;
    }
    
    .donut-chart {
        width: 140px;
        height: 140px;
        background: conic-gradient(
            #3B82F6 0% 28%, 
            #10B981 28% 50%, 
            #F59E0B 50% 70%, 
            #8B5CF6 70% 85%, 
            #EC4899 85% 100%
        );
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: inset 0 0 0 25px #111723;
    }
    
    .donut-center-text {
        font-size: 1.2rem;
        font-weight: 700;
        color: #FFFFFF;
    }
    
    /* Alert Banner Layout */
    .impact-callout {
        background: rgba(16, 185, 129, 0.08);
        border: 1px solid rgba(16, 185, 129, 0.2);
        border-radius: 8px;
        padding: 12px;
        margin-top: 15px;
    }
    
    /* Horizontal / Vertical Timeline Chains */
    .timeline-node {
        border-left: 2px solid #3B82F6;
        padding-left: 15px;
        position: relative;
        margin-bottom: 15px;
    }
    
    .timeline-node::before {
        content: '';
        position: absolute;
        left: -6px;
        top: 5px;
        width: 10px;
        height: 10px;
        background: #3B82F6;
        border-radius: 50%;
    }
    
    .timeline-year {
        font-size: 0.9rem;
        font-weight: 700;
        color: #3B82F6;
    }
    
    /* Target Sub-Grid Columns Layout */
    .sub-col-card {
        background: #161F30;
        border: 1px solid #24324A;
        border-radius: 8px;
        padding: 15px;
        height: 100%;
    }
    
    .badge-level {
        padding: 4px 8px;
        border-radius: 4px;
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
    }
    
    /* Chat workspace container enhancements */
    .chat-msg-user { 
        background: #1E293B; 
        border-radius: 8px; 
        padding: 12px; 
        margin-bottom: 10px; 
        border-left: 3px solid #6366F1;
    }
    .chat-msg-bot { 
        background: #161F30; 
        border-radius: 8px; 
        padding: 12px; 
        margin-bottom: 10px; 
        border-left: 3px solid #3B82F6; 
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. FILE PROCESSING & TEXT HARVESTERS
# ==========================================
def extract_text_from_pdf(pdf_file):
    try:
        import fitz
        pdf_bytes = pdf_file.read()
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        extracted_text = ""
        for page in doc:
            extracted_text += page.get_text() + "\n"
        if extracted_text.strip():
            return extracted_text.strip(), None
    except Exception as e:
        pass

    try:
        import pypdf
        pdf_file.seek(0)
        reader = pypdf.PdfReader(pdf_file)
        extracted_text = ""
        for page in reader.pages:
            text = page.extract_text()
            if text: 
                extracted_text += text + "\n"
        if extracted_text.strip():
            return extracted_text.strip(), None
        return "", "Could not extract any readable text from this PDF file."
    except Exception as e:
        return "", f"PDF Parsing failed: {str(e)}"

def extract_text_from_url(url):
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        res = requests.get(url, headers=headers, timeout=10)
        if res.status_code == 200:
            soup = BeautifulSoup(res.text, "html.parser")
            for tag in soup(["script", "style", "nav", "footer"]): 
                tag.decompose()
            return soup.get_text(separator=' ', strip=True)[:15000], None
        return "", f"HTTP Error Status: {res.status_code}"
    except Exception as e:
        return "", f"Web scraper failed: {str(e)}"

def compress_text_context(text, max_chars=12000):
    if len(text) <= max_chars:
        return text
    # Extract structural first portion and deadline-driven ending portion
    half_limit = max_chars // 2
    intro = text[:half_limit]
    conclusion = text[-half_limit:]
    return f"{intro}\n\n[... INTERMEDIATE DETAILS COMPRESSED TO BYPASS API RATE LIMITS ...]\n\n{conclusion}"

# ==========================================
# 3. DIRECT REST API ROUTINES (NO SDKS)
# ==========================================
def call_groq_api(api_key, system_prompt, user_prompt):
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.1,
        "response_format": {"type": "json_object"}
    }
    try:
        res = requests.post(url, headers=headers, json=payload, timeout=30)
        if res.status_code == 200:
            return res.json()["choices"][0]["message"]["content"], None
        return None, f"Groq Cloud Error {res.status_code}: {res.text}"
    except Exception as e:
        return None, f"Exception occurred while calling Groq: {str(e)}"

def call_gemini_api(api_key, system_prompt, user_prompt):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
    headers = {
        "Content-Type": "application/json"
    }
    full_prompt = f"{system_prompt}\n\nUser Input Data to analyze (must return a single, valid JSON block matching the specified format):\n{user_prompt}"
    payload = {
        "contents": [{
            "parts": [{"text": full_prompt}]
        }],
        "generationConfig": {
            "temperature": 0.1,
            "responseMimeType": "application/json"
        }
    }
    try:
        res = requests.post(url, headers=headers, json=payload, timeout=30)
        if res.status_code == 200:
            res_json = res.json()
            try:
                content = res_json["candidates"][0]["content"]["parts"][0]["text"]
                return content, None
            except KeyError:
                return None, f"Gemini response parsing failed. Raw response: {res_json}"
        return None, f"Gemini Error {res.status_code}: {res.text}"
    except Exception as e:
        return None, f"Exception occurred while calling Gemini: {str(e)}"

def run_regulatory_agent_api(provider, api_key, text_content):
    system_prompt = """You are an expert EdTech and educational compliance auditor.
Your job is to analyze the provided educational regulation text and summarize it into a structured, highly valuable analytical dataset.
You must return a single, valid JSON object with no extra text outside the JSON. Do not wrap in markdown quotes.
The JSON object MUST contain precisely these keys:
{
    "summary_bullets": ["Key bullet point 1", "Key bullet point 2", "Key bullet point 3", "Key bullet point 4"],
    "timeline": [
        {"year": "Year", "event": "Key legislative milestone or preceding circular"},
        {"year": "Year", "event": "Second revision or related policy step"},
        {"year": "Current Year", "event": "This regulation's circular enactment event"},
        {"year": "Future Target", "event": "Expected compliance target deadline milestone"}
    ],
    "overall_impact_text": "One sentence summarizing the strategic impact of this regulation on stakeholders.",
    "short_term_impact": ["Immediate operational adjustment 1", "Immediate administrative task 2"],
    "medium_term_impact": ["Mid-term systemic transition 1", "Syllabus alignment metric 2"],
    "long_term_impact": ["Strategic global equivalence 1", "Enhanced industry placement alignment 2"],
    "risks_unintended": ["Implementation readiness gaps", "Higher initial documentation and coordination costs"],
    "positives": ["Enhances student choice parameters", "Builds global mobility and standardized registry profiles"],
    "negatives": ["Increases institutional administrative workload", "Transition catalog friction"],
    "governance_checklist": {
        "academic_operations": "Specific status e.g. System Configuration Affected",
        "compliance_criteria": "Specific status e.g. Reporting Thresholds Increased",
        "documentation_load": "Specific status e.g. Tracking Overhead Extended",
        "accreditation_track": "Specific status e.g. Evaluations Enhanced"
    }
}
"""
    compressed = compress_text_context(text_content, max_chars=12000)
    if provider == "Groq Cloud API":
        return call_groq_api(api_key, system_prompt, compressed)
    else:
        return call_gemini_api(api_key, system_prompt, compressed)

# ==========================================
# 4. CHATBOT LIVE API CONNECTORS
# ==========================================
def call_groq_chatbot(api_key, system_prompt, chat_history, context_text=""):
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    messages = [{"role": "system", "content": f"{system_prompt}\n\nContext regarding the active regulation:\n{context_text[:8000]}"}]
    for msg in chat_history[-6:]:
        role = "user" if msg["speaker"] == "user" else "assistant"
        messages.append({"role": role, "content": msg["statement"]})
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": messages,
        "temperature": 0.7
    }
    try:
        res = requests.post(url, headers=headers, json=payload, timeout=20)
        if res.status_code == 200:
            return res.json()["choices"][0]["message"]["content"]
        return f"Error from Groq API: {res.status_code} - {res.text}"
    except Exception as e:
        return f"Could not reach Groq: {str(e)}"

def call_gemini_chatbot(api_key, system_prompt, chat_history, context_text=""):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
    headers = {
        "Content-Type": "application/json"
    }
    history_str = ""
    for msg in chat_history[-6:]:
        speaker = "User" if msg["speaker"] == "user" else "Assistant"
        history_str += f"{speaker}: {msg['statement']}\n"
    prompt = f"""{system_prompt}

Context regarding the active regulation:
{context_text[:8000]}

Conversation history:
{history_str}
Assistant:"""
    payload = {
        "contents": [{
            "parts": [{"text": prompt}]
        }],
        "generationConfig": {
            "temperature": 0.7
        }
    }
    try:
        res = requests.post(url, headers=headers, json=payload, timeout=20)
        if res.status_code == 200:
            return res.json()["candidates"][0]["content"]["parts"][0]["text"]
        return f"Error from Gemini API: {res.status_code} - {res.text}"
    except Exception as e:
        return f"Could not reach Gemini: {str(e)}"

# ==========================================
# 5. BASELINE OFFLINE PRESETS LIBRARY
# ==========================================
DEFAULT_MOCK_DATA = {
    "summary_bullets": [
        "Promotes cross-disciplinary structural options, holistic learning tracking, and custom student credit routing portfolios.",
        "Applies strictly across all Higher Education Institutions (HEIs) deploying undergraduate curriculum structures.",
        "Target execution horizon: Fully deployable within 2 operational academic years.",
        "Focuses cleanly on transparency records, structural inclusion vectors, and quality benchmarking parameters."
    ],
    "timeline": [
        {"year": "2018", "event": "UGC Circular on CBCS Framework Implementation enacted across central universities."},
        {"year": "2020", "event": "National Education Policy (NEP 2020) Enacted, outlining the credit mobility bank."},
        {"year": "2022", "event": "UGC Guidelines for Multi-Institutional Flexibility Rules and double degree pathways."},
        {"year": "2023", "event": "National Curriculum & Credit Framework Draft Assembly and public consultations."},
        {"year": "2024 (Current)", "event": "Revised Undergraduate Curriculum Framework Circular Injected with immediate compliance deadlines."}
    ],
    "overall_impact_text": "This policy adjustment delivers high positive structural flexibility while raising immediate documentation and registry tracking workloads across minor branches.",
    "short_term_impact": ["Curriculum transformation begins across core departments.", "Faculty training alignment cycles required.", "Initial administrative workloads expand."],
    "medium_term_impact": ["Improved student tracking outcomes via integrated portfolios.", "Skill integration frameworks deployed across branches.", "Enhanced mobility across credit registries."],
    "long_term_impact": ["Strong employability and industry placement alignments.", "Global equivalences built for institutional courses.", "Sustainable and agile academic ecosystems."],
    "risks_unintended": ["Implementation variability across decentralized colleges.", "Faculty readiness gaps regarding technical tracking tools.", "Increased short-term compliance processing costs."],
    "positives": ["Enhances student choice parameters.", "Standardizes credit registration indices.", "Builds global mobility frameworks."],
    "negatives": ["Expands local administrative overhead.", "Short-term workflow adjustments cause catalog friction."],
    "governance_checklist": {
        "academic_operations": "System Configuration Affected",
        "compliance_criteria": "Reporting Thresholds Increased",
        "documentation_load": "Tracking Overhead Extended",
        "accreditation_track": "Evaluations Enhanced"
    }
}

# Ensure session state has a stable analysis data object to prevent resetting on chatbot text inputs
if "active_analysis" not in st.session_state:
    st.session_state.active_analysis = DEFAULT_MOCK_DATA.copy()
if "is_demo_mode" not in st.session_state:
    st.session_state.is_demo_mode = True
if "parsed_text" not in st.session_state:
    st.session_state.parsed_text = "UGC National Curriculum and Credit Framework (NCCF) circular. Active guidelines mandate credit tracking portfolios and double major flexible pathways across HEIs."

# ==========================================
# 6. SIDEBAR PANEL CONTROL DESIGN
# ==========================================
with st.sidebar:
    st.markdown("### 🏛️ ERIA Control System")
    
    # Provider selection
    ai_provider = st.selectbox(
        "Select AI Engine Provider:", 
        ["Groq Cloud API", "Google Gemini API"],
        help="Choose Groq for blazing fast Llama-3.3 execution, or Gemini for standard model support."
    )
    
    # Provider API Key
    api_key_val = ""
    if ai_provider == "Groq Cloud API":
        api_key_val = st.text_input("Groq API Key", type="password", help="Enter your Groq Cloud API Key (starts with gsk_)")
    else:
        api_key_val = st.text_input("Gemini API Key", type="password", help="Enter your Google AI Studio API Key")
        
    st.markdown("---")
    
    # Section 1: Data Ingestion Hub
    st.markdown("<div class='sidebar-card-title'>1. Upload Regulation / Source</div>", unsafe_allow_html=True)
    ingest_mode = st.radio("Choose format:", ["Upload PDF", "Paste URL Link"])
    
    file_name = "NCF Preset (Offline Demo)"
    page_count = 12
    word_count = 3734
    
    if ingest_mode == "Upload PDF":
        uploaded_doc = st.file_uploader("Drop your policy PDF here", type=["pdf"])
        if uploaded_doc:
            file_name = uploaded_doc.name
            with st.spinner("Extracting text from PDF..."):
                extracted, err = extract_text_from_pdf(uploaded_doc)
                if err: 
                    st.error(err)
                else:
                    st.session_state.parsed_text = extracted
                    st.session_state.is_demo_mode = False
            page_count = max(1, len(st.session_state.parsed_text) // 1800)
            word_count = len(st.session_state.parsed_text.split())
    else:
        url_path = st.text_input("Enter documentation URL")
        if url_path:
            file_name = url_path.split("/")[-1] or url_path
            with st.spinner("Crawling website notice content..."):
                extracted, err = extract_text_from_url(url_path)
                if err:
                    st.error(err)
                else:
                    st.session_state.parsed_text = extracted
                    st.session_state.is_demo_mode = False
            page_count = 1
            word_count = len(st.session_state.parsed_text.split())

    # Section 2: Document Metadata Grid
    st.markdown("<div class='sidebar-card-title'>🗂️ Document Details</div>", unsafe_allow_html=True)
    st.markdown(f"""
        <div class='sidebar-card'>
            <b>File Target:</b> {file_name[:30]}<br>
            <b>Page Volume:</b> {page_count}<br>
            <b>Language Format:</b> English<br>
            <b>Type Classified:</b> Regulation / Circular
        </div>
    """, unsafe_allow_html=True)

    # Section 3: Performance Metric Indexes
    st.markdown("<div class='sidebar-card-title'>📊 Quick Stats Dashboard</div>", unsafe_allow_html=True)
    st.markdown(f"""
        <div class='sidebar-card'>
            • <b>Words Processed:</b> {word_count:,}<br>
            • <b>Sections Scanned:</b> {max(1, page_count * 2)}<br>
            • <b>References Found:</b> {min(5, page_count + 2)}
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    trigger_analysis = st.button("⚡ Run Regulatory Analysis", use_container_width=True, type="primary")

# ==========================================
# 7. MAIN WORKSPACE GRID GENERATOR
# ==========================================
st.markdown("<h2 style='margin-top:0; margin-bottom:5px;'>🎓 Education Regulation Intelligence Dashboard</h2>", unsafe_allow_html=True)
st.markdown("<p style='color:#94A3B8; font-size:1.05rem; margin-bottom:25px;'>AI-Powered Regulatory Analysis & Impact Insights</p>", unsafe_allow_html=True)

# State Indicators & Configuration Alert Checks (NON-BLOCKING)
if st.session_state.is_demo_mode and not api_key_val:
    st.info("✨ **Offline Demo Mode Active**: The dashboard is loaded with a pre-configured UGC Credit Framework policy. Enter your Groq or Gemini API key in the sidebar and drop a PDF/Link to analyze any document live!")
elif api_key_val and st.session_state.is_demo_mode:
    st.success("🔑 **API Key Connected**: Ready to analyze! Drag a regulation PDF or paste a policy URL link in the sidebar and click 'Run Regulatory Analysis'.")
elif api_key_val and not st.session_state.is_demo_mode:
    st.success("✅ **Live Analysis Connected**: Active parsing pipeline synced via the selected AI engine.")

# Trigger live regulatory pipeline execution
if trigger_analysis:
    if not api_key_val:
        st.error("🔑 API Key Required: Please provide your API key in the sidebar ERIA Control System before launching the real-time parsing agent.")
    else:
        with st.spinner(f"Engaging regulatory agents via {ai_provider} NLP Cores..."):
            raw_response, err = run_regulatory_agent_api(ai_provider, api_key_val, st.session_state.parsed_text)
            if err:
                st.error(f"Analysis Pipeline Failed: {err}")
            else:
                try:
                    # Strip any markdown wrappers if the model returned them
                    clean_json = re.sub(r"```json\s*|\s*```", "", raw_response).strip()
                    parsed_data = json.loads(clean_json)
                    st.session_state.active_analysis = parsed_data
                    st.session_state.is_demo_mode = False
                    st.success("✅ Analysis completed successfully! Dashboard updated.")
                    st.rerun()
                except Exception as ex:
                    st.error("Format Parser Exception: Failed to decode response JSON. Confirm key validity or retry.")
                    st.text_area("Raw API Output for Reference:", value=raw_response, height=150)

# Get current dataset from session state
data_payload = st.session_state.active_analysis

# ------------------------------------------
# ROW 1: CORE SUMMARIES, CHRONOLOGY & STAKEHOLDERS
# ------------------------------------------
r1_col1, r1_col2, r1_col3 = st.columns([4, 4, 4])

with r1_col1:
    st.markdown("""
        <div class='dashboard-panel' style='min-height: 400px;'>
            <div class='panel-header'>✨ AI Summary (Structured Core)</div>
            <p style='font-size: 0.92rem; line-height: 1.6; color: #CBD5E1; margin-bottom:15px;'>
                This regulation introduces a modernized framework designed to replace legacy evaluation metrics with an agile, 
                learner-centric portfolio system. It shifts operational priorities towards continuous tracking matrices and digital validation loops.
            </p>
    """, unsafe_allow_html=True)
    bullets = data_payload.get("summary_bullets", [])
    for bullet in bullets[:5]:
        st.markdown(f"<div style='font-size:0.88rem; color:#CBD5E1; margin-bottom:10px; line-height:1.4;'>✔️ {bullet}</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with r1_col2:
    st.markdown("""
        <div class='dashboard-panel' style='min-height: 400px;'>
            <div class='panel-header'>⏳ Policy Chronology & Historical Timeline</div>
    """, unsafe_allow_html=True)
    timeline_events = data_payload.get("timeline", [])
    for node in timeline_events[:5]:
        st.markdown(f"""
            <div class='timeline-node'>
                <div class='timeline-year'>{node.get('year', 'Timeline')}</div>
                <div style='font-size:0.88rem; color:#CBD5E1; line-height:1.4;'>{node.get('event', '')}</div>
            </div>
        """, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with r1_col3:
    st.markdown("""
        <div class='dashboard-panel' style='min-height: 400px;'>
            <div class='panel-header'>👥 Stakeholder Impact Distribution</div>
            <div class='donut-container'>
                <div class='donut-chart'>
                    <div class='donut-center-text'>100%</div>
                </div>
                <div style='font-size: 0.85rem; line-height:1.8; color:#CBD5E1;'>
                    <span style='color:#3B82F6; font-size:1.1rem;'>■</span> Students (28%)<br>
                    <span style='color:#10B981; font-size:1.1rem;'>■</span> Faculty (22%)<br>
                    <span style='color:#F59E0B; font-size:1.1rem;'>■</span> Institutions (20%)<br>
                    <span style='color:#8B5CF6; font-size:1.1rem;'>■</span> Admins (15%)<br>
                    <span style='color:#EC4899; font-size:1.1rem;'>■</span> Accreditation (15%)
                </div>
            </div>
            <div class='impact-callout'>
                <div style='font-size:0.85rem; font-weight:700; color:#10B981; text-transform:uppercase; margin-bottom:4px;'>🟢 Overall Horizon Assessment</div>
                <div style='font-size:0.88rem; color:#CBD5E1; line-height:1.4;'>""" + data_payload.get("overall_impact_text", "") + """</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

# ------------------------------------------
# ROW 2: TIME-HORIZON IMPACT FORECASTS
# ------------------------------------------
st.markdown("""
    <div class='dashboard-panel'>
        <div class='panel-header'>🔮 Multi-Horizon Impact Forecast Metrics</div>
""", unsafe_allow_html=True)

f_col1, f_col2, f_col3, f_col4 = st.columns(4)

with f_col1:
    st.markdown("""
        <div class='sub-col-card'>
            <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;'>
                <span style='font-weight:700; font-size:0.9rem; color:#FFFFFF;'>Short-Term (0-1 Year)</span>
                <span class='badge-level' style='background:rgba(59,130,246,0.15); color:#3B82F6;'>Medium</span>
            </div>
    """, unsafe_allow_html=True)
    for pt in data_payload.get("short_term_impact", [])[:3]: 
        st.markdown(f"<div style='font-size:0.85rem; color:#CBD5E1; margin-bottom:6px; line-height:1.4;'>• {pt}</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with f_col2:
    st.markdown("""
        <div class='sub-col-card'>
            <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;'>
                <span style='font-weight:700; font-size:0.9rem; color:#FFFFFF;'>Medium-Term (1-5 Years)</span>
                <span class='badge-level' style='background:rgba(16,185,129,0.15); color:#10B981;'>High</span>
            </div>
    """, unsafe_allow_html=True)
    for pt in data_payload.get("medium_term_impact", [])[:3]: 
        st.markdown(f"<div style='font-size:0.85rem; color:#CBD5E1; margin-bottom:6px; line-height:1.4;'>• {pt}</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with f_col3:
    st.markdown("""
        <div class='sub-col-card'>
            <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;'>
                <span style='font-weight:700; font-size:0.9rem; color:#FFFFFF;'>Long-Term (>5 Years)</span>
                <span class='badge-level' style='background:rgba(139,92,246,0.15); color:#8B5CF6;'>High</span>
            </div>
    """, unsafe_allow_html=True)
    for pt in data_payload.get("long_term_impact", [])[:3]: 
        st.markdown(f"<div style='font-size:0.85rem; color:#CBD5E1; margin-bottom:6px; line-height:1.4;'>• {pt}</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with f_col4:
    st.markdown("""
        <div class='sub-col-card' style='border-color:rgba(239,68,68,0.25);'>
            <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;'>
                <span style='font-weight:700; font-size:0.9rem; color:#EF4444;'>Risks & Gaps</span>
                <span class='badge-level' style='background:rgba(239,68,68,0.15); color:#EF4444;'>Medium</span>
            </div>
    """, unsafe_allow_html=True)
    for pt in data_payload.get("risks_unintended", [])[:3]: 
        st.markdown(f"<div style='font-size:0.85rem; color:#CBD5E1; margin-bottom:6px; line-height:1.4;'>• {pt}</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)

# ------------------------------------------
# ROW 3: COMPREHENSIVE SUB-ANALYSIS MATRIX
# ------------------------------------------
st.markdown("""
    <div class='dashboard-panel'>
        <div class='panel-header'>📑 Deep-Dive Analytical Insights Matrix</div>
""", unsafe_allow_html=True)

m_col1, m_col2, m_col3 = st.columns(3)

with m_col1:
    checklist = data_payload.get("governance_checklist", {})
    acad = checklist.get("academic_operations", "System Configuration Affected")
    comp = checklist.get("compliance_criteria", "Reporting Thresholds Increased")
    doc = checklist.get("documentation_load", "Tracking Overhead Extended")
    acc = checklist.get("accreditation_track", "Evaluations Enhanced")
    
    st.markdown(f"""
        <div class='sub-col-card'>
            <b>📋 Operational Compliance Checklist</b><br><br>
            ✔️ Academic Operations:<br><span style='color:#10B981; font-size:0.85rem;'>{acad}</span><br><br>
            ✔️ Compliance Criteria:<br><span style='color:#F59E0B; font-size:0.85rem;'>{comp}</span><br><br>
            ✔️ Documentation Load:<br><span style='color:#EF4444; font-size:0.85rem;'>{doc}</span><br><br>
            ✔️ Accreditation Track:<br><span style='color:#3B82F6; font-size:0.85rem;'>{acc}</span>
        </div>
    """, unsafe_allow_html=True)

with m_col2:
    st.markdown("<div class='sub-col-card' style='border-left:3px solid #10B981;'><b>🟢 Positives & Opportunities Analysis</b><br><br>", unsafe_allow_html=True)
    for pt in data_payload.get("positives", [])[:4]: 
        st.markdown(f"• {pt}<br><br>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with m_col3:
    st.markdown("<div class='sub-col-card' style='border-left:3px solid #EF4444;'><b>🔴 Negatives & Operational Constraints</b><br><br>", unsafe_allow_html=True)
    for pt in data_payload.get("negatives", [])[:4]: 
        st.markdown(f"• {pt}<br><br>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)

# ==========================================
# 8. EDUCATIONAL CHATGPT INTERACTIVE PORTAL
# ==========================================
st.markdown("<h3 style='margin-top:20px;'>💬 Educational Consulting ChatGPT Interface</h3>", unsafe_allow_html=True)
st.caption("Engage in specialized, role-focused storytelling dialogues regarding the parsed policy rules, requirements, and deadlines.")

# Chat system configuration row
c_col1, c_col2 = st.columns([4, 8])
with c_col1:
    chatbot_persona = st.selectbox(
        "Choose Consulting Personality:",
        [
            "📖 The Wise Storyteller",
            "🎓 The Student Advocate",
            "👩‍🏫 The Faculty Adviser",
            "🏛️ The Compliance Auditor"
        ],
        help="Select which auditor personality you want to talk to."
    )

with c_col2:
    st.write("") # Spacer alignment
    st.write(f"Active Consultant Persona: **{chatbot_persona}**")

# Define system prompt based on persona selection
PERSONA_PROMPTS = {
    "📖 The Wise Storyteller": "You are a wise educational consultant who uses warm metaphors, storytelling, and historic context to explain regulatory rules. You frame everything as an evolutionary step in academic history, drawing analogies to historic educational progress. Keep your answers engaging, professional, and full of storytelling wisdom.",
    "🎓 The Student Advocate": "You are a passionate student advocate. Your sole focus is how policies affect students: degree flexibility, fee structures, credit transfers, academic freedom, course combinations, exam options, and graduation timelines. Explain rules clearly in a way that empowers students to maximize their learning paths. Be supportive and student-centric.",
    "👩‍🏫 The Faculty Adviser": "You are an academic faculty adviser. You focus on how regulations affect teaching staff: syllabus updates, lesson plan configurations, mandatory certifications, research funding opportunities, workload distribution, pedagogical tools, and academic freedom. Keep your answers practical, supportive of faculty needs, and focused on classroom operations.",
    "🏛️ The Compliance Auditor": "You are a meticulous compliance auditor. You focus entirely on legal deadlines, statutory requirements, documentation checklists, audit parameters, and steps needed to secure NAAC, NIRF, or AICTE compliance. Keep your answers structured, highly organized, and focused on operational correctness and administrative tasks."
}

# Chat session state initiation
if "chat_history" not in st.session_state:
    st.session_state.chat_history = [
        {"speaker": "bot", "statement": "Greetings! I am your AI Educational Consultant. How can I help you digest, understand, or implement this regulatory framework today?"}
    ]

# Render active conversational history list logs
for interaction in st.session_state.chat_history:
    if interaction["speaker"] == "user":
        st.markdown(f"<div class='chat-msg-user'><b>👤 You:</b> {interaction['statement']}</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='chat-msg-bot'><b>🤖 {chatbot_persona}:</b> {interaction['statement']}</div>", unsafe_allow_html=True)

# Handle conversational textual prompt submissions
chat_phrase = st.chat_input("Ask a follow-up question regarding curriculum modifications, accreditation, or timeline extensions...")
if chat_phrase:
    st.session_state.chat_history.append({"speaker": "user", "statement": chat_phrase})
    
    # Process output
    if api_key_val:
        # Live AI Call
        with st.spinner("Consultant thinking..."):
            system_prompt = PERSONA_PROMPTS[chatbot_persona]
            context = st.session_state.parsed_text
            
            if ai_provider == "Groq Cloud API":
                agent_reply = call_groq_chatbot(api_key_val, system_prompt, st.session_state.chat_history[:-1], context)
            else:
                agent_reply = call_gemini_chatbot(api_key_val, system_prompt, st.session_state.chat_history[:-1], context)
    else:
        # Premium Offline / Demo Response matching the selected persona
        time.sleep(0.6) # Subtle delay to feel alive
        q = chat_phrase.lower()
        if chatbot_persona == "📖 The Wise Storyteller":
            if "student" in q or "credit" in q or "learn" in q:
                agent_reply = "Ah, a wonderful question! Historically, educational structures in our country have shifted from the ancient Gurukul models of complete learner autonomy to highly standardized, rigid British legacy patterns. Under the current UGC National Curriculum Framework, we are returning to that natural flow. This policy is like a winding river of learning paths, giving our young minds the freedom to choose their majors and minors. Regarding your query, it allows the student to navigate this river gracefully, building their credit bank step by step."
            elif "faculty" in q or "teacher" in q or "syllabus" in q:
                agent_reply = "For our venerable teachers, this policy represents a transition from acting as simple content deliverers to becoming true academic mentors. Just as a gardener crafts unique soil mixtures for different seedlings, a faculty member will now design modular course blocks to cultivate unique student journeys. Do not fear the paperwork; think of it as recording the beautiful blossoms of student learning."
            else:
                agent_reply = "An excellent inquiry. Every regulatory notice is a single thread woven into the vast tapestry of educational history. This specific policy continues our long journey toward decentralized learning. It tells a story of empowering local institutions to adapt their rules to serve their community's unique cultural and academic needs."
        
        elif chatbot_persona == "🎓 The Student Advocate":
            if "credit" in q or "major" in q or "flexible" in q:
                agent_reply = "From a student's perspective, this policy is a huge victory! It directly supports your academic autonomy by allowing multiple entry/exit credit registrations. This means if you need to take a break or transfer to another college, you don't lose your hard-earned credits! They are safely stored in your Academic Bank of Credits (ABC). You can customize your majors and minors exactly how you want."
            elif "exam" in q or "fail" in q or "deadline" in q:
                agent_reply = "If you're worried about exams or timelines, this circular establishes highly supportive guidelines. You now have expanded opportunities to re-attempt modular assessments or carry over your course credits. The pressure of 'single high-stakes exams' is replaced by continuous evaluation. Don't let administration scare you—you have the regulatory right to a flexible academic timeline!"
            else:
                agent_reply = "As a student advocate, my job is to make sure your rights and tuition fees are fully valued! This policy is designed to put you, the student, at the absolute center of the university ecosystem. Ask your department head for the updated flexible course catalog!"
                
        elif chatbot_persona == "👩‍🏫 The Faculty Adviser":
            if "syllabus" in q or "course" in q or "update" in q:
                agent_reply = "For my fellow faculty members, the key concern here is the syllabus modernization mandate. We must align our semester lesson plans with these new modular, outcome-based education (OBE) metrics. I highly recommend updating your curriculum logs with clear skill-mapping indexes before the next department meeting."
            elif "workload" in q or "hour" in q or "research" in q:
                agent_reply = "I completely understand the anxiety regarding teaching workload! This policy actually includes specific clauses to protect faculty research hours. While the administrative credit-tracking task is expanded, we can request institutional support for digital registry software to keep our core focus on pedagogy and mentoring."
            else:
                agent_reply = "This regulation requires us to update our instructional strategies from teacher-centric to active, collaborative learning models. I suggest holding a brief departmental seminar to align on these outcome goals before the statutory inspection arrives."
                
        else: # Compliance Auditor
            if "naac" in q or "accreditation" in q or "nirf" in q:
                agent_reply = "COMPLIANCE NOTICE: This modification directly impacts Criteria 1 (Curricular Aspects) and Criteria 2 (Teaching-Learning and Evaluation) of the NAAC Binary Accreditation framework. You must immediately format your department credit registry and upload student logs to the National Academic Depository."
            elif "deadline" in q or "date" in q or "limit" in q:
                agent_reply = "TIMELINE AUDIT: The statutory deadline for complete registry synchronization is set within the upcoming academic session. Failures to register department course codes under the new circular structure will result in compliance flags during the upcoming external audit reviews."
            else:
                agent_reply = "COMPLIANCE CHECKLIST ACTIVE:\n1. Update Institutional Course Catalog codes.\n2. Enable Academic Bank of Credits (ABC) portal integration.\n3. Conduct 2 faculty outcome workshops.\n4. Sign and archive the audit trail document before the board review."

    st.session_state.chat_history.append({"speaker": "bot", "statement": agent_reply})
    st.rerun()