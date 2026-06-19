#!/usr/bin/env python3
"""
Premium Flask Web UI for the Email Generation Assistant.
Provides an interactive interface for generating, evaluating, and comparing emails.
"""

import json
import sys
import os
from pathlib import Path
from datetime import datetime

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, request, jsonify

from config import (
    TEST_SCENARIOS_PATH,
    HUMAN_REFERENCES_PATH,
    RESULTS_DIR,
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

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Lazy-loaded singletons
# ---------------------------------------------------------------------------
_generator = None
_evaluator = None


def get_generator():
    global _generator
    if _generator is None:
        _generator = EmailGenerator()
    return _generator


def get_evaluator():
    global _evaluator
    if _evaluator is None:
        _evaluator = Evaluator()
    return _evaluator


# ---------------------------------------------------------------------------
# Data helpers
# ---------------------------------------------------------------------------

def load_scenarios():
    with open(TEST_SCENARIOS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_references():
    with open(HUMAN_REFERENCES_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def find_reference(scenario_id: int) -> str:
    refs = load_references()
    for ref in refs:
        if ref["id"] == scenario_id:
            return ref["reference_email"]
    return ""


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    """Render the main UI."""
    return render_template("email_ui.html")


@app.route("/api/scenarios")
def api_scenarios():
    """Return all test scenarios (minus heavy nested data)."""
    scenarios = load_scenarios()
    for s in scenarios:
        ref = find_reference(s["id"])
        s["reference_email"] = ref[:200] + "..." if len(ref) > 200 else ref
    return jsonify({"scenarios": scenarios})


@app.route("/api/generate", methods=["POST"])
def api_generate():
    """Generate a single email from user-provided intent, facts, and tone."""
    data = request.get_json()
    intent = data.get("intent", "")
    facts = data.get("facts", [])
    tone = data.get("tone", "formal")
    provider = data.get("provider", "gemini")

    if not intent or not facts:
        return jsonify({"error": "Intent and at least one fact are required."}), 400

    try:
        generator = get_generator()
        email = generator.generate(intent, facts, tone, provider=provider)

        # Evaluate this single email on the fly
        evaluator = get_evaluator()
        scenario = {"id": 0, "intent": intent, "facts": facts, "tone": tone}
        result = evaluator.evaluate_scenario(scenario, email, 1, 1)

        return jsonify({
            "email": email,
            "scores": {
                "fis": result["fis_score"],
                "tas": result["tas_score"],
                "scs": result["scs_score"],
                "overall": result["overall_score"],
                "tas_breakdown": result.get("tas_breakdown", {}),
                "scs_details": result.get("scs_details", {}),
            }
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/evaluate/all", methods=["POST"])
def api_evaluate_all():
    """Generate + evaluate emails for ALL scenarios for a given provider."""
    data = request.get_json()
    provider = data.get("provider", "gemini")

    scenarios = load_scenarios()
    generator = get_generator()

    # Generate emails
    generated = {}
    results = []
    errors = []
    total = len(scenarios)

    for i, scenario in enumerate(scenarios):
        try:
            email = generator.generate(
                scenario["intent"], scenario["facts"], scenario["tone"],
                provider=provider,
            )
            generated[scenario["id"]] = email
        except Exception as e:
            generated[scenario["id"]] = f"[GENERATION FAILED]"
            errors.append({"scenario_id": scenario["id"], "error": str(e)})

    # Evaluate
    evaluator = get_evaluator()
    results = evaluator.evaluate_all(scenarios, generated)
    summary = evaluator.compute_summary(results)

    # Save reports
    model_key = provider
    csv_path = RESULTS_DIR / f"{model_key}_results.csv"
    json_path = RESULTS_DIR / f"{model_key}_results.json"

    generate_csv(results, csv_path)
    generate_json(results, summary, json_path)

    return jsonify({
        "results": results,
        "summary": summary,
        "errors": errors,
        "saved_to": {
            "csv": str(csv_path),
            "json": str(json_path),
        },
    })


@app.route("/api/compare", methods=["POST"])
def api_compare():
    """Run full comparison between Gemini and DeepSeek."""
    scenarios = load_scenarios()
    generator = get_generator()
    evaluator = get_evaluator()

    providers = {"gemini": "Google Gemini (gemini-2.5-flash)", "deepseek": "DeepSeek (deepseek-v4-pro)"}
    all_emails = {}
    all_results = {}
    all_summaries = {}

    for provider, display_name in providers.items():
        generated = {}
        for scenario in scenarios:
            try:
                email = generator.generate(
                    scenario["intent"], scenario["facts"], scenario["tone"],
                    provider=provider,
                )
                generated[scenario["id"]] = email
            except Exception:
                generated[scenario["id"]] = "[GENERATION FAILED]"
        all_emails[provider] = generated

        results = evaluator.evaluate_all(scenarios, generated)
        summary = evaluator.compute_summary(results)
        all_results[provider] = results
        all_summaries[provider] = summary

        # Save individual reports
        generate_csv(results, RESULTS_DIR / f"{provider}_results.csv")
        generate_json(results, summary, RESULTS_DIR / f"{provider}_results.json")

    # Save comparison reports
    generate_comparison_csv(
        all_results["gemini"], all_results["deepseek"],
        all_summaries["gemini"], all_summaries["deepseek"],
        providers["gemini"], providers["deepseek"],
        RESULTS_DIR / "comparison_results.csv",
    )
    generate_comparison_json(
        all_results["gemini"], all_results["deepseek"],
        all_summaries["gemini"], all_summaries["deepseek"],
        providers["gemini"], providers["deepseek"],
        RESULTS_DIR / "comparison_results.json",
    )

    # Determine winner
    gemini_overall = all_summaries["gemini"]["avg_overall"]
    deepseek_overall = all_summaries["deepseek"]["avg_overall"]
    winner = "gemini" if gemini_overall > deepseek_overall else "deepseek"
    margin = abs(gemini_overall - deepseek_overall)

    # Determine biggest failure mode of loser
    loser = "deepseek" if winner == "gemini" else "gemini"
    loser_summary = all_summaries[loser]
    loser_metrics = {
        "Fact Inclusion (FIS)": loser_summary["avg_fis"],
        "Tone Adherence (TAS)": loser_summary["avg_tas"],
        "Structural Completeness (SCS)": loser_summary["avg_scs"],
    }
    worst_metric = min(loser_metrics, key=loser_metrics.get)
    worst_value = loser_metrics[worst_metric]

    # Find worst scenario for loser
    worst_scenario = min(all_results[loser], key=lambda r: r["overall_score"])

    return jsonify({
        "gemini": {
            "results": all_results["gemini"],
            "summary": all_summaries["gemini"],
        },
        "deepseek": {
            "results": all_results["deepseek"],
            "summary": all_summaries["deepseek"],
        },
        "analysis": {
            "winner": winner.title(),
            "winner_display": f"{winner.title()} ({providers[winner]})",
            "gemini_overall": gemini_overall,
            "deepseek_overall": deepseek_overall,
            "margin": round(margin, 1),
            "loser": loser.title(),
            "worst_metric": worst_metric,
            "worst_metric_value": round(worst_value, 2) if isinstance(worst_value, float) else worst_value,
            "worst_scenario": worst_scenario,
        },
    })


@app.route("/api/results/<provider>")
def api_get_results(provider: str):
    """Return cached results for a given provider."""
    json_path = RESULTS_DIR / f"{provider}_results.json"
    if json_path.exists():
        with open(json_path, "r", encoding="utf-8") as f:
            return jsonify(json.load(f))
    return jsonify({"error": "No cached results found."}), 404


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Ensure templates directory exists
    template_dir = Path(__file__).parent / "templates"
    template_dir.mkdir(exist_ok=True)

    print(f"\n{'='*60}")
    print(f"  Email Generation Assistant")
    print(f"  Running at: http://127.0.0.1:5050")
    print(f"{'='*60}\n")

    app.run(debug=True, port=5050)