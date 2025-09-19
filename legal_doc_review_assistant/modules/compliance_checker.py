import re
from typing import Dict

def check_compliance(clause_text: str, clause_type: str) -> Dict[str, str]:
    """
    Evaluates clause compliance based on type-specific keyword patterns.
    Returns a dictionary with status and reason.
    """
    text = clause_text.lower().strip()
    clause_type = clause_type.lower().strip()

    # Termination clause
    if clause_type == "termination":
        if "notice" in text and "days" in text:
            return {"status": "Compliant", "reason": ""}
        else:
            return {"status": "Non-Compliant", "reason": "Missing notice period or duration"}

    # Indemnity clause
    elif clause_type == "indemnity":
        if "hold harmless" in text or "indemnify" in text:
            return {"status": "Compliant", "reason": ""}
        else:
            return {"status": "Non-Compliant", "reason": "No indemnity scope defined"}

    # Confidentiality clause
    elif clause_type == "confidentiality":
        if "confidential" in text and ("information" in text or "disclosure" in text):
            return {"status": "Compliant", "reason": ""}
        else:
            return {"status": "Non-Compliant", "reason": "No confidentiality obligation stated"}

    # GDPR clause
    elif clause_type == "gdpr":
        flags = [r"\bdata\b", r"\bprivacy\b"]
        score = sum(bool(re.search(p, text)) for p in flags)
        if score == 2:
            return {"status": "Compliant", "reason": ""}
        elif score == 1:
            return {"status": "Needs Review", "reason": "Partial GDPR coverage"}
        else:
            return {"status": "Non-Compliant", "reason": "No GDPR-related terms found"}

    # Internal policy clause
    elif clause_type == "internal_policy":
        flags = [r"\bcompany\b", r"\bpolicy\b"]
        score = sum(bool(re.search(p, text)) for p in flags)
        if score == 2:
            return {"status": "Compliant", "reason": ""}
        elif score == 1:
            return {"status": "Needs Review", "reason": "Partial internal policy reference"}
        else:
            return {"status": "Non-Compliant", "reason": "No internal policy terms found"}

    # Fallback for unsupported clause types
    return {"status": "Needs Review", "reason": "Clause type not recognized or unsupported"}

