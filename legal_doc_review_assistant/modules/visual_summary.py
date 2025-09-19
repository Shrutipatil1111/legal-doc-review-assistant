import json, os
import matplotlib.pyplot as plt
from collections import Counter

def plot_clause_distribution_from_list(json_path: str, output_path: str):
    if not os.path.exists(json_path):
        print(f"❌ Clause file not found: {json_path}")
        return

    with open(json_path, 'r', encoding='utf-8') as f:
        clauses = json.load(f)

    clause_counts = Counter(cl["clause_type"] for cl in clauses)
    clause_types = list(clause_counts.keys())
    counts = list(clause_counts.values())

    plt.figure(figsize=(10, 6))
    bars = plt.bar(clause_types, counts, color='steelblue')
    plt.title("Clause Type Distribution", fontsize=14)
    plt.xlabel("Clause Type", fontsize=12)
    plt.ylabel("Frequency", fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()

    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, height + 0.1, str(height),
                 ha='center', va='bottom', fontsize=10)

    plt.savefig(output_path)
    plt.close()
    print(f"✅ Chart saved to: {output_path}")
