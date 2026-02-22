import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.llm_caller import call_llm
from utils.audit_logger import log_action

DOCUMENT_TYPES = ["invoice", "contract", "support_ticket", "hr_policy", "code", "report", "unknown"]

def classify_document(content: str, doc_name: str = "", session_id: str = "") -> str:
    excerpt = content[:800]
    prompt = f"Classify this document into ONE word from: {', '.join(DOCUMENT_TYPES)}\n\nDocument:\n---\n{excerpt}\n---\n\nRespond with ONE word only."
    log_action("ClassifierAgent", "classify_start", doc_name, session_id=session_id)
    result = call_llm(prompt=prompt, system="You are a document classifier. Respond with ONE word only.", temperature=0.0)
    doc_type = result.strip().lower()
    if doc_type not in DOCUMENT_TYPES:
        doc_type = "unknown"
    log_action("ClassifierAgent", "classify_complete", doc_name, doc_type, doc_name, session_id)
    return doc_type
