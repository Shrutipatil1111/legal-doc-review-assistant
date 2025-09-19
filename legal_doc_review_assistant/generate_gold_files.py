import json, os, argparse

def generate_gold_files(annotated_path: str, output_prefix: str, benchmark_dir: str = "outputs/benchmarks/"):
    with open(annotated_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    clause_gold = [{"clause_type": clause["clause_type"]} for clause in data]
    compliance_gold = [{
        "clause_type": clause["clause_type"],
        "compliance": clause["compliance"]["status"],
        "reason": clause["compliance"].get("reason", "")
    } for clause in data]

    os.makedirs(benchmark_dir, exist_ok=True)
    with open(os.path.join(benchmark_dir, f"{output_prefix}_gold.json"), 'w', encoding='utf-8') as f:
        json.dump(clause_gold, f, indent=2)
    with open(os.path.join(benchmark_dir, f"{output_prefix}_gold_compliance.json"), 'w', encoding='utf-8') as f:
        json.dump(compliance_gold, f, indent=2)

    print(f"✅ Gold files generated:\n- {output_prefix}_gold.json\n- {output_prefix}_gold_compliance.json")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--annotated", required=True)
    parser.add_argument("--prefix", required=True)
    args = parser.parse_args()

    generate_gold_files(args.annotated, args.prefix)
