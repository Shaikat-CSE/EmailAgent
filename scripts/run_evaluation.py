#!/usr/bin/env python3
"""
Single-Model Evaluation Pipeline

Runs the full email generation → evaluation → report pipeline
for a single provider (default: Gemini).

Usage:
    python scripts/run_evaluation.py
    python scripts/run_evaluation.py --provider deepseek
"""

import argparse
import json
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import (
    TEST_SCENARIOS_PATH,
    HUMAN_REFERENCES_PATH,
    MODEL_A_RESULTS_CSV,
    MODEL_A_RESULTS_JSON,
)
from src.email_generator import EmailGenerator
from src.evaluator import Evaluator
from src.report_generator import (
    generate_csv,
    generate_json,
    print_console_summary,
)


def main():
    parser = argparse.ArgumentParser(
        description="Email Generation Assistant — Single Model Evaluation"
    )
    parser.add_argument(
        "--provider",
        choices=["gemini", "deepseek"],
        default="gemini",
        help="LLM provider to use (default: gemini)",
    )
    parser.add_argument(
        "--skip-generation",
        action="store_true",
        help="Skip email generation (use previously generated emails from JSON)",
    )
    args = parser.parse_args()

    provider = args.provider
    model_display = {
        "gemini": "Google Gemini (gemini-2.5-flash)",
        "deepseek": "DeepSeek (deepseek-v4-pro)",
    }[provider]

    print(f"\n{'='*70}")
    print(f"  EMAIL GENERATION ASSISTANT — EVALUATION PIPELINE")
    print(f"  Provider: {model_display}")
    print(f"  Prompting Technique: Chain-of-Thought (CoT)")
    print(f"{'='*70}\n")

    # --- Load test scenarios ---
    print("Loading test scenarios...")
    with open(TEST_SCENARIOS_PATH, "r", encoding="utf-8") as f:
        scenarios = json.load(f)
    print(f"  Loaded {len(scenarios)} test scenarios.\n")

    # --- Load human reference emails ---
    with open(HUMAN_REFERENCES_PATH, "r", encoding="utf-8") as f:
        references = json.load(f)
    print(f"  Loaded {len(references)} human reference emails.\n")

    # --- Generate emails ---
    generated_emails = {}

    if args.skip_generation:
        # Try to load previously generated emails
        cache_path = MODEL_A_RESULTS_JSON.parent / f"{provider}_generated_emails.json"
        if cache_path.exists():
            with open(cache_path, "r", encoding="utf-8") as f:
                generated_emails = json.load(f)
                # Convert string keys back to int
                generated_emails = {int(k): v for k, v in generated_emails.items()}
            print(f"Loaded {len(generated_emails)} previously generated emails.\n")
        else:
            print("No cached emails found. Generating new ones.\n")

    if not generated_emails:
        generator = EmailGenerator()
        print(f"Generating emails using {provider}...\n")

        for i, scenario in enumerate(scenarios, 1):
            intent = scenario["intent"]
            facts = scenario["facts"]
            tone = scenario["tone"]

            print(f"  [{i}/{len(scenarios)}] Generating: \"{intent[:60]}...\" [{tone}]")
            try:
                email = generator.generate(intent, facts, tone, provider=provider)
                generated_emails[scenario["id"]] = email
                # Print first 120 chars of generated email
                preview = email[:120].replace("\n", " ")
                print(f"           → {preview}...")
            except Exception as e:
                print(f"           ✗ FAILED: {e}")
                generated_emails[scenario["id"]] = f"[GENERATION FAILED: {e}]"

        # Cache generated emails
        cache_path = MODEL_A_RESULTS_JSON.parent / f"{provider}_generated_emails.json"
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(generated_emails, f, indent=2)

        print(f"\nGenerated {len(generated_emails)} emails. Cached to {cache_path}\n")

    # --- Evaluate ---
    evaluator = Evaluator()
    print("Running evaluation...\n")
    results = evaluator.evaluate_all(scenarios, generated_emails)

    # --- Compute summary ---
    summary = evaluator.compute_summary(results)

    # --- Generate reports ---
    print(f"\n{'='*70}")
    print("  GENERATING REPORTS")
    print(f"{'='*70}")

    out_csv = str(MODEL_A_RESULTS_CSV).replace("gemini", provider)
    out_json = str(MODEL_A_RESULTS_JSON).replace("gemini", provider)

    generate_csv(results, Path(out_csv) if not isinstance(out_csv, Path) else out_csv)
    generate_json(results, summary,
                  Path(out_json) if not isinstance(out_json, Path) else out_json)

    # --- Console summary ---
    print_console_summary(results, summary, model_display)

    print(f"\n{'='*70}")
    print(f"  PIPELINE COMPLETE")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    from pathlib import Path
    main()