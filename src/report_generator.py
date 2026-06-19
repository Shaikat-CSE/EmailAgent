"""
Report Generator — produces structured evaluation output.

Generates:
- CSV files with per-scenario scores
- JSON files with full evaluation data including breakdowns
- Console summary tables
- Comparative analysis between two models
"""

import csv
import json
from pathlib import Path
from datetime import datetime


def generate_csv(results: list[dict], output_path: Path) -> None:
    """
    Generate a CSV report from evaluation results.

    Args:
        results: List of evaluation result dicts
        output_path: Path to write the CSV file
    """
    if not results:
        print("No results to write to CSV.")
        return

    fieldnames = [
        "scenario_id",
        "intent",
        "tone",
        "num_facts",
        "fis_score",
        "tas_score",
        "scs_score",
        "overall_score",
    ]

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in results:
            writer.writerow({k: r.get(k, "") for k in fieldnames})

    print(f"CSV report saved to: {output_path}")


def generate_json(results: list[dict], summary: dict, output_path: Path) -> None:
    """
    Generate a full JSON report with all evaluation data.

    Args:
        results: List of evaluation result dicts
        summary: Aggregate statistics dict
        output_path: Path to write the JSON file
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    report = {
        "generated_at": datetime.now().isoformat(),
        "summary": summary,
        "metric_definitions": {
            "fis": {
                "name": "Fact Inclusion Score",
                "description": "Percentage of key facts semantically present in the generated email, measured via sentence embeddings and cosine similarity.",
                "range": "0.0 to 1.0",
                "method": "Automated — sentence-transformers (all-MiniLM-L6-v2) + cosine similarity threshold (0.75)",
            },
            "tas": {
                "name": "Tone Adherence Score",
                "description": "Evaluates how accurately the generated email reflects the requested tone across 5 dimensions: formality, word choice, sentence structure, emotional register, and tone consistency.",
                "range": "0 to 100",
                "method": "LLM-as-a-Judge — structured rubric evaluated by a separate LLM call",
            },
            "scs": {
                "name": "Structural Completeness Score",
                "description": "Checks for 6 professional email structural elements: subject line, greeting, body paragraphs, call-to-action, closing, and signature.",
                "range": "0.0 to 1.0",
                "method": "Rule-based — regex patterns and heuristics",
            },
        },
        "scenario_results": results,
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"JSON report saved to: {output_path}")


def print_console_summary(results: list[dict], summary: dict, model_name: str) -> None:
    """
    Print a formatted summary table to the console.

    Args:
        results: List of evaluation result dicts
        summary: Aggregate statistics dict
        model_name: Name of the model/provider for display
    """
    print(f"\n{'='*70}")
    print(f"  EVALUATION RESULTS — {model_name}")
    print(f"{'='*70}")
    print(f"  Scenarios evaluated: {summary.get('num_scenarios', 0)}")
    print(f"  {'─'*50}")
    print(f"  {'Metric':<35} {'Average':>10} {'Range':>20}")
    print(f"  {'─'*50}")
    print(f"  {'Fact Inclusion Score (FIS)':<35} "
          f"{summary.get('avg_fis', 0):>8.2%}  "
          f"({summary.get('min_fis', 0):.0%}–{summary.get('max_fis', 0):.0%})")
    print(f"  {'Tone Adherence Score (TAS)':<35} "
          f"{summary.get('avg_tas', 0):>8.1f}  "
          f"({summary.get('min_tas', 0)}–{summary.get('max_tas', 0)})")
    print(f"  {'Structural Completeness (SCS)':<35} "
          f"{summary.get('avg_scs', 0):>8.2%}  "
          f"({summary.get('min_scs', 0):.0%}–{summary.get('max_scs', 0):.0%})")
    print(f"  {'─'*50}")
    print(f"  {'OVERALL AVERAGE SCORE':<35} "
          f"{summary.get('avg_overall', 0):>8.1f}")
    print(f"{'='*70}\n")

    # Per-scenario table
    print(f"  {'ID':<4} {'Intent':<40} {'Tone':<14} {'FIS':>6} {'TAS':>5} {'SCS':>6} {'Overall':>7}")
    print(f"  {'─'*4} {'─'*40} {'─'*14} {'─'*6} {'─'*5} {'─'*6} {'─'*7}")
    for r in results:
        print(f"  {r['scenario_id']:<4} {r['intent'][:38]:<40} {r['tone']:<14} "
              f"{r['fis_score']:>6.2%} {r['tas_score']:>5.0f} {r['scs_score']:>6.2%} {r['overall_score']:>7.1f}")
    print()


def generate_comparison_csv(
    results_a: list[dict],
    results_b: list[dict],
    summary_a: dict,
    summary_b: dict,
    model_a_name: str,
    model_b_name: str,
    output_path: Path,
) -> None:
    """
    Generate a side-by-side comparison CSV between two models.

    Args:
        results_a: Evaluation results for Model A
        results_b: Evaluation results for Model B
        summary_a: Aggregate summary for Model A
        summary_b: Aggregate summary for Model B
        model_a_name: Display name for Model A
        model_b_name: Display name for Model B
        output_path: Path to write the comparison CSV
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Scenario ID", "Intent", "Tone",
            f"{model_a_name} FIS", f"{model_b_name} FIS",
            f"{model_a_name} TAS", f"{model_b_name} TAS",
            f"{model_a_name} SCS", f"{model_b_name} SCS",
            f"{model_a_name} Overall", f"{model_b_name} Overall",
        ])

        for ra, rb in zip(results_a, results_b):
            writer.writerow([
                ra["scenario_id"], ra["intent"], ra["tone"],
                ra["fis_score"], rb["fis_score"],
                ra["tas_score"], rb["tas_score"],
                ra["scs_score"], rb["scs_score"],
                ra["overall_score"], rb["overall_score"],
            ])

        # Summary row
        writer.writerow([])
        writer.writerow([
            "AVERAGE", "", "",
            summary_a["avg_fis"], summary_b["avg_fis"],
            summary_a["avg_tas"], summary_b["avg_tas"],
            summary_a["avg_scs"], summary_b["avg_scs"],
            summary_a["avg_overall"], summary_b["avg_overall"],
        ])

    print(f"Comparison CSV saved to: {output_path}")


def generate_comparison_json(
    results_a: list[dict],
    results_b: list[dict],
    summary_a: dict,
    summary_b: dict,
    model_a_name: str,
    model_b_name: str,
    output_path: Path,
) -> None:
    """
    Generate a full comparison JSON between two models.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    report = {
        "generated_at": datetime.now().isoformat(),
        "models_compared": {
            "model_a": model_a_name,
            "model_b": model_b_name,
        },
        "summary": {
            model_a_name: summary_a,
            model_b_name: summary_b,
        },
        "winner_per_metric": {
            "fis": model_a_name if summary_a["avg_fis"] > summary_b["avg_fis"]
                   else model_b_name if summary_b["avg_fis"] > summary_a["avg_fis"]
                   else "tie",
            "tas": model_a_name if summary_a["avg_tas"] > summary_b["avg_tas"]
                   else model_b_name if summary_b["avg_tas"] > summary_a["avg_tas"]
                   else "tie",
            "scs": model_a_name if summary_a["avg_scs"] > summary_b["avg_scs"]
                   else model_b_name if summary_b["avg_scs"] > summary_a["avg_scs"]
                   else "tie",
            "overall": model_a_name if summary_a["avg_overall"] > summary_b["avg_overall"]
                       else model_b_name if summary_b["avg_overall"] > summary_a["avg_overall"]
                       else "tie",
        },
        "scenario_results": {
            model_a_name: results_a,
            model_b_name: results_b,
        },
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"Comparison JSON saved to: {output_path}")
