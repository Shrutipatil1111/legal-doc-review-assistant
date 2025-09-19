# run_rag_demo.py

from modules.rag_clause_classifier import classify_clause_local as classify_clause

# 🔍 Sample clauses to evaluate
clauses = [
    "This agreement shall terminate upon breach of confidentiality.",
    "All disputes shall be resolved via arbitration in Mumbai.",
    "The party may disclose sensitive data to third parties without consent.",
    "This contract is governed by the laws of the State of California."
]

# 🔄 Loop through each clause and evaluate
for clause in clauses:
    print("📝 Clause:", clause)
    
    try:
        # Clause type prediction
        clause_type = classify_clause(clause)
        print("🔍 Predicted Type:", clause_type)

        # Compliance reasoning
        compliance_result = check_compliance(clause)
        print("✅ Compliance Review:", compliance_result)

    except Exception as e:
        print("⚠️ OpenAI quota exceeded or error occurred:", e)
        print("🔍 Predicted Type: Unavailable")
        print("✅ Compliance Review: Unavailable")

    print("-" * 60)

# 📚 Optional: Retrieve context using RAG
try:
    retriever = setup_retriever()
    query = "termination clause"
    retrieved_docs = retriever.get_relevant_documents(query)

    print("\n📚 Retrieved Context for:", query)
    for i, doc in enumerate(retrieved_docs, start=1):
        print(f"{i}. {doc.page_content}")

except Exception as e:
    print("⚠️ RAG retrieval failed:", e)
