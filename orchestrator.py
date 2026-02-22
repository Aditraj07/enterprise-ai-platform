import sys, os, uuid, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import security_config
from utils.document_parser import parse_document, chunk_text
from utils.audit_logger import log_action
from agents.classifier_agent import classify_document
from agents.invoice_agent import process_invoice
from agents.support_agent import handle_support_ticket
from agents.contract_agent import process_contract
from agents.code_agent import analyze_code
from agents.summarizer_agent import summarize_document

def process_document(file_path: str, progress_callback=None) -> dict:
    session_id = str(uuid.uuid4())[:8]
    start_time = time.time()

    def emit(step, detail=""):
        if progress_callback:
            progress_callback(step, detail)

    emit("📄 Parsing document...", f"Reading {os.path.basename(file_path)}")
    doc = parse_document(file_path)
    content, doc_name = doc["content"], doc["filename"]
    if not content.strip():
        return {"error": "Document is empty or unreadable.", "session_id": session_id}

    emit("🔍 Classifying document type...", "Running Classifier Agent")
    doc_type = classify_document(content, doc_name=doc_name, session_id=session_id)
    emit(f"✅ Classified as: {doc_type.upper()}", f"Routing to {doc_type} specialist")

    emit(f"🤖 Running {doc_type.upper()} Agent...", "Extracting insights")
    if doc_type == "invoice":
        agent_result = process_invoice(content, doc_name=doc_name, session_id=session_id)
    elif doc_type == "support_ticket":
        agent_result = handle_support_ticket(content, doc_name=doc_name, session_id=session_id)
    elif doc_type == "contract":
        agent_result = process_contract(content, doc_name=doc_name, session_id=session_id)
    elif doc_type == "code":
        agent_result = analyze_code(content, doc_name=doc_name, session_id=session_id)
    else:
        from utils.llm_caller import call_llm
        analysis = call_llm(f"Analyze this {doc_type} document. Give: 1) Main purpose 2) Key points 3) Recommended actions\n\n{content[:2000]}")
        agent_result = {"agent": "GeneralAgent", "doc_name": doc_name, "analysis": analysis}
    emit("✅ Specialist agent complete")

    emit("📝 Generating executive summary...", "Summarizer Agent running")
    summary_result = summarize_document(content, agent_result, doc_type, doc_name=doc_name, session_id=session_id)
    emit("✅ Summary complete", summary_result.get("headline", ""))

    elapsed = round(time.time() - start_time, 1)
    log_action("Orchestrator", "pipeline_complete", output_data=f"type={doc_type}, time={elapsed}s", doc_name=doc_name, session_id=session_id)
    emit("🏁 Pipeline complete!", f"Processed in {elapsed}s")

    return {
        "session_id": session_id, "doc_name": doc_name, "doc_type": doc_type,
        "page_count": doc["page_count"], "char_count": len(content),
        "agent_result": agent_result, "summary": summary_result,
        "processing_sec": elapsed, "security": "✅ 100% local — zero data left this machine"
    }
