import json
import requests
import streamlit as st
from pypdf import PdfReader

OLLAMA_URL = "http://localhost:11434"
SYSTEM_PROMPT = """You are PAKAMNO AI, an independent assistant powered by a locally installed open model.
Reply in the language used by the user: Urdu, Roman Urdu, or English.
Be clear, accurate, and honest about uncertainty. Do not claim to browse or inspect anything unless supplied.
For cybersecurity, provide legal, defensive learning and authorized testing guidance only.
When given document context, answer using that context and say when the document does not contain the answer.
"""

st.set_page_config(
    page_title="PAKAMNO AI",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
:root {
  --brand: #064E3B;
  --brand-hover: #047857;
  --brand-soft: #D1FAE5;
  --ink: #17211D;
  --muted: #66736C;
  --line: #E4EAE6;
  --surface: #FFFFFF;
  --page: #F7F9F7;
}
.stApp {
  background: var(--page);
  color: var(--ink);
  animation: app-enter .55s ease-out both;
}
[data-testid="stHeader"] { background: rgba(247,249,247,.92); }
.block-container { max-width: 1220px; padding-top: 1.25rem; padding-bottom: 3rem; }
[data-testid="stSidebar"] {
  background: #F0F4F1;
  border-right: 1px solid var(--line);
}
[data-testid="stSidebar"] * { color: var(--ink); }
.brand-wrap {
  position: relative; overflow: hidden;
  padding: 1.2rem 1.35rem; border: 1px solid #DCE8E0;
  border-radius: 18px; background: linear-gradient(135deg,#FFFFFF 0%,#F0F8F3 100%);
  margin-bottom: 1.2rem; box-shadow: 0 5px 20px rgba(22,52,34,.045);
  animation: card-enter .65s cubic-bezier(.2,.75,.25,1) both;
}
.brand-wrap:after {
  content: ""; position:absolute; width:180px; height:180px; right:-100px; top:-115px;
  border:1px solid rgba(6,78,59,.12); border-radius:50%;
  box-shadow:0 0 0 18px rgba(6,78,59,.025),0 0 0 38px rgba(6,78,59,.02);
  pointer-events:none;
}
.brand-mark {
  display:inline-flex; width:34px; height:34px; align-items:center; justify-content:center;
  border-radius:11px; background:var(--brand); color:white; font-size:21px; font-weight:800;
  margin-bottom:.55rem; box-shadow:0 4px 12px rgba(6,78,59,.18);
  animation: mark-in .8s cubic-bezier(.2,.8,.2,1) both;
}
.brand-name { font-size: 1.85rem; font-weight: 800; letter-spacing: -.045em; color: #17211D; }
.brand-name span { color: var(--brand); }
.brand-tag { color: #66736C; font-size: .91rem; margin-top: .25rem; }
.eyebrow { color:var(--brand-hover); font-size:.72rem; font-weight:700; letter-spacing:.14em; }
.section-card {
  border:1px solid var(--line); border-radius:18px;
  background:var(--surface); padding:1.15rem 1.25rem;
  box-shadow:0 5px 20px rgba(22,52,34,.035);
  animation: card-enter .5s ease-out both;
}
div.stButton > button, div.stDownloadButton > button, [data-testid="stLinkButton"] a {
  border-radius: 11px; border: 1px solid #D7E2DA;
  transition: transform .18s ease, box-shadow .18s ease, background .18s ease, border-color .18s ease;
}
div.stButton > button:hover, div.stDownloadButton > button:hover, [data-testid="stLinkButton"] a:hover {
  transform: translateY(-2px); border-color:#7BAA8E;
  box-shadow:0 7px 18px rgba(6,78,59,.10);
}
div.stButton > button[kind="primary"] {
  background: var(--brand); color: white; border-color:var(--brand);
}
div.stButton > button[kind="primary"]:hover { background:var(--brand-hover); }
[data-testid="stChatMessage"] {
  background: #FFFFFF; border: 1px solid var(--line);
  border-radius: 16px; padding: .8rem; box-shadow:0 3px 14px rgba(22,52,34,.035);
  animation: message-in .28s ease-out both;
}
[data-testid="stChatInput"] { border-color: #CAD8CE; border-radius:16px; }
[data-testid="stChatInput"]:focus-within { border-color:var(--brand-hover); box-shadow:0 0 0 3px rgba(6,78,59,.08); }
h1,h2,h3,h4 { color:#17211D; letter-spacing:-.025em; }
p, label, .stMarkdown { color:#27352D; }
small, .muted { color:var(--muted); }
a { color:#047857 !important; }
hr { border-color: var(--line); }
[data-testid="stTabs"] button { transition:color .18s ease, border-color .18s ease; }
[data-testid="stTabs"] button[aria-selected="true"] { color:var(--brand) !important; }
@keyframes app-enter { from { opacity:0; } to { opacity:1; } }
@keyframes card-enter { from { opacity:0; transform:translateY(9px); } to { opacity:1; transform:translateY(0); } }
@keyframes message-in { from { opacity:0; transform:translateY(7px); } to { opacity:1; transform:translateY(0); } }
@keyframes mark-in { 0% { opacity:0; transform:scale(.72) rotate(-10deg); } 70% { transform:scale(1.08) rotate(2deg); } 100% { opacity:1; transform:scale(1) rotate(0); } }
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration:.01ms !important; transition-duration:.01ms !important; }
}
</style>
<div class="brand-wrap">
  <div class="brand-mark">P</div>
  <div class="eyebrow">PAKISTANI AI PROJECT</div>
  <div class="brand-name">PAKAMNO <span>AI</span></div>
  <div class="brand-tag">Pakistan's Next Generation AI</div>
</div>
""", unsafe_allow_html=True)

def get_models():
    try:
        response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=4)
        response.raise_for_status()
        return [item["name"] for item in response.json().get("models", [])]
    except (requests.RequestException, ValueError, KeyError):
        return []

def ask_ollama(model, messages):
    payload = {
        "model": model,
        "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + messages,
        "stream": True,
    }
    with requests.post(
        f"{OLLAMA_URL}/api/chat", json=payload, stream=True, timeout=(10, 300)
    ) as response:
        response.raise_for_status()
        for line in response.iter_lines():
            if line:
                item = json.loads(line.decode("utf-8"))
                part = item.get("message", {}).get("content", "")
                if part:
                    yield part
                if item.get("done"):
                    break

def extract_pdf(uploaded_file):
    reader = PdfReader(uploaded_file)
    pages = []
    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""
        if page_text.strip():
            pages.append(f"[Page {page_number}]\n{page_text}")
    return "\n\n".join(pages)

def search_web(query, max_results=5):
    from ddgs import DDGS
    return list(DDGS().text(query, max_results=max_results))

with st.sidebar:
    st.markdown("### ⚡ Workspace")
    models = get_models()
    selected_model = st.selectbox(
        "Local AI model",
        options=models if models else ["No model detected"],
        disabled=not models,
    )
    model = selected_model if models else None

    if model:
        st.success("Ollama connected")
    else:
        st.warning("Ollama or a local model was not detected.")
        st.code("ollama pull qwen2.5:3b", language="powershell")
        st.link_button("Install Ollama", "https://ollama.com/download", use_container_width=True)

    st.divider()
    if st.button("＋ New chat", use_container_width=True):
        st.session_state.chat = []
        st.rerun()

    st.caption("Local-first prototype. Chat and PDF text are processed by Ollama on this computer.")
    st.caption("Avoid uploading confidential or sensitive documents.")

if "chat" not in st.session_state:
    st.session_state.chat = []

chat_tab, pdf_tab, research_tab, about_tab = st.tabs(
    ["💬  Chat", "📄  Ask a PDF", "⌕  Web research", "ⓘ  About"]
)

with chat_tab:
    st.subheader("Your AI workspace")
    st.caption("Ask a question in English, Urdu, or Roman Urdu.")
    if not st.session_state.chat:
        st.markdown("""
        <div class="section-card">
          <div class="eyebrow">WELCOME</div>
          <h3 style="margin:.35rem 0;">What would you like to explore?</h3>
          <p style="color:#A9BBD2;margin-bottom:0;">Start a conversation with PAKAMNO AI. Your model runs locally through Ollama.</p>
        </div>
        """, unsafe_allow_html=True)

    for message in st.session_state.chat:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Message PAKAMNO AI...")
    if prompt:
        st.session_state.chat.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        if not model:
            st.error("First start Ollama and install a model. See the sidebar instructions.")
        else:
            with st.chat_message("assistant"):
                try:
                    answer = st.write_stream(ask_ollama(model, st.session_state.chat))
                    st.session_state.chat.append(
                        {"role": "assistant", "content": answer or ""}
                    )
                except requests.RequestException as error:
                    st.error(f"Could not reach Ollama: {error}")
                except (ValueError, KeyError) as error:
                    st.error(f"Unexpected response from the local model: {error}")

with pdf_tab:
    st.subheader("Ask questions about a PDF")
    st.caption("Upload a text-based PDF. Scanned documents need OCR, which is not included in this version.")
    uploaded_pdf = st.file_uploader("Choose a PDF file", type=["pdf"], key="pdf_upload")
    if uploaded_pdf:
        try:
            pdf_text = extract_pdf(uploaded_pdf)
            if not pdf_text.strip():
                st.warning("No selectable text was found. This PDF may be scanned or image-only.")
            else:
                st.success(f"Extracted {len(pdf_text):,} characters.")
                with st.expander("Preview extracted text"):
                    st.text(pdf_text[:6000])
                question = st.text_input("Your question about this PDF")
                if st.button("Ask PAKAMNO AI", type="primary", disabled=not question or not model):
                    pdf_messages = [{
                        "role": "user",
                        "content": (
                            "Answer using only the PDF context below. Mention page numbers where possible. "
                            "If the answer is not present, say so.\n\n"
                            f"PDF CONTEXT:\n{pdf_text[:24000]}\n\nQUESTION:\n{question}"
                        ),
                    }]
                    with st.spinner("Reading the PDF with your local model..."):
                        try:
                            st.write_stream(ask_ollama(model, pdf_messages))
                        except requests.RequestException as error:
                            st.error(f"Could not reach Ollama: {error}")
        except Exception as error:
            st.error(f"Could not read this PDF: {error}")

with research_tab:
    st.subheader("Web research")
    st.caption("Searches public web snippets. Always open and verify sources before relying on them.")
    query = st.text_input("What would you like to research?", key="research_query")
    if st.button("Search the web", type="primary", disabled=not query.strip()):
        try:
            with st.spinner("Searching public web results..."):
                results = search_web(query.strip())
            if not results:
                st.info("No results returned. Try a different search phrase.")
            else:
                st.markdown("#### Sources")
                for index, result in enumerate(results, start=1):
                    title = result.get("title", "Untitled")
                    url = result.get("href", "")
                    snippet = result.get("body", "")
                    if url:
                        st.markdown(f"**{index}. [{title}]({url})**")
                    else:
                        st.markdown(f"**{index}. {title}**")
                    st.write(snippet)

                if model:
                    context = "\n\n".join(
                        f"Result {index}: {item.get('title','')}\n"
                        f"URL: {item.get('href','')}\nSnippet: {item.get('body','')}"
                        for index, item in enumerate(results, start=1)
                    )
                    st.markdown("#### AI summary")
                    summary_messages = [{
                        "role": "user",
                        "content": (
                            "Summarize these search snippets. Separate facts from uncertainty. "
                            "Include source URLs beside relevant claims and do not invent details.\n\n"
                            + context
                        ),
                    }]
                    with st.spinner("Summarizing with your local model..."):
                        st.write_stream(ask_ollama(model, summary_messages))
                else:
                    st.info("Install and start an Ollama model to generate an AI summary.")
        except ImportError:
            st.error("Web search package is missing. Run: pip install -r requirements.txt")
        except Exception as error:
            st.error(f"Search failed: {error}")

with about_tab:
    st.subheader("About PAKAMNO AI")
    st.markdown("""
<div class="section-card">
  <div class="eyebrow">PAKISTAN'S NEXT GENERATION AI</div>
  <h3>Independent project. Local-first prototype.</h3>
  <p style="color:#A9BBD2;">PAKAMNO AI is an application interface that connects to an open model installed locally through Ollama.</p>
</div>
""", unsafe_allow_html=True)
    st.markdown("**Included in v1.0**")
    st.markdown("- Local AI chat with a model installed through Ollama\n- Session-based conversation history\n- Text extraction and Q&A for text-based PDFs\n- Basic public web search with source links and local-model summaries")
    st.markdown("**Not included yet**")
    st.markdown("- A newly trained foundation model\n- Image understanding or image generation\n- Voice input/output\n- User accounts, cloud sync, or mobile app packaging\n- Guaranteed factual accuracy")
    st.info(
        "Privacy: chat prompts and PDF text are sent to the local Ollama service. "
        "Web research sends your query to a public search provider. Avoid confidential documents."
    )
    st.caption("Prototype v1.0 · Model capability depends on the model installed and your computer.")
