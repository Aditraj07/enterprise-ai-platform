import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.llm_caller import call_llm
from utils.audit_logger import log_action

def handle_support_ticket(content: str, doc_name: str = "", session_id: str = "") -> dict:
    log_action("SupportAgent", "ticket_received", doc_name, session_id=session_id)
    issue_summary = call_llm(f"Summarize in 2 sentences: 1) What is the customer's problem? 2) What do they want?\n\nTicket:\n{content[:1000]}", temperature=0.2)
    priority = call_llm(f"Assign priority (respond ONE word only: low/medium/high/critical):\n{content[:300]}", temperature=0.0).strip().lower()
    if priority not in ["low", "medium", "high", "critical"]:
        priority = "medium"
    reply = call_llm(
        f"Issue: {issue_summary}\n\nOriginal Ticket:\n{content[:800]}\n\nWrite a professional, empathetic reply with clear next steps.",
        system="You are a professional customer support agent for a fintech payment company.",
        temperature=0.4
    )
    result = {"agent": "SupportAgent", "doc_name": doc_name, "issue_summary": issue_summary, "drafted_reply": reply, "priority": priority}
    log_action("SupportAgent", "reply_drafted", doc_name, f"priority={priority}", doc_name, session_id)
    return result
