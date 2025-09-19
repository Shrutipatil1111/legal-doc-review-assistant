import json
from sklearn.metrics import precision_score, recall_score, f1_score, confusion_matrix
from collections import defaultdict

def load_clause_types(path):
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return [clause['clause_type'].lower() for clause in data]

def benchmark(pred_path, gold_path, output_path):
    pred = load_clause_types(pred_path)
    gold = load_clause_types(gold_path)

    # Normalize synonyms
    label_map = {
        "terminate": "termination",
        "non-disclosure": "confidentiality",
        "jurisdiction": "governing_law"
    }
    gold = [label_map.get(label, label) for label in gold]
    pred = [label_map.get(label, label) for label in pred]

    if len(gold) != len(pred):
        print(f"⚠️ Mismatch: {len(gold)} gold vs {len(pred)} predicted")
        print("Gold clause types:", gold)
        print("Predicted clause types:", pred)
        return None

    labels = sorted(set(gold + pred))
    precision = precision_score(gold, pred, average='macro', zero_division=0)
    recall = recall_score(gold, pred, average='macro', zero_division=0)
    f1 = f1_score(gold, pred, average='macro', zero_division=0)
    cm = confusion_matrix(gold, pred, labels=labels)

    metrics = {
        "labels": labels,
        "precision": round(precision, 2),
        "recall": round(recall, 2),
        "f1_score": round(f1, 2),
        "total_gold": len(gold),
        "total_predicted": len(pred),
        "confusion_matrix": cm.tolist()
    }

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(metrics, f, indent=2)

    print("✅ Benchmarking complete. Metrics saved to:", output_path)
    print(json.dumps(metrics, indent=2))

    # Clause coverage tracking
    coverage_stats = defaultdict(lambda: {"matched": 0, "missed": 0})
    for clause_type in gold:
        if clause_type in pred:
            coverage_stats[clause_type]["matched"] += 1
        else:
            coverage_stats[clause_type]["missed"] += 1

    coverage_path = "outputs/benchmarks/clause_coverage_summary.json"
    with open(coverage_path, 'w', encoding='utf-8') as f:
        json.dump(coverage_stats, f, indent=2)

    print("📊 Clause coverage summary saved to:", coverage_path)

    return metrics  # ✅ Ensures downstream scripts receive the metrics
