import os
import json
from collections import defaultdict

def load_clause_types(path):
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return [clause['clause_type'].lower() for clause in data]

def update_coverage_stats(gold, pred, stats):
    for clause_type in gold:
        if clause_type in pred:
            stats[clause_type]["matched"] += 1
        else:
            stats[clause_type]["missed"] += 1

def run_dashboard():
    reports_dir = "outputs/reports/"
    benchmarks_dir = "outputs/benchmarks/"
    coverage_stats = defaultdict(lambda: {"matched": 0, "missed": 0})

    for file in os.listdir(benchmarks_dir):
        if file.endswith("_gold.json"):
            prefix = file.replace("_gold.json", "")
            gold_path = os.path.join(benchmarks_dir, file)
            pred_path = os.path.join(reports_dir, f"{prefix}.json")

            if not os.path.exists(pred_path):
                print(f"⚠️ Skipping {prefix}: predicted file not found.")
                continue

            gold = load_clause_types(gold_path)
            pred = load_clause_types(pred_path)
            update_coverage_stats(gold, pred, coverage_stats)

    # Save summary
    output_path = os.path.join(benchmarks_dir, "clause_coverage_summary.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(coverage_stats, f, indent=2)

    print(f"✅ Clause coverage dashboard saved to: {output_path}")

if __name__ == "__main__":
    run_dashboard()
