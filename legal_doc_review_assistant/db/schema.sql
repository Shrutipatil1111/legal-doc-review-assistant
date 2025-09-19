CREATE TABLE clauses (
  id SERIAL PRIMARY KEY,
  contract_name TEXT,
  clause_type TEXT,
  clause_text TEXT,
  location TEXT,
  compliance_status TEXT,
  explanation TEXT,
  confidence_score FLOAT,
  summary TEXT,
  timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
