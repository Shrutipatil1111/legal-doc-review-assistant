import re
import spacy
import json
import os
from typing import List, Dict, Optional
from pydantic import BaseModel
from dotenv import load_dotenv
from config.config_loader import load_settings
from transformers import pipeline

# 🔧 Load config
load_dotenv()
settings = load_settings()

input_dir = settings["input_dir"]
llm_enabled = settings.get("llm_summarization", False)
llm_provider = settings.get("llm_provider", "huggingface")
llm_model = settings.get("llm_model", "google/flan-t5-base")
max_tokens = settings.get("max_tokens", 100)
temperature = settings.get("temperature", 0.0)

# 🧠 Load spaCy model
nlp = spacy.load("en_core_web_sm")

# 📦 Clause data model
class Clause(BaseModel):
    clause_index: int
    clause_text: str
    clause_type: str
    compliance: Optional[str] = None
    reason: Optional[str] = None
    source_location: Optional[str] = None
    confidence_score: Optional[float] = None
    summary: Optional[str] = None
    retrieved_context: List[str] = []

# 🔍 Synonym map for robust matching
clause_synonyms = {
    "termination": ["termination", "terminate"],
    "indemnity": ["indemnity", "hold harmless", "indemnify"],
    "confidentiality": ["confidentiality", "non-disclosure", "confidential info"],
    "governing_law": ["governing law", "jurisdiction"],
    "dispute_resolution": ["dispute resolution", "settlement", "arbitration"]
}

# 🧠 LLM summarizer (optional)
summarizer = None
if llm_enabled and llm_provider == "huggingface":
    summarizer = pipeline("text2text-generation", model=llm_model)

def summarize_clause(clause_text: str, clause_type: str) -> str:
    prompt = f"Summarize this {clause_type} clause and highlight legal risks:\n\n{clause_text}"
    result = summarizer(prompt, max_new_tokens=max_tokens, do_sample=False)
    return result[0]["generated_text"]

# 🔍 Clause extraction function
def extract_clauses(text: str, clause_types: List[str]) -> List[Clause]:
    doc = nlp(text)
    clauses = []
    index = 0

    for sent in doc.sents:
        sentence = sent.text.strip()
        matched_type = None
        confidence = 0.0

        for clause_type in clause_types:
            synonyms = clause_synonyms.get(clause_type, [clause_type])
            for keyword in synonyms:
                if re.search(rf"\b{re.escape(keyword)}\b", sentence, re.IGNORECASE):
                    matched_type = clause_type
                    confidence = 1.0
                    break
            if matched_type:
                break

        if matched_type:
            summary_text = None
            if llm_enabled and summarizer:
                try:
                    summary_text = summarize_clause(sentence, matched_type)
                except Exception as e:
                    print(f"⚠️ LLM summarization failed for clause: {sentence}\nError: {e}")

            clause = Clause(
                clause_index=index,
                clause_type=matched_type.lower(),
                clause_text=sentence,
                source_location=f"char:{sent.start_char}",
                confidence_score=confidence,
                summary=summary_text,
                retrieved_context=[]  # Will be filled by orchestrator
            )
            clauses.append(clause)
            index += 1
        else:
            if any(kw in sentence.lower() for kw in ["indemnify", "confidential", "terminate", "jurisdiction"]):
                print("🔍 Potential clause missed:", sentence)

    return clauses

# 🚀 Example usage
if __name__ == "__main__":
    with open("data/sample_contracts/sample2.txt", "r", encoding="utf-8") as f:
        contract_text = f.read()

    clause_types = list(clause_synonyms.keys())
    extracted_clauses = extract_clauses(contract_text, clause_types)

    output_path = "outputs/reports/sample2_with_summaries.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump([clause.model_dump() for clause in extracted_clauses], f, indent=2)

    print(f"✅ Clauses with summaries saved to: {output_path}")
