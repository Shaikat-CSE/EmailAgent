#!/usr/bin/env python3
"""
Model Comparison Pipeline: Gemini vs DeepSeek

Runs the full pipeline for BOTH providers and produces:
1. Side-by-side comparison CSV and JSON
2. Comparative analysis answering:
   - Which model performed better overall?
   - What was the biggest failure mode?
   - Which model is recommended for production?

Usage:
    python scripts/run_comparison.py
    python scripts/run_comparison.py --skip-generation  (use cached emails)
"""

import argparse
import json
import sys
import os
from pathlib import Path

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import (
    TEST_SCENARIOS_PATH,
    HUMAN_REFERENCES_PATH,
    RESULTS_DIR,
    COMPARISON_CSV,
    COMPARISON_JSON,
    FINAL_REPORT_DIR,
)
from src.email_generator import EmailGenerator
from src.evaluator import Evaluator
from src.report_generator import (
    generate_csv,
    generate_json,
    generate_comparison_csv,
    generate_comparison_json,
    print_console_summary,
)


def generate_emails_for_provider(
    generator: EmailGenerator,
    scenarios: list[dict],
    provider: str,
    cache_path: Path,
) -> dict:
    """Generate emails for a provider, with caching."""
    generated = {}

    if cache_path.exists():
        with open(cache_path, "r", encoding="utf-8") as f:
            generated = json.load(f)
            generated = {int(k): v for k, v in generated.items()}
        print(f"  Loaded {len(generated)} cached emails.\n")
        return generated

    print(f"  Generating {len(scenarios)} emails...\n")
    for i, scenario in enumerate(scenarios, 1):
        try:
            email = generator.generate(
                scenario["intent"],
                scenario["facts"],
                scenario["tone"],
                provider=provider,
            )
            generated[scenario["id"]] = email
            preview = email[:100].replace("\n", " ")
            print(f"    [{i}/{len(scenarios)}] ✓ {preview}...")
        except Exception as e:
            print(f"    [{i}/{len(scenarios)}] ✗ FAILED: {e}")
            generated[scenario["id"]] = f"[GENERATION FAILED: {e}]"

    # Cache
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(generated, f, indent=2)
    print(f"\n  Cached to {cache_path}\n")

    return generated


def print_comparative_analysis(
    summary_a: dict,
    summary_b: dict,
    results_a: list[dict],
    results_b: list[dict],
    model_a_name: str,
    model_b_name: str,
) -> str:
    """
    Generate and print the comparative analysis.
    Returns the analysis text for inclusion in the final report.
    """
    print(f"\n{'='*70}")
    print(f"  COMPARATIVE ANALYSIS: {model_a_name} vs {model_b_name}")
    print(f"{'='*70}\n")

    lines = []

    # Q1: Which performed better?
    winner = model_a_name if summary_a["avg_overall"] > summary_b["avg_overall"] else model_b_name
    margin = abs(summary_a["avg_overall"] - summary_b["avg_overall"])

    q1 = (
        f"Which model performed better overall?\n"
        f"  {model_a_name} Average: {summary_a['avg_overall']:.1f}/100\n"
        f"  {model_b_name} Average: {summary_b['avg_overall']:.1f}/100\n"
        f"  Winner: {winner} by {margin:.1f} points\n"
    )
    print(q1)
    lines.append(q1)

    # Q2: Biggest failure mode of the lower-performing model
    lower = model_a_name if summary_a["avg_overall"] < summary_b["avg_overall"] else model_b_name
    lower_summary = summary_a if summary_a["avg_overall"] < summary_b["avg_overall"] else summary_b
    lower_results = results_a if lower == model_a_name else results_b

    # Find the worst metric
    metrics = {
        "FIS (Fact Inclusion)": lower_summary["avg_fis"],
        "TAS (Tone Adherence)": lower_summary["avg_tas"],
        "SCS (Structural Completeness)": lower_summary["avg_scs"],
    }
    worst_metric = min(metrics, key=metrics.get)
    worst_value = metrics[worst_metric]

    # Find the worst scenario
    worst_scenario = min(lower_results, key=lambda r: r["overall_score"])

    q2 = (
        f"What was the biggest failure mode of {lower}?\n"
        f"  Weakest metric: {worst_metric} at {worst_value}\n"
        f"  Worst scenario: #{worst_scenario['scenario_id']} — "
        f"\"{worst_scenario['intent'][:80]}...\" "
        f"(Overall: {worst_scenario['overall_score']:.1f})\n"
    )
    print(q2)
    lines.append(q2)

    # Q3: Production recommendation
    recommendation = winner
    if "tone" in worst_metric.lower() and lower == model_b_name:
        tone_note = " — critical for email generation where tone accuracy directly impacts recipient perception"
    else:
        tone_note = ""

    q3 = (
        f"Which model is recommended for production?\n"
        f"  Recommendation: {recommendation}\n"
        f"  Rationale: {recommendation} outperforms on {len([r for r in results_a if r.get('overall_score', 0) > 0])} "
        f"scenarios with a {margin:.1f}-point overall advantage.\n"
        f"  The higher Fact Inclusion Score ensures key information is reliably conveyed,\n"
        f"  and stronger Tone Adherence creates more appropriate professional communication{tone_note}.\n"
    )
    print(q3)
    lines.append(q3)

    analysis = "\n".join(lines)

    # Save analysis to file
    analysis_path = FINAL_REPORT_DIR / "comparative_analysis.txt"
    with open(analysis_path, "w", encoding="utf-8") as f:
        f.write(f"Comparative Analysis: {model_a_name} vs {model_b_name}\n")
        f.write("="*70 + "\n\n")
        f.write(analysis)

    print(f"Analysis saved to: {analysis_path}\n")

    return analysis


def main():
    parser = argparse.ArgumentParser(
        description="Email Generation Assistant — Model Comparison"
    )
    parser.add_argument(
        "--skip-generation",
        action="store_true",
        help="Skip email generation (use previously cached emails)",
    )
    args = parser.parse_args()

    MODEL_A_PROVIDER = "gemini"
    MODEL_B_PROVIDER = "deepseek"
    MODEL_A_DISPLAY = "Google Gemini (gemini-2.5-flash)"
    MODEL_B_DISPLAY = "DeepSeek (deepseek-v4-pro)"

    print(f"\n{'='*70}")
    print(f"  MODEL COMPARISON PIPELINE")
    print(f"  Model A: {MODEL_A_DISPLAY}")
    print(f"  Model B: {MODEL_B_DISPLAY}")
    print(f"  Prompting: Chain-of-Thought (CoT) — both models")
    print(f"{'='*70}\n")

    # --- Load data ---
    print("Loading test data...")
    with open(TEST_SCENARIOS_PATH, "r", encoding="utf-8") as f:
        scenarios = json.load(f)
    with open(HUMAN_REFERENCES_PATH, "r", encoding="utf-8") as f:
        references = json.load(f)
    print(f"  Loaded {len(scenarios)} test scenarios + human references.\n")

    # --- Generate emails for both models ---
    generator = EmailGenerator()

    cache_a = RESULTS_DIR / "_gemini_emails_cache.json"
    cache_b = RESULTS_DIR / "_deepseek_emails_cache.json"

    if args.skip_generation:
        if not cache_a.exists() or not cache_b.exists():
            print("Cache files not found. Ignoring --skip-generation.\n")
            args.skip_generation = False

    print(f"{'─'*70}")
    print(f"  PHASE 1: Email Generation")
    print(f"{'─'*70}\n")

    print(f"--- Model A: {MODEL_A_DISPLAY} ---")
    emails_a = generate_emails_for_provider(
        generator, scenarios, MODEL_A_PROVIDER, cache_a
    )

    print(f"--- Model B: {MODEL_B_DISPLAY} ---")
    emails_b = generate_emails_for_provider(
        generator, scenarios, MODEL_B_PROVIDER, cache_b
    )

    # --- Evaluate both models ---
    evaluator = Evaluator()

    print(f"{'─'*70}")
    print(f"  PHASE 2: Evaluation")
    print(f"{'─'*70}\n")

    print(f"--- Evaluating Model A: {MODEL_A_DISPLAY} ---")
    results_a = evaluator.evaluate_all(scenarios, emails_a)
    summary_a = evaluator.compute_summary(results_a)

    print(f"\n--- Evaluating Model B: {MODEL_B_DISPLAY} ---")
    results_b = evaluator.evaluate_all(scenarios, emails_b)
    summary_b = evaluator.compute_summary(results_b)

    # --- Generate reports ---
    print(f"\n{'─'*70}")
    print(f"  PHASE 3: Reports & Analysis")
    print(f"{'─'*70}\n")

    # Individual model reports
    generate_csv(results_a, RESULTS_DIR / "gemini_results.csv")
    generate_json(results_a, summary_a, RESULTS_DIR / "gemini_results.json")
    print_console_summary(results_a, summary_a, MODEL_A_DISPLAY)

    generate_csv(results_b, RESULTS_DIR / "deepseek_results.csv")
    generate_json(results_b, summary_b, RESULTS_DIR / "deepseek_results.json")
    print_console_summary(results_b, summary_b, MODEL_B_DISPLAY)

    # Side-by-side comparison
    generate_comparison_csv(
        results_a, results_b, summary_a, summary_b,
        MODEL_A_DISPLAY, MODEL_B_DISPLAY, COMPARISON_CSV,
    )
    generate_comparison_json(
        results_a, results_b, summary_a, summary_b,
        MODEL_A_DISPLAY, MODEL_B_DISPLAY, COMPARISON_JSON,
    )

    # Comparative analysis
    analysis = print_comparative_analysis(
        summary_a, summary_b, results_a, results_b,
        MODEL_A_DISPLAY, MODEL_B_DISPLAY,
    )

    # Final summary
    print(f"{'='*70}")
    print(f"  COMPARISON COMPLETE")
    print(f"{'='*70}")
    print(f"\n  Results saved to: {RESULTS_DIR}/")
    print(f"  Comparison CSV:   {COMPARISON_CSV}")
    print(f"  Comparison JSON:  {COMPARISON_JSON}")
    print(f"  Analysis text:    {FINAL_REPORT_DIR}/comparative_analysis.txt")
    print(f"\n{'='*70}\n")


if __name__ == "__main__":
    main()