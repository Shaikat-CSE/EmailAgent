"""
Central configuration for the Email Generation Assistant.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# --- Paths ---
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RESULTS_DIR = DATA_DIR / "results"
FINAL_REPORT_DIR = BASE_DIR / "final_report"

# Ensure output directories exist
RESULTS_DIR.mkdir(parents=True, exist_ok=True)
FINAL_REPORT_DIR.mkdir(parents=True, exist_ok=True)

# --- API Keys (loaded from .env) ---
load_dotenv(BASE_DIR / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://yuanyuaicloud.cn")

# --- Model Identifiers ---
# Gemini model (Google's flagship)
GEMINI_MODEL = "gemini-2.5-flash"

# DeepSeek model (replaces Groq)
DEEPSEEK_MODEL = "deepseek-v4-pro"

# Judge model (used for LLM-as-a-Judge in Tone Adherence Score)
JUDGE_MODEL_PROVIDER = "gemini"  # "gemini" or "deepseek"
JUDGE_MODEL = "gemini-2.5-flash"

# --- Metric Thresholds ---
# Fact Inclusion Score: cosine similarity threshold for a fact to count as "included"
FIS_SIMILARITY_THRESHOLD = 0.75

# --- File Paths ---
TEST_SCENARIOS_PATH = DATA_DIR / "test_scenarios.json"
HUMAN_REFERENCES_PATH = DATA_DIR / "human_reference_emails.json"

# Output paths
MODEL_A_RESULTS_CSV = RESULTS_DIR / "gemini_results.csv"
MODEL_A_RESULTS_JSON = RESULTS_DIR / "gemini_results.json"
MODEL_B_RESULTS_CSV = RESULTS_DIR / "deepseek_results.csv"
MODEL_B_RESULTS_JSON = RESULTS_DIR / "deepseek_results.json"
COMPARISON_CSV = RESULTS_DIR / "comparison_results.csv"
COMPARISON_JSON = RESULTS_DIR / "comparison_results.json"