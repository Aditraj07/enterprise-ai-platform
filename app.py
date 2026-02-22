import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import security_config
import streamlit as st
import tempfile
from utils.audit_logger import get_recent_logs
from utils.llm_caller import check_ollama_running, list_local_models
from orchestrator import process_document

st.set_page_config(page_title="Enterprise AI Platform", page_icon="🤖", layout="wide")

st.markdown("""
<style>
.agent-step { background:#1a1a2e; border-left:3px solid #e94560; padding:0.5rem 1rem; margin:0.3rem 0; border-radius:0 8px 8px 0; color:#ccd6f6; font-family:monospace; font-size:0.9rem; }
.security-badge { background:#0d2137; border:1px solid #00b894; border-radius:8px; padding:0.6rem 1rem; color:#00b894; font-size:0.85rem; text-align:center; }
</style>
""", unsafe_allow_html=True)

st.markdown("# 🤖 Enterprise AI Platform")
st.markdown("**Multi-Agent Document Intelligence • 100% On-Premise • Zero Data Leakage**")
st.divider()

with st.sidebar:
    st.markdown("## ⚙️ System Status")
    if check_ollama_running():
        st.success("✅ Ollama Running (Local)")
        models = list_local_models()
        if models:
            st.info(f"📦 {', '.join(models[:2])}")
    else:
        st.error("❌ Ollama not running!\nRun: ollama serve")
    st.divider()
    st.markdown("## 🔒 Security")
    st.markdown('<div class="security-badge">🛡️ Air-gap Active<br>All telemetry DISABLED<br>Zero outbound connections</div>', unsafe_allow_html=True)
    st.divider()
    st.markdown("## 🤖 Pipeline")
    st.markdown("```\n📄 Input\n  ↓\n🔍 Classifier\n  ↓\n💰 Invoice / 🎫 Support\n📝 Contract / 💻 Code\n  ↓\n📝 Summarizer\n  ↓\n🗄️ Audit Log\n```")

tab1, tab2, tab3 = st.tabs(["📤 Process Document", "💬 Ask Questions", "📋 Audit Trail"])

with tab1:
    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown("### 📁 Upload Document")
        uploaded_file = st.file_uploader("Drop any document here", type=["pdf", "docx", "txt", "py", "js", "md"])
        if uploaded_file:
            st.info(f"📄 **{uploaded_file.name}** ({len(uploaded_file.getvalue())/1024:.1f} KB)")
            if st.button("🚀 Process with AI Agents", type="primary", use_container_width=True):
                if not check_ollama_running():
                    st.error("❌ Ollama is not running! Run: ollama serve")
                else:
                    suffix = os.path.splitext(uploaded_file.name)[1]
                    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                        tmp.write(uploaded_file.getvalue())
                        tmp_path = tmp.name
                    st.markdown("### 🧠 Agent Thought Process")
                    steps_container = st.container()
                    step_log = []
                    def on_progress(step, detail=""):
                        step_log.append((step, detail))
                        with steps_container:
                            for s, d in step_log:
                                st.markdown(f'<div class="agent-step">{s} <span style="color:#636e72">{d}</span></div>', unsafe_allow_html=True)
                    with st.spinner("Multi-agent pipeline running..."):
                        result = process_document(tmp_path, progress_callback=on_progress)
                    os.unlink(tmp_path)
                    st.session_state["last_result"] = result
                    st.session_state["doc_content"] = uploaded_file.getvalue().decode("utf-8", errors="ignore")

    with col2:
        if "last_result" in st.session_state:
            result = st.session_state["last_result"]
            if "error" in result:
                st.error(result["error"])
            else:
                st.markdown("### 📊 Results")
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Type", result["doc_type"].upper())
                m2.metric("Pages", result["page_count"])
                m3.metric("Time", f"{result['processing_sec']}s")
                m4.metric("Security", "🔒 Local")
                st.divider()
                summary = result.get("summary", {})
                st.markdown(f"**🎯 {summary.get('headline', '')}**")
                st.markdown(summary.get("summary", ""))
                st.divider()
                ar = result.get("agent_result", {})
                dt = result["doc_type"]
                if dt == "invoice":
                    ext = ar.get("extracted", {})
                    st.markdown(f"**Vendor:** {ext.get('vendor_name','N/A')} | **Amount:** {ext.get('total_amount','N/A')} | **Status:** {'🚨 FLAGGED' if ar.get('anomalies') else '✅ CLEAN'}")
                    for a in ar.get("anomalies", []):
                        st.warning(a)
                elif dt == "support_ticket":
                    colors = {"critical":"🔴","high":"🟠","medium":"🟡","low":"🟢"}
                    p = ar.get("priority","medium")
                    st.markdown(f"**Priority:** {colors.get(p,'⚪')} {p.upper()}")
                    st.markdown(f"**Issue:** {ar.get('issue_summary','')}")
                    st.text_area("Drafted Reply", value=ar.get("drafted_reply",""), height=180, disabled=True)
                elif dt == "contract":
                    ext = ar.get("extracted", {})
                    st.markdown(f"**Parties:** {', '.join(ext.get('parties',[]))}")
                    st.markdown(f"**Type:** {ext.get('contract_type','N/A')} | **Expiry:** {ext.get('expiry_date','N/A')}")
                    st.markdown("**Risks:**")
                    st.markdown(ar.get("risks",""))
                elif dt == "code":
                    with st.expander("💡 Explanation", expanded=True): st.markdown(ar.get("explanation",""))
                    with st.expander("🐛 Bugs"): st.markdown(ar.get("bugs_found",""))
                    with st.expander("🧪 Unit Tests"): st.code(ar.get("unit_tests",""))
                else:
                    st.markdown(ar.get("analysis",""))

with tab2:
    if "last_result" not in st.session_state:
        st.info("👆 Process a document first")
    else:
        result = st.session_state["last_result"]
        content = st.session_state.get("doc_content", "")
        st.markdown(f"📄 Loaded: **{result['doc_name']}** ({result['doc_type'].upper()})")
        if "chat_history" not in st.session_state:
            st.session_state["chat_history"] = []
        for msg in st.session_state["chat_history"]:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
        if question := st.chat_input("Ask anything about this document..."):
            st.session_state["chat_history"].append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.markdown(question)
            with st.chat_message("assistant"):
                with st.spinner("Thinking locally..."):
                    from utils.llm_caller import call_llm
                    history = "\n".join([f"{m['role'].upper()}: {m['content']}" for m in st.session_state["chat_history"][-6:]])
                    answer = call_llm(f"Answer based ONLY on this document:\n\n{content[:3000]}\n\nConversation:\n{history}")
                    st.markdown(answer)
                    st.session_state["chat_history"].append({"role": "assistant", "content": answer})
        if st.button("🗑️ Clear Chat"):
            st.session_state["chat_history"] = []
            st.rerun()

with tab3:
    st.markdown("### 📋 Audit Trail — Every AI Decision Logged Locally")
    if st.button("🔄 Refresh"):
        st.rerun()
    logs = get_recent_logs(100)
    if not logs:
        st.info("No logs yet. Process a document first.")
    else:
        m1, m2 = st.columns(2)
        m1.metric("Total Actions", len(logs))
        m2.metric("Unique Agents", len(set(l["agent_name"] for l in logs)))
        st.divider()
        for log in logs[:30]:
            c1, c2, c3, c4 = st.columns([2,2,2,4])
            c1.caption(log["timestamp"][:19].replace("T"," "))
            c2.markdown(f"`{log['agent_name']}`")
            c3.markdown(f"**{log['action']}**")
            c4.caption(f"{log['doc_name'] or '—'} → {(log['output_data'] or '')[:60]}")
