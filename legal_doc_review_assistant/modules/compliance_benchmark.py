import json
import logging
from sklearn.metrics import precision_score, recall_score, f1_score

logging.basicConfig(level=logging.INFO, format="%(message)s")

def load_statuses(path):
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    statuses = []
    for clause in data:
        comp = clause.get("compliance")
        if isinstance(comp, dict):
            statuses.append(comp.get("status", "").lower())
        elif isinstance(comp, str):
            statuses.append(comp.lower())
        else:
            statuses.append("unknown")
    return statuses

def benchmark(pred_path, gold_path, output_path):
    def normalize(label):
     return label.lower().split(":")[0].replace("✅", "").replace("⚠️", "").replace("❌", "").strip()

    pred = [normalize(p) for p in load_statuses(pred_path)]
    gold = [normalize(g) for g in load_statuses(gold_path)]

    for i, (g, p) in enumerate(zip(gold, pred)):
        if g != p:
            logging.warning(f"❌ Mismatch at clause {i}: gold='{g}' vs pred='{p}'")

    if len(gold) != len(pred):
        logging.warning(f"⚠️ Mismatch: {len(gold)} gold vs {len(pred)} predicted")
        return None

    labels = sorted(set(gold + pred))
    precision = precision_score(gold, pred, average='macro', zero_division=0)
    recall = recall_score(gold, pred, average='macro', zero_division=0)
    f1 = f1_score(gold, pred, average='macro', zero_division=0)

    metrics = {
        "labels": labels,
        "precision": round(precision, 2),
        "recall": round(recall, 2),
        "f1_score": round(f1, 2),
        "total_gold": len(gold),
        "total_predicted": len(pred)
    }

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(metrics, f, indent=2)

    logging.info("✅ Compliance benchmarking complete.")
    logging.info(json.dumps(metrics, indent=2))

    return metrics
