from pydantic import BaseModel
from typing import Optional

clause_synonyms = {
    'termination': ['end', 'cancel', 'terminate'],
    'indemnity': ['liability', 'compensate'],
    'confidentiality': ['privacy', 'non-disclosure'],
    'governing_law': ['jurisdiction', 'law'],
    'dispute_resolution': ['arbitration', 'mediation']
}

def match_clause_type(text):
    for clause, synonyms in clause_synonyms.items():
        if any(word in text.lower() for word in synonyms):
            return clause
    return 'unknown'
