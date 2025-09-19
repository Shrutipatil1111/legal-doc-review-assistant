import os
import json
from modules.benchmark import benchmark
from modules.compliance_benchmark import benchmark as compliance_benchmark

clause_metrics = benchmark(
    pred_path="outputs/reports/sample2.json",
    gold_path="outputs/benchmarks/sample2_gold.json",
    output_path="outputs/benchmarks/sample2_metrics.json"
)

compliance_metrics = compliance_benchmark(
    pred_path="outputs/reports/sample2.json",
    gold_path="outputs/benchmarks/sample2_gold_compliance.json",
    output_path="outputs/benchmarks/sample2_compliance_metrics.json"
)

if isinstance(clause_metrics, dict) and isinstance(compliance_metrics, dict):
    summary = {
        "clause_f1": clause_metrics.get("f1_score", "N/A"),
        "compliance_f1": compliance_metrics.get("f1_score", "N/A"),
        "total_clauses": clause_metrics.get("total_gold", 0),
        "total_compliance": compliance_metrics.get("total_gold", 0)
    }

    with open("outputs/benchmarks/clause_coverage_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("Clause metrics:", json.dumps(clause_metrics, separators=(", ", ": ")))
    print("Compliance metrics:", json.dumps(compliance_metrics, separators=(", ", ": ")))
    print("📊 Clause coverage summary saved to: outputs/benchmarks/clause_coverage_summary.json")
    print("✅ All benchmarking steps completed successfully.")
else:
    print("⚠️ Benchmarking failed or returned incomplete metrics.")
