"""
Evaluation engine — runs all 3 custom metrics across all scenarios.

Orchestrates the evaluation pipeline:
1. Load test scenarios and generated emails
2. Run each metric against each scenario
3. Return structured results
"""

import time
from typing import Literal

from src.metrics import (
    FactInclusionScore,
    ToneAdherenceScore,
    StructuralCompletenessScore,
)

Provider = Literal["gemini", "deepseek"]


class Evaluator:
    """
    Runs the full evaluation pipeline across all scenarios.

    Initializes all 3 custom metrics and provides a single method
    to evaluate a set of generated emails against their scenarios.
    """

    def __init__(self):
        """Initialize all three custom metrics."""
        print("Initializing evaluation metrics...")
        print("  - Loading Fact Inclusion Score (sentence-transformers model)...")
        self.fis = FactInclusionScore()
        print("  - Initializing Tone Adherence Score (LLM-as-Judge)...")
        self.tas = ToneAdherenceScore()
        print("  - Initializing Structural Completeness Score (rule-based)...")
        self.scs = StructuralCompletenessScore()
        print("All metrics initialized.\n")

    def evaluate_scenario(
        self,
        scenario: dict,
        generated_email: str,
        scenario_index: int,
        total_scenarios: int,
    ) -> dict:
        """
        Evaluate a single scenario against all 3 metrics.

        Args:
            scenario: Dict with 'id', 'intent', 'facts', 'tone'
            generated_email: The LLM-generated email text
            scenario_index: Current scenario number (1-based, for display)
            total_scenarios: Total number of scenarios

        Returns:
            Dict with metric scores and metadata
        """
        print(f"  Evaluating scenario {scenario_index}/{total_scenarios}: "
              f"\"{scenario['intent'][:60]}...\" [{scenario['tone']}]")

        # Metric 1: Fact Inclusion Score
        fis_score = self.fis.score(generated_email, scenario["facts"])
        print(f"    FIS: {fis_score:.2f} ({int(fis_score * len(scenario['facts']))}/{len(scenario['facts'])} facts included)")

        # Metric 2: Tone Adherence Score
        tas_result = self.tas.score_with_breakdown(
            generated_email, scenario["tone"], scenario["intent"]
        )
        tas_score = tas_result.get("total_score", 50)
        print(f"    TAS: {tas_score}/100 — {tas_result.get('brief_justification', '')}")

        # Metric 3: Structural Completeness Score
        scs_details = self.scs.score_with_details(generated_email)
        scs_score = sum(scs_details.values()) / len(scs_details)
        present = sum(scs_details.values())
        total = len(scs_details)
        print(f"    SCS: {scs_score:.2f} ({present}/{total} structural elements present)")

        # Small delay between scenarios to avoid rate limits
        time.sleep(0.5)

        return {
            "scenario_id": scenario["id"],
            "intent": scenario["intent"],
            "tone": scenario["tone"],
            "num_facts": len(scenario["facts"]),
            "fis_score": round(fis_score, 4),
            "tas_score": tas_score,
            "tas_breakdown": {
                "formality_level": tas_result.get("formality_level", 0),
                "word_choice": tas_result.get("word_choice", 0),
                "sentence_structure": tas_result.get("sentence_structure", 0),
                "emotional_register": tas_result.get("emotional_register", 0),
                "tone_consistency": tas_result.get("tone_consistency", 0),
                "justification": tas_result.get("brief_justification", ""),
            },
            "scs_score": round(scs_score, 4),
            "scs_details": scs_details,
            "overall_score": round(
                (fis_score * 100 + tas_score + scs_score * 100) / 3, 2
            ),
        }

    def evaluate_all(
        self,
        scenarios: list[dict],
        generated_emails: dict[int, str],
    ) -> list[dict]:
        """
        Evaluate all scenarios against all generated emails.

        Args:
            scenarios: List of scenario dicts
            generated_emails: Dict mapping scenario_id -> generated email text

        Returns:
            List of evaluation result dicts
        """
        results = []
        total = len(scenarios)

        for i, scenario in enumerate(scenarios, 1):
            scenario_id = scenario["id"]
            email = generated_emails.get(scenario_id, "")

            if not email:
                print(f"  [SKIP] Scenario {scenario_id}: No generated email found")
                continue

            result = self.evaluate_scenario(scenario, email, i, total)
            results.append(result)

        return results

    def compute_summary(self, results: list[dict]) -> dict:
        """
        Compute aggregate statistics from evaluation results.

        Args:
            results: List of evaluation result dicts

        Returns:
            Dict with average scores and per-metric statistics
        """
        if not results:
            return {}

        fis_scores = [r["fis_score"] for r in results]
        tas_scores = [r["tas_score"] for r in results]
        scs_scores = [r["scs_score"] for r in results]
        overall_scores = [r["overall_score"] for r in results]

        return {
            "num_scenarios": len(results),
            "avg_fis": round(sum(fis_scores) / len(fis_scores), 4),
            "avg_tas": round(sum(tas_scores) / len(tas_scores), 2),
            "avg_scs": round(sum(scs_scores) / len(scs_scores), 4),
            "avg_overall": round(sum(overall_scores) / len(overall_scores), 2),
            "min_fis": round(min(fis_scores), 4),
            "max_fis": round(max(fis_scores), 4),
            "min_tas": min(tas_scores),
            "max_tas": max(tas_scores),
            "min_scs": round(min(scs_scores), 4),
            "max_scs": round(max(scs_scores), 4),
            "min_overall": round(min(overall_scores), 2),
            "max_overall": round(max(overall_scores), 2),
        }
