import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.llm_caller import call_llm
from utils.audit_logger import log_action

def process_invoice(content: str, doc_name: str = "", session_id: str = "") -> dict:
    log_action("InvoiceAgent", "extraction_start", doc_name, session_id=session_id)
    prompt = f"""Extract invoice data and return ONLY valid JSON:
{{"vendor_name": "string or null", "invoice_number": "string or null", "invoice_date": "string or null", "due_date": "string or null", "total_amount": number_or_null, "currency": "string or null", "tax_amount": number_or_null, "payment_terms": "string or null"}}

Invoice:
---
{content[:2000]}
---"""
    raw = call_llm(prompt=prompt, system="Return ONLY valid JSON. No explanation.", temperature=0.0)
    try:
        data = json.loads(re.sub(r"```json|```", "", raw).strip())
    except:
        data = {"parse_error": raw[:200]}
    anomalies = []
    amount = data.get("total_amount")
    if amount and isinstance(amount, (int, float)) and amount > 50000:
        anomalies.append(f"⚠️ High value invoice: {amount:,.2f} exceeds threshold of 50,000")
    if not data.get("invoice_number"):
        anomalies.append("⚠️ Missing invoice number")
    if not data.get("due_date"):
        anomalies.append("⚠️ No due date found")
    result = {"agent": "InvoiceAgent", "doc_name": doc_name, "extracted": data, "anomalies": anomalies, "status": "flagged" if anomalies else "clean"}
    log_action("InvoiceAgent", "extraction_complete", doc_name, f"status={result['status']}", doc_name, session_id)
    return result
