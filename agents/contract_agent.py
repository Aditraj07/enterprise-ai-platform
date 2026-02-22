import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.llm_caller import call_llm
from utils.audit_logger import log_action

def process_contract(content: str, doc_name: str = "", session_id: str = "") -> dict:
    log_action("ContractAgent", "analysis_start", doc_name, session_id=session_id)
    raw = call_llm(
        f"""Extract and return ONLY JSON:
{{"parties": [], "contract_type": "string", "effective_date": "string or null", "expiry_date": "string or null", "governing_law": "string or null", "key_obligations": [], "termination_clause": "string or null"}}

Contract:\n---\n{content[:3000]}\n---""",
        system="Return ONLY valid JSON.", temperature=0.0)
    try:
        data = json.loads(re.sub(r"```json|```", "", raw).strip())
    except:
        data = {"parse_error": raw[:200]}
    risks = call_llm(f"List up to 5 risks or red flags in this contract:\n{content[:2000]}", temperature=0.3)
    result = {"agent": "ContractAgent", "doc_name": doc_name, "extracted": data, "risks": risks}
    log_action("ContractAgent", "analysis_complete", doc_name, str(data.get("parties", [])), doc_name, session_id)
    return result
