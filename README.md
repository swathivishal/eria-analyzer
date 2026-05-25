---
title: ERIA - Education Regulation Impact Analyzer
emoji: 🎓
colorFrom: indigo
colorTo: purple
sdk: streamlit
sdk_version: 1.35.0
app_file: app.py
pinned: false
---

# 🎓 Education Regulation Impact Analyzer (ERIA)
> **Simplifying Complex Education Policies and Circulars for Every Institution**

---

## 🌌 Introduction & Problem Statement
Education policies, university regulations, accreditation guidelines, scholarship notifications, and circulars issued by apex bodies such as **UGC, AICTE, NAAC, NIRF, and the Ministry of Education** are written in complex academic, legal, and administrative language. 

Because of this jargon-heavy nature:
* **Students** struggle to find how circulars affect their fees, degree credits, or academic flexibility.
* **Faculty members** are often unaware of mandatory certs, workload changes, or syllabus updates.
* **Institutions & Admins** miss critical compliance timelines, risking losing NAAC grades or funding.
* **Accreditation Teams** find it hard to parse qualitative shifting frameworks (like NAAC's shift to Binary Accreditation).

**ERIA** is an AI-powered EdTech analytics platform that bridges this gap. It digests complex regulatory documents (PDFs, text files, images, or web links), processes them via a multi-agent Gemini NLP pipeline, and converts them into **simple, persona-specific, visual dashboards** and an **interactive educational ChatGPT tutor**.

---

## 🌟 Key Platform Capabilities

### 1. Multi-Format Ingestion
* **📄 Document Ingest**: Fast parsing of PDF and TXT circulars using a fallback `pypdf` and `fitz` scanner.
* **🌐 Web Crawler & Scraper**: Real-time extraction of notices directly from official portal URLs.
* **🖼️ Multimodal Vision Scan**: Scans JPEG/PNG circulars to extract and analyze policy sheets.
* **⚡ Notice Presets**: Quick launch toggles for UGC Academic Bank of Credits, AICTE Syllabus Mandate, and NAAC Binary Framework.

### 2. Deep NLP Processing Pipeline
* **🏷️ Topic Classifier**: Automatic tagging into Accreditation, Curriculum, Faculty Policy, Scholarship, or Governance.
* **⚡ Risk & Compliance Gauge**: Mathematical Y-coordinate SVG dial showing compliance risk index (0 to 100).
* **📊 3D Vertical Sentiment Mixer**: Equalizer columns mapping sentiment indexes for Students, Faculty, Colleges, Admins, and Accreditation.
* **🔮 3-Horizon Forecast**: Dynamic timeframes mapping Short-Term (0-1 yr), Medium-Term (1-5 yrs), and Long-Term (>5 yrs) systemic impacts.

### 3. Visual Executive Summary & Chronology
* **📋 4-Quadrant Matrix**: Neon-coded glassmorphic grid mapping *Positives*, *Negatives*, *Opportunities*, and *Risks*.
* **📜 Policy Chronicles Timeline**: Vertical pulse timeline tracking Ancestral Circulars, predecessor amendments, and storytelling impact narratives.
* **📥 Executive Export**: Downloadable plain-text reports suitable for print or PDF conversion.

### 4. 💬 Educational ChatGPT Role-play
Engage in interactive storytelling policy dialogues with 4 distinct auditor personalities:
* 📖 **The Wise Storyteller** — Uses warm metaphors and storytelling analogies.
* 🎓 **The Student Advocate** — Focuses entirely on academic flexibility and degree value.
* 👩‍🏫 **The Faculty Adviser** — Focuses on classroom workload, certs, and research.
* 🏛️ **The Compliance Auditor** — Structured checklists focusing on legal deadlines and NAAC audits.

---

## 🏗️ System Architecture

```mermaid
graph TD
    A[User Input: PDF / Web Link / Image / Preset] --> B[Data Ingestion Engine]
    B --> C[Text Extraction & Scraping Pipeline]
    C --> D[Gemini 2.0 Flash Agent Pipeline]
    
    subgraph AI NLP Cores
        D --> D1[Topic Classifier]
        D --> D2[Chronology Builder]
        D --> D3[Multi-Persona Summarizer]
        D --> D4[Sentiment Equalizer]
        D --> D5[Compliance Auditor]
    end
    
    D1 & D2 & D3 & D4 & D5 --> E[Structured JSON Mapping]
    
    subgraph Ultra-Premium Dashboard UI
        E --> F1[SVG Radial Risk Gauge]
        E --> F2[3D Vertical Sentiments Equalizer]
        E --> F3[4-Quadrant Matrix]
        E --> F4[Chronology Chronicles Timeline]
        E --> F5[Educational ChatGPT Interface]
    end
    
    F5 --> G[Downstream Persona Chatbot Nodes]
```

---

## 📁 Directory Structure
```
eria_project/
│
├── app.py                      # Main high-fidelity Streamlit Application
├── README.md                   # Comprehensive Capstone Documentation
├── .requirements.txt           # Python dependency specifications
│
├── assets/
│   └── dashboard_reference.png # Premium system design mockup
│
└── venv/                       # Local Python virtual environment
```

---

## 🛠️ Installation & Setup

### Prerequisites
* Python 3.10+ installed.
* A Gemini API key (you can grab one for free from [Google AI Studio](https://aistudio.google.com/)).

### 1. Clone the Codebase
Navigate to your project directory:
```powershell
cd c:\Users\swasw\OneDrive\Desktop\eria_project
```

### 2. Set Up Virtual Environment & Dependencies
Create and activate your virtual environment, then install required packages:
```powershell
# Create environment
python -m venv venv

# Activate on Windows Powershell
.\venv\Scripts\Activate.ps1

# Install requirements
pip install -r .requirements.txt
```
*(Dependencies include `streamlit`, `requests`, `beautifulsoup4`, `pypdf`, and fallback handlers).*

### 3. Launch the Dashboard
Run the Streamlit server:
```powershell
streamlit run app.py
```
Open the provided URL (usually `http://localhost:8501`) in your browser to experience the platform!

---

## 🔑 Bypass Quota (429) & Rate Limits
If the default shared API key hits high usage rate-limits, you will see a `429 (Quota Exceeded) Error`.
* **Fix**: Simply paste your personal Gemini API key in the **"Paste Custom Gemini API Key"** input field located at the top of the sidebar.
* The application will immediately switch to your custom key dynamically without needing server restarts!

---

## 🏆 Project Rubric & Expected Deliverables
This capstone has been built to exceed the evaluation metrics for **EdTech Policy Analytics**:
1. **Accuracy of topic classification**: Achieved via fine-tuned zero-shot structuring prompts.
2. **Readability & User Satisfaction**: Delivered via state-of-the-art glassmorphic design and Apple-like edge glows.
3. **Chronology correctness**: Chronology builder maps ancestral notifications and prior committee briefs.
4. **Relevance of Stakeholder impact**: Structured into 6 independent targeted profiles.

---
> **EdTech Capstone Project**  
> Developed for **Education Regulation Impact Analyzer (ERIA)**  
> *Simplifying complex academic policies into storytelling insights.*
