"""
evaluation.py — Compare GenAI recommendations vs Baseline
Run: python evaluation.py --api_key YOUR_KEY
"""

import json
import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recommender import get_recommendation, get_baseline_recommendation

TEST_CASES = [
    {
        "query": "I want an easy mid champion with a safe playstyle.",
        "role": "mid",
        "difficulty": "easy",
        "playstyle": "safe",
        "criteria": ["explains why", "mentions playstyle", "beginner-friendly language"]
    },
    {
        "query": "Recommend a beginner-friendly support champion.",
        "role": "support",
        "difficulty": "easy",
        "playstyle": None,
        "criteria": ["mentions healing or utility", "explains role", "gives tips"]
    },
    {
        "query": "I want something simple to play in bot lane.",
        "role": "ADC",
        "difficulty": "easy",
        "playstyle": None,
        "criteria": ["mentions bot lane/ADC", "explains mechanics simply", "beginner appropriate"]
    },
    {
        "query": "I like tanky champions that can engage in teamfights.",
        "role": None,
        "difficulty": None,
        "playstyle": "tanky",
        "criteria": ["recommends tank", "mentions teamfight", "explains engage"]
    }
]

def run_evaluation(api_key):
    results = []

    print("=" * 70)
    print("EVALUATION: GenAI Advisor vs Baseline")
    print("=" * 70)

    for i, case in enumerate(TEST_CASES, 1):
        print(f"\n📋 Test Case {i}: \"{case['query']}\"")
        print("-" * 50)

        # Baseline
        baseline = get_baseline_recommendation(
            case.get("role"), case.get("difficulty"), case.get("playstyle")
        )
        print("BASELINE OUTPUT (raw stats only):")
        print(baseline)

        # GenAI
        print("\nGENAI OUTPUT:")
        try:
            genai_output = get_recommendation(
                case["query"], api_key,
                case.get("role"), case.get("difficulty"), case.get("playstyle")
            )
            print(genai_output)

            # Simple rubric scoring
            score = {
                "test_case": case["query"],
                "baseline_has_explanation": False,
                "baseline_is_personalized": False,
                "genai_has_explanation": len(genai_output) > 200,
                "genai_is_personalized": case["query"].split()[0].lower() in genai_output.lower()
                                         or any(w in genai_output.lower() for w in case["query"].lower().split()),
                "genai_mentions_tips": "tip" in genai_output.lower() or "try" in genai_output.lower() or "use" in genai_output.lower(),
                "baseline_word_count": len(baseline.split()),
                "genai_word_count": len(genai_output.split())
            }
            results.append(score)

        except Exception as e:
            print(f"ERROR: {e}")

    # Summary
    print("\n" + "=" * 70)
    print("EVALUATION SUMMARY")
    print("=" * 70)
    print(f"{'Metric':<35} {'Baseline':>10} {'GenAI':>10}")
    print("-" * 55)

    if results:
        avg_baseline_words = sum(r["baseline_word_count"] for r in results) / len(results)
        avg_genai_words = sum(r["genai_word_count"] for r in results) / len(results)
        genai_explains = sum(1 for r in results if r["genai_has_explanation"])
        genai_personalized = sum(1 for r in results if r["genai_is_personalized"])
        genai_tips = sum(1 for r in results if r["genai_mentions_tips"])
        n = len(results)

        print(f"{'Has explanation':<35} {'0/' + str(n):>10} {str(genai_explains) + '/' + str(n):>10}")
        print(f"{'Personalized to query':<35} {'0/' + str(n):>10} {str(genai_personalized) + '/' + str(n):>10}")
        print(f"{'Includes tips':<35} {'0/' + str(n):>10} {str(genai_tips) + '/' + str(n):>10}")
        print(f"{'Avg word count':<35} {avg_baseline_words:>10.0f} {avg_genai_words:>10.0f}")

    # Save results
    output_path = os.path.join(os.path.dirname(__file__), "../evaluation_results.json")
    with open(output_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\n✅ Results saved to evaluation_results.json")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--api_key", required=True, help="Your OpenAI API key")
    args = parser.parse_args()
    run_evaluation(args.api_key)
