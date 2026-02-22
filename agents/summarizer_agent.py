import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.llm_caller import call_llm
from utils.audit_logger import log_action

def summarize_document(content: str, agent_result: dict, doc_type: str, doc_name: str = "", session_id: str = "") -> dict:
    log_action("SummarizerAgent", "summarize_start", doc_name, session_id=session_id)
    prompt = f"""Create a 5-bullet executive summary of this {doc_type} document.

Document excerpt:
---
{content[:1000]}
---

Format:
- [Point 1]
- [Point 2]
- [Point 3]
- [Point 4]
- [Point 5 — recommended action]"""
    summary = call_llm(prompt=prompt, system="You write clear, concise executive summaries. No fluff.", temperature=0.3)
    headline = call_llm(f"Write ONE sentence headline (max 15 words) for this {doc_type}:\n{content[:300]}", temperature=0.2)
    result = {"agent": "SummarizerAgent", "doc_name": doc_name, "headline": headline.strip(), "summary": summary.strip(), "doc_type": doc_type}
    log_action("SummarizerAgent", "summarize_complete", doc_name, headline[:100], doc_name, session_id)
    return result
