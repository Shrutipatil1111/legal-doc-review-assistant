import os
import json
from dotenv import load_dotenv
from config.config_loader import load_settings
from utils.helpers import ocr_pdf, clean_text
from utils.logger import setup_logger
from modules.compliance_benchmark import benchmark
from modules.clause_extractor import extract_clauses
from modules.output_formatter import save_json, save_csv, save_pdf
from modules.visual_summary import plot_clause_distribution_from_list
from modules.rag_clause_classifier import (
    classify_clause_local,
    check_compliance_local,
    setup_retriever
)

load_dotenv()

def main():
    # 🔧 Load config and logger
    config = load_settings()
    logger = setup_logger(config['log_dir'])

    # 🔁 Apply environment overrides
    for key, value in config.get("env_overrides", {}).items():
        os.environ[key] = value

    # 📚 Setup retriever
    retriever = setup_retriever(config["retrieval_corpus"])  # e.g., "legal_clauses.txt"

    # 📄 Process input files
    files = [f for f in os.listdir(config['input_dir']) if f.endswith('.pdf') or f.endswith('.txt')]
    for file in files:
        logger.info(f"🔍 Processing file: {file}")
        file_path = os.path.join(config['input_dir'], file)
        base = os.path.splitext(file)[0]

        # 🧾 Load and clean text
        raw_text = ocr_pdf(file_path, config['ocr_language']) if file.endswith('.pdf') else open(file_path, 'r', encoding='utf-8').read()
        text = clean_text(raw_text)

        # 🔍 Extract clauses
        clauses = extract_clauses(text, config['clause_types'])

        # 🧠 Classify, check compliance, retrieve context
        for clause in clauses:
            clause.clause_type = classify_clause_local(clause.clause_text)
            compliance_result = check_compliance_local(clause.clause_text)
            clause.compliance = compliance_result["status"]  # ✅ Flattened for benchmarking
            clause.reason = compliance_result["reason"]      # ✅ Preserved for audit clarity
            clause.retrieved_context = [doc.page_content.strip() for doc in retriever.invoke(clause.clause_type)]
  
                # 💾 Save outputs
        json_path = os.path.join(config['output_dir'], f"{base}.json")
        save_json(clauses, json_path)

        # 🧪 Run benchmarking if enabled
        if config.get("benchmark_enabled", False):
            gold_path = os.path.join(config["benchmark_dir"], f"{base}_GOLD_compliance.json")
            benchmark_output = os.path.join(config["benchmark_dir"], f"{base}_benchmark_metrics.json")

            if os.path.exists(gold_path):
                benchmark(json_path, gold_path, benchmark_output)

        # 📤 Save additional formats
        if "csv" in config["output_formats"]:
            save_csv(clauses, os.path.join(config["output_dir"], f"{base}.csv"))
        if "pdf" in config["output_formats"]:
            save_pdf(clauses, os.path.join(config["output_dir"], f"{base}.pdf"))

        # 📊 Optional chart
        if config.get("distribution_chart", False):
            chart_path = os.path.join(config["output_dir"], f"{base}_chart.png")
            plot_clause_distribution_from_list(json_path, chart_path)

if __name__ == "__main__":
    main()
