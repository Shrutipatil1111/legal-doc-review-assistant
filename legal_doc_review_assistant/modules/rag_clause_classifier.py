import os
from dotenv import load_dotenv
from transformers import pipeline
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import OpenAIEmbeddings
from langchain_community.document_loaders import TextLoader
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter

# 🔧 Load environment variables
load_dotenv()
openai_api_key = os.getenv("OPENAI_API_KEY")

# 🔍 Embedding model
embedding = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# 🧠 HuggingFace zero-shot classifier
classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")

# ✅ Local clause classification
def classify_clause_local(clause_text):
    labels = ["termination", "arbitration", "governing law", "data disclosure", "confidentiality", "indemnity"]
    result = classifier(clause_text, labels)
    return result["labels"][0]

# ✅ Local compliance reasoning
def check_compliance_local(clause_text):
    clause = clause_text.lower()

    # 🔍 Clause with termination + confidentiality + breach
    if (
        "termination clause" in clause
         and "confidentiality clause" in clause
         and "indemnity clause" in clause
    ):
         status = "non-compliant"
         reason = "Clause bundles termination, confidentiality, and indemnity—may lack enforceability if not scoped clearly."
         print(f"🧠 Clause: {clause_text[:60]}... → status={status}, reason={reason}")
         return {"status": status, "reason": reason}

    
    # 🔍 Arbitration clause with jurisdictional specificity
    elif "arbitration" in clause and ("mumbai" in clause or "indian law" in clause):
        status = "needs review"
        reason = "Jurisdiction-specific arbitration may raise enforceability concerns depending on governing law."
        print(f"🧠 Clause: {clause_text[:60]}... → status={status}, reason={reason}")
        return {"status": status, "reason": reason}

    # 🔍 Data disclosure without consent
    elif "without consent" in clause:
        status = "non-compliant"
        reason = "Disclosure without consent violates data protection norms."
        print(f"🧠 Clause: {clause_text[:60]}... → status={status}, reason={reason}")
        return {"status": status, "reason": reason}

    # 🔍 Indemnity clause
    elif "indemnify" in clause or "hold harmless" in clause or "indemnity clause" in clause:
        status = "needs review"
        reason = "Indemnity clauses require careful review for scope and enforceability."
        print(f"🧠 Clause: {clause_text[:60]}... → status={status}, reason={reason}")
        return {"status": status, "reason": reason}

    # ✅ Generic arbitration clause
    elif "arbitration" in clause:
        status = "compliant"
        reason = "Arbitration clauses are valid if mutually agreed."
        print(f"🧠 Clause: {clause_text[:60]}... → status={status}, reason={reason}")
        return {"status": status, "reason": reason}

    # ✅ Generic termination clause
    elif "terminate" in clause or "termination clause" in clause:
        status = "compliant"
        reason = "Termination clauses are valid if breach conditions are clearly defined."
        print(f"🧠 Clause: {clause_text[:60]}... → status={status}, reason={reason}")
        return {"status": status, "reason": reason}

    # ✅ Governing law clause
    elif "governed by" in clause or "governing law" in clause:
        status = "compliant"
        reason = "Governing law clauses are standard."
        print(f"🧠 Clause: {clause_text[:60]}... → status={status}, reason={reason}")
        return {"status": status, "reason": reason}

    # ⚠️ Fallback for unknown clause types
    else:
        status = "needs review"
        reason = "Clause type not recognized or unsupported."
        print(f"🧠 Clause: {clause_text[:60]}... → status={status}, reason={reason}")
        return {"status": status, "reason": reason}

# 📚 RAG Setup (optional)
def setup_retriever(legal_text_file="legal_clauses.txt"):
    loader = TextLoader(legal_text_file)
    documents = loader.load()

    splitter = RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=20)
    split_docs = splitter.split_documents(documents)

    embedding = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    db = FAISS.from_documents(split_docs, embedding)
    return db.as_retriever()

# 🧪 Example usage
if __name__ == "__main__":
    clause = "This agreement shall terminate upon breach of confidentiality."
    print("📝 Clause:", clause)

    try:
        clause_type = classify_clause_local(clause)
        print("🔍 Predicted Clause Type:", clause_type)

        compliance_result = check_compliance_local(clause)
        print("✅ Compliance Review:", compliance_result)

        retriever = setup_retriever()
        if retriever:
            retrieved_docs = retriever.invoke("termination clause")
            print("\n📚 Retrieved Context:")
            for i, doc in enumerate(retrieved_docs, start=1):
                print(f"{i}. {doc.page_content.strip()}")
        else:
            print("📚 Retrieval skipped due to setup error.")

    except Exception as e:
        print("⚠️ Error during clause processing:", e)
