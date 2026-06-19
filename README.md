<div align="center">

# ✉️ Mailcraft — Email Generation Assistant

### Professional emails powered by **Chain-of-Thought AI** — with 3 custom evaluation metrics

<table>
<tr>
<td>

[![Python](https://img.shields.io/badge/Python-3.11%2B-1a1817?style=for-the-badge&logo=python&logoColor=d4a853&labelColor=121110)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-1a1817?style=for-the-badge&logo=flask&logoColor=d4a853&labelColor=121110)](#)
[![Gemini](https://img.shields.io/badge/Gemini-1a1817?style=for-the-badge&logo=googlegemini&logoColor=d4a853&labelColor=121110)](https://ai.google.dev/)
[![DeepSeek](https://img.shields.io/badge/DeepSeek-1a1817?style=for-the-badge&logoColor=d4a853&labelColor=121110)](https://deepseek.com)
[![sentence-transformers](https://img.shields.io/badge/Embeddings-1a1817?style=for-the-badge&logo=huggingface&logoColor=d4a853&labelColor=121110)](https://huggingface.co/sentence-transformers)

</td>
</tr>
</table>

</div>

```text

```

---

<br>

<p align="center">
  <b>🧠 Chain-of-Thought</b> &nbsp;·&nbsp; <b>📊 3 Custom Metrics</b> &nbsp;·&nbsp; <b>⚔️ Gemini vs DeepSeek</b> &nbsp;·&nbsp; <b>🌐 Premium Web UI</b>
</p>

<br>

---

## 🎯 Overview

**Mailcraft** is a production-ready email generation system. You provide **Intent**, **Key Facts**, and a **Tone** — it returns a polished, professional email via Chain-of-Thought prompting. Every email is scored across three custom metrics, and you can pit models head-to-head with auto-generated analysis.

<br>

<div align="center">
<table>
<tr>
<td width="55%" valign="top">

### ✨ Key Features
- **🧠 Chain-of-Thought Prompting** — 5-phase internal reasoning (Analyze → Weave → Calibrate → Plan → Compose)
- **📊 3 Custom Metrics** — Semantic (FIS), LLM-judged (TAS), and rule-based (SCS) evaluation
- **⚔️ Model Comparison** — Gemini vs DeepSeek with auto-generated winner analysis
- **🌐 Premium Web UI** — Dark gold-accented dashboard with real-time scoring, animations, and responsive layout
- **📦 CLI Pipeline** — Run evaluations from the terminal with caching
- **📋 10 Test Scenarios** — Diverse email use cases with human-written references

</td>
<td width="45%" valign="top">

### 🏗️ Architecture
```
  Intent · Facts · Tone
          │
          ▼
┌────────────────────┐
│  prompt_templates  │  CoT 5-Phase Prompt
└────────┬───────────┘
         │
┌────────▼───────────┐
│  email_generator   │  Gemini / DeepSeek API
└────────┬───────────┘
         │
┌────────▼───────────┐
│     evaluator      │  Evaluation Orchestrator
└────┬──────────┬────┘
     │          │
┌────▼──┐  ┌────▼────────┐
│metrics│  │report_gener.│
│FIS TAS│  │CSV/JSON/CLI │
│  SCS  │  │             │
└───────┘  └─────────────┘
```

</td>
</tr>
</table>
</div>

<br>

---

## 🚀 Quick Start

<br>

### Prerequisites

| Requirement | Details |
|------------|---------|
| **Python** | 3.11+ |
| **Gemini API Key** | [Get one free →](https://aistudio.google.com/apikey) |
| **DeepSeek API Key** | OpenAI-compatible endpoint |

<br>

### Installation

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd EmailAgent

# 2. Create and activate virtual environment (recommended)
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up API keys
cp .env.example .env
# Edit .env with your actual keys
```

<br>

---

## 🖥️ Usage

<br>

### 🌐 Web UI (Recommended)

Launch the interactive dashboard:

```bash
python app.py
```

Open **[http://127.0.0.1:5050](http://127.0.0.1:5050)** in your browser.

| Section | What it does |
|---------|-------------|
| ✏️ **Compose** | Enter intent, facts & tone → instant AI email with live scoring |
| 📊 **Metrics** | Explains the 3 custom evaluation dimensions |
| 📋 **Scenarios** | Browse all 10 pre-built test cases with human reference emails |
| 🧪 **Evaluate All** | Run the full 10-scenario pipeline on one provider |
| ⚔️ **Comparison** | Head-to-head Gemini vs DeepSeek with analysis |

<br>

### ⌨️ CLI Mode

**Single model evaluation:**
```bash
python scripts/run_evaluation.py                     # Gemini (default)
python scripts/run_evaluation.py --provider deepseek  # DeepSeek
python scripts/run_evaluation.py --skip-generation   # Use cached emails
```

**Full comparison pipeline:**
```bash
python scripts/run_comparison.py
python scripts/run_comparison.py --skip-generation   # Use cached emails only
```

<br>

---

## 🧠 Chain-of-Thought Prompting

The system uses an **advanced Chain-of-Thought (CoT)** technique — the model reasons through **5 internal phases** before composing the final email.

<br>

<div align="center">

```
┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│  Analyze │───▶│  Weave   │───▶│ Calibrate│───▶│   Plan   │───▶│  Compose │
│  Intent  │    │  Facts   │    │   Tone   │    │ Structure│    │          │
└──────────┘    └──────────┘    └──────────┘    └──────────┘    └──────────┘
```

</div>

<br>

| Phase | What it does |
|-------|-------------|
| **1. Analyze Intent** | Determines the email's core purpose and desired outcome |
| **2. Weave Facts** | Maps each key fact to its natural narrative position |
| **3. Calibrate Tone** | Selects vocabulary, sentence structures, and formality level |
| **4. Plan Structure** | Designs full anatomy — subject → greeting → body → CTA → closing → signature |
| **5. Compose** | Writes the final email following the plan |

> **Output:** Only the final email text — no reasoning leaked to the user.

<br>

---

## 📊 Custom Evaluation Metrics

Three purpose-built metrics for email quality assessment.

<br>

<div align="center">

| # | Metric | Method | Range | Description |
|---|--------|--------|-------|-------------|
| 1 | **Fact Inclusion Score (FIS)** | 🔬 Embedding-based | **0.0 – 1.0** | Semantic presence of key facts via `all-MiniLM-L6-v2` embeddings + cosine similarity (≥ 0.75 threshold). Captures paraphrased content. |
| 2 | **Tone Adherence Score (TAS)** | 🤖 LLM-as-a-Judge | **0 – 100** | 5-dimension evaluation: formality, word choice, sentence structure, emotional register, tone consistency. Judged by a separate LLM with a structured rubric. |
| 3 | **Structural Completeness (SCS)** | 📏 Rule-based | **0.0 – 1.0** | 6 email elements via regex: subject line, greeting, body paragraphs, call-to-action, closing, signature. Fast and transparent. |

</div>

<br>

### Overall Score Formula

```
Overall = (FIS × 100 + TAS + SCS × 100) / 3
```

<br>

---

## 🤖 Models Compared

<br>

| Provider | Model | Type | Strengths |
|----------|-------|------|-----------|
| ✨ **Google Gemini** | `gemini-2.5-flash` | Proprietary, cloud-hosted | Strong reasoning, fast inference, excellent instruction following |
| 🧠 **DeepSeek** | `deepseek-v4-pro` | OpenAI-compatible API | Strong reasoning, open-weight architecture, cost-effective inference |

Both models receive the **identical Chain-of-Thought prompt** for a fair, controlled comparison.

<br>

---

## 📁 Project Structure

<br>

```
EmailAgent/
├── app.py                     # 🌐 Flask web UI (premium dashboard)
├── config.py                  # ⚙️ Central configuration
├── requirements.txt           # 📦 Dependencies
├── .env.example               # 🔑 API key template
│
├── src/
│   ├── prompt_templates.py    # 🧠 CoT prompt builder
│   ├── email_generator.py     # 📨 Gemini + DeepSeek generation
│   ├── metrics.py             # 📊 FIS · TAS · SCS
│   ├── evaluator.py           # 🔬 Evaluation orchestrator
│   └── report_generator.py    # 📈 CSV / JSON / Console
│
├── scripts/
│   ├── run_evaluation.py      # 🔄 Single-model pipeline
│   └── run_comparison.py      # ⚔️ Model comparison
│
├── templates/
│   └── email_ui.html          # 🎨 Premium UI template
│
├── data/
│   ├── test_scenarios.json    # 📋 10 evaluation scenarios
│   ├── human_reference_emails.json  # 📄 Human references
│   └── results/               # 📊 CSV, JSON, cache
│
└── final_report/              # 📋 Comparative analysis
```

<br>

---

## 📂 Output Files

<br>

| File | Contents |
|------|----------|
| `data/results/gemini_results.csv` / `.json` | Per-scenario scores for Gemini |
| `data/results/deepseek_results.csv` / `.json` | Per-scenario scores for DeepSeek |
| `data/results/comparison_results.csv` / `.json` | Side-by-side comparison |
| `data/results/_gemini_emails_cache.json` | Cached Gemini-generated emails |
| `data/results/_deepseek_emails_cache.json` | Cached DeepSeek-generated emails |
| `final_report/comparative_analysis.txt` | Written analysis with winner, failure mode, recommendation |

<br>

---

## 🧪 Test Scenarios

<br>

10 diverse scenarios covering common professional email use cases:

| # | Scenario | Tone |
|---|----------|------|
| 1 | Follow up after a client meeting with next steps | Formal |
| 2 | Request proposal details from a vendor | Formal |
| 3 | Apologize for delayed product shipment | Empathetic |
| 4 | Introduce new team member | Enthusiastic |
| 5 | Propose partnership opportunity | Persuasive |
| 6 | Respond to customer complaint about bugs | Apologetic |
| 7 | Schedule project kickoff meeting | Casual |
| 8 | Send thank-you after job interview | Warm |
| 9 | Provide project status update to stakeholders | Confident |
| 10 | Negotiate contract renewal with better terms | Confident |

<br>

---

## 🔧 Configuration

<br>

| Setting | Default | Description |
|---------|---------|-------------|
| `GEMINI_MODEL` | `gemini-2.5-flash` | Google Gemini model ID |
| `DEEPSEEK_MODEL` | `deepseek-v4-pro` | DeepSeek model ID |
| `DEEPSEEK_BASE_URL` | `https://yuanyuaicloud.cn` | DeepSeek API base |
| `JUDGE_MODEL` | `gemini-2.5-flash` | LLM-as-Judge model |
| `FIS_SIMILARITY_THRESHOLD` | `0.75` | Cosine similarity threshold |

<br>

---

## 🛠️ Tech Stack

<br>

| Category | Technology |
|----------|-----------|
| **Frontend** | HTML5 · CSS3 · Vanilla JS · DM Sans |
| **Backend** | Python 3.11+ · Flask |
| **LLM Providers** | Google Gemini API · DeepSeek (OpenAI-compatible) |
| **Embeddings** | sentence-transformers (all-MiniLM-L6-v2) |
| **Data** | JSON · CSV · NumPy · Pandas · scikit-learn |

<br>

---

## 📋 Deliverables

<br>

- ✅ **Chain-of-Thought Prompt** — Documented in `src/prompt_templates.py`
- ✅ **3 Custom Metrics** — Implemented in `src/metrics.py`
- ✅ **Evaluation Pipeline** — CSV/JSON output in `data/results/`
- ✅ **Comparative Analysis** — Auto-generated in `final_report/`
- ✅ **Premium Web UI** — Interactive dashboard at `http://127.0.0.1:5050`

<br>

---

## 📄 License

This project is built as an AI Engineer Candidate Assessment. All code is provided for evaluation purposes.

<br>

---

<div align="center">

<br>

**Built with ❤️ using Chain-of-Thought prompting · Gemini · DeepSeek · sentence-transformers**

<br>

<p>
  <sub>
    <em>Developed by</em><br>
    <strong><a href="https://www.linkedin.com/in/shaikatsk/" target="_blank" rel="noopener" style="color: #d4a853; text-decoration: none;">Shaikat Sharma</a></strong>
  </sub>
</p>

<br>

</div>