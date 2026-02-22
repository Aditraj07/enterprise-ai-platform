import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.llm_caller import call_llm
from utils.audit_logger import log_action

def analyze_code(content: str, doc_name: str = "", session_id: str = "") -> dict:
    log_action("CodeAgent", "analysis_start", doc_name, session_id=session_id)
    sys_prompt = "You are a senior software engineer. Be precise and technical."
    explanation = call_llm(f"Explain what this code does in 3-4 sentences:\n```\n{content[:2000]}\n```", system=sys_prompt, temperature=0.2)
    bugs = call_llm(f"Find bugs or issues in this code. If none, say so:\n```\n{content[:2000]}\n```", system=sys_prompt, temperature=0.1)
    improvements = call_llm(f"Suggest 3 specific improvements:\n```\n{content[:1500]}\n```", system=sys_prompt, temperature=0.3)
    tests = call_llm(f"Write 3 unit tests for the main functions:\n```\n{content[:1500]}\n```", system=sys_prompt, temperature=0.2)
    result = {"agent": "CodeAgent", "doc_name": doc_name, "explanation": explanation, "bugs_found": bugs, "improvements": improvements, "unit_tests": tests}
    log_action("CodeAgent", "analysis_complete", doc_name, session_id=session_id)
    return result
