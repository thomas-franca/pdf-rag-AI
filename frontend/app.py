import html

import requests
import streamlit as st


API_URL = "http://127.0.0.1:8000"


st.set_page_config(page_title="PDF RAG Assistant", layout="wide")


st.markdown(
    """
    <style>
      :root {
        --app-primary: #ff6d5a;
        --app-primary-soft: rgba(255, 109, 90, 0.14);
        --app-success: #17bf79;
        --app-warning: #f59e0b;
        --app-error: #ef4444;
        --app-info: #3b82f6;
        --app-bg: #17181d;
        --app-panel: #23242b;
        --app-panel-2: #2b2c34;
        --app-text: #f4f4f5;
        --app-muted: #a1a1aa;
        --app-border: #3f4048;
        --app-radius: 8px;
      }

      .stApp {
        background: var(--app-bg);
        color: var(--app-text);
      }

      .block-container {
        padding-top: 2rem;
        max-width: 1260px;
      }

      h1, h2, h3 {
        letter-spacing: 0;
      }

      div[data-testid="stSidebar"] {
        background: #202128;
        border-right: 1px solid var(--app-border);
      }

      div[data-testid="stSidebar"] label,
      div[data-testid="stSidebar"] p {
        color: var(--app-muted);
      }

      .app-hero {
        border: 1px solid var(--app-border);
        background: linear-gradient(135deg, #23242b 0%, #1b1c22 100%);
        border-radius: var(--app-radius);
        padding: 22px 24px;
        margin-bottom: 18px;
      }

      .app-eyebrow {
        color: var(--app-primary);
        font-size: 12px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0;
        margin-bottom: 8px;
      }

      .app-title {
        color: var(--app-text);
        font-size: 34px;
        line-height: 1.15;
        font-weight: 800;
        margin: 0 0 8px;
      }

      .app-subtitle {
        color: var(--app-muted);
        font-size: 15px;
        margin: 0;
        max-width: 740px;
      }

      .app-card {
        border: 1px solid var(--app-border);
        background: var(--app-panel);
        border-radius: var(--app-radius);
        padding: 16px;
        margin-bottom: 14px;
      }

      .app-card-title {
        color: var(--app-muted);
        font-size: 13px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0;
        margin-bottom: 10px;
      }

      .app-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        border-radius: 8px;
        padding: 4px 10px;
        font-size: 12px;
        font-weight: 700;
        border: 1px solid transparent;
        margin: 0 6px 6px 0;
      }

      .app-badge-success {
        color: var(--app-success);
        background: rgba(23, 191, 121, 0.12);
        border-color: rgba(23, 191, 121, 0.22);
      }

      .app-badge-warning {
        color: var(--app-warning);
        background: rgba(245, 158, 11, 0.12);
        border-color: rgba(245, 158, 11, 0.24);
      }

      .app-badge-info {
        color: var(--app-info);
        background: rgba(59, 130, 246, 0.12);
        border-color: rgba(59, 130, 246, 0.24);
      }

      .app-kv {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 10px;
        margin-bottom: 14px;
      }

      .app-kv-item {
        border: 1px solid var(--app-border);
        border-radius: var(--app-radius);
        background: #1e1f25;
        padding: 12px;
      }

      .app-kv-label {
        color: var(--app-muted);
        font-size: 12px;
        margin-bottom: 4px;
      }

      .app-kv-value {
        color: var(--app-text);
        font-size: 16px;
        font-weight: 800;
      }

      .app-panel {
        border-left: 3px solid var(--app-primary);
        background: #1f2026;
        border-radius: 6px;
        padding: 12px 14px;
        margin: 10px 0;
        color: var(--app-text);
      }

      .app-source {
        border: 1px solid var(--app-border);
        border-left: 3px solid var(--app-info);
        background: #1f2026;
        border-radius: 6px;
        padding: 10px 12px;
        margin-bottom: 8px;
      }

      .app-source-page {
        color: var(--app-info);
        font-weight: 800;
        font-size: 12px;
        margin-bottom: 6px;
      }

      .app-loading {
        border: 1px solid var(--app-border);
        background: #1f2026;
        border-radius: var(--app-radius);
        padding: 14px;
        margin-bottom: 14px;
      }

      .app-loading-title {
        color: var(--app-text);
        font-size: 14px;
        font-weight: 800;
        margin-bottom: 4px;
      }

      .app-loading-copy {
        color: var(--app-muted);
        font-size: 13px;
        margin-bottom: 10px;
      }

      .app-progress-track {
        height: 6px;
        border-radius: 6px;
        background: var(--app-border);
        overflow: hidden;
      }

      .app-progress-fill {
        height: 100%;
        width: 72%;
        background: var(--app-primary);
        border-radius: 6px;
      }

      .app-muted {
        color: var(--app-muted);
      }

      .stButton > button {
        border-radius: 8px;
        border: 1px solid var(--app-border);
        background: var(--app-primary-soft);
        color: var(--app-text);
        font-weight: 700;
      }

      .stButton > button:hover {
        border-color: var(--app-primary);
        color: var(--app-text);
      }

      .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        border-bottom: 1px solid var(--app-border);
      }

      .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0;
        padding: 10px 14px;
      }

      @media (max-width: 900px) {
        .app-kv {
          grid-template-columns: 1fr;
        }
        .app-title {
          font-size: 28px;
        }
      }
    </style>
    """,
    unsafe_allow_html=True,
)


def safe_text(value: object) -> str:
    return html.escape(str(value or ""))


def badge(label: str, variant: str = "info") -> str:
    return f'<span class="app-badge app-badge-{variant}">{safe_text(label)}</span>'


def render_card(title: str, body: str) -> None:
    st.markdown(
        f"""
        <div class="app-card">
          <div class="app-card-title">{safe_text(title)}</div>
          {body}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_source(page: object, content: object) -> None:
    st.markdown(
        f"""
        <div class="app-source">
          <div class="app-source-page">Page {safe_text(page)}</div>
          <div>{safe_text(content)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_loading_state(title: str, copy: str) -> None:
    st.markdown(
        f"""
        <div class="app-loading">
          <div class="app-loading-title">{safe_text(title)}</div>
          <div class="app-loading-copy">{safe_text(copy)}</div>
          <div class="app-progress-track"><div class="app-progress-fill"></div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def fetch_documents(base_url: str) -> list[dict]:
    response = requests.get(f"{base_url}/documents", timeout=20)
    response.raise_for_status()
    return response.json()["items"]


def fetch_ollama_status(base_url: str) -> dict:
    response = requests.get(f"{base_url}/health/ollama", timeout=5)
    response.raise_for_status()
    return response.json()


def upload_document(base_url: str, uploaded_file) -> dict:
    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
    response = requests.post(f"{base_url}/documents/upload", files=files, timeout=120)
    response.raise_for_status()
    return response.json()


def ask_question(base_url: str, document_id: int, question: str) -> dict:
    response = requests.post(
        f"{base_url}/chat/ask",
        json={"document_id": document_id, "question": question},
        timeout=120,
    )
    response.raise_for_status()
    return response.json()


def fetch_insights(base_url: str, document_id: int) -> dict:
    response = requests.get(f"{base_url}/documents/{document_id}/insights", timeout=180)
    response.raise_for_status()
    return response.json()


st.markdown(
    """
    <div class="app-hero">
      <div class="app-eyebrow">Local PDF Assistant</div>
      <h1 class="app-title">PDF RAG Assistant</h1>
      <p class="app-subtitle">
        Upload a PDF, generate a structured reading, and ask questions with local retrieval.
        When Ollama is active, answers are generated by a local model on your machine.
      </p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Connection")
    api_url = st.text_input("API URL", value=API_URL)

    try:
        ollama_status = fetch_ollama_status(api_url)
        if ollama_status["available"]:
            st.markdown(badge(f"Ollama active: {ollama_status['model']}", "success"), unsafe_allow_html=True)
        else:
            st.markdown(badge(f"Local fallback: {ollama_status['model']}", "warning"), unsafe_allow_html=True)
    except requests.RequestException:
        st.markdown(badge("API not verified", "warning"), unsafe_allow_html=True)

    st.caption("Use `http://127.0.0.1:8000` for the local backend.")


left, right = st.columns([0.9, 1.35], gap="large")

with left:
    st.markdown('<div class="app-card-title">Input</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader("Select a PDF", type=["pdf"])

    if st.button("Upload PDF", use_container_width=True, disabled=uploaded_file is None):
        try:
            with st.spinner("Extracting text and indexing the document..."):
                document = upload_document(api_url, uploaded_file)
            st.success(f"Document uploaded: {document['original_name']}")
        except requests.RequestException as exc:
            st.error(f"Upload failed: {exc}")

    st.markdown('<div class="app-card-title">Documents</div>', unsafe_allow_html=True)
    try:
        documents = fetch_documents(api_url)
        if documents:
            selected = st.selectbox(
                "Choose a document",
                options=documents,
                format_func=lambda item: f"#{item['id']} - {item['original_name']}",
            )
            st.markdown(
                f"""
                <div class="app-kv">
                  <div class="app-kv-item">
                    <div class="app-kv-label">Document</div>
                    <div class="app-kv-value">#{safe_text(selected['id'])}</div>
                  </div>
                  <div class="app-kv-item">
                    <div class="app-kv-label">Pages</div>
                    <div class="app-kv-value">{safe_text(selected['pages'])}</div>
                  </div>
                  <div class="app-kv-item">
                    <div class="app-kv-label">Status</div>
                    <div class="app-kv-value">{safe_text(selected['status'])}</div>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            selected = None
            st.info("No documents have been uploaded yet.")
    except requests.RequestException as exc:
        selected = None
        st.error(f"Could not load documents: {exc}")

with right:
    tab_summary, tab_chat = st.tabs(["Document Reading", "Questions"])

    with tab_summary:
        st.markdown('<div class="app-card-title">Analysis</div>', unsafe_allow_html=True)
        can_summarize = selected is not None
        if st.button("Read Document", use_container_width=True, disabled=not can_summarize):
            try:
                loading_slot = st.empty()
                with loading_slot.container():
                    render_loading_state(
                        "Reading the document",
                        "Cleaning extracted text, selecting reliable passages, and preparing a structured reading.",
                    )
                with st.spinner("This may take a moment if a local model is active."):
                    insights = fetch_insights(api_url, selected["id"])
                loading_slot.empty()

                render_card(
                    "Summary",
                    f'<div class="app-panel">{safe_text(insights["summary"])}</div>',
                )
                render_card(
                    "Reading Notes",
                    f'<div class="app-panel">{safe_text(insights["thought"])}</div>',
                )

                themes = insights.get("themes", [])
                key_phrases = insights.get("key_phrases", [])
                theme_badges = "".join(badge(theme, "info") for theme in themes) or '<span class="app-muted">No strong themes found.</span>'
                keyword_badges = "".join(badge(word, "success") for word in key_phrases) or '<span class="app-muted">No keywords found.</span>'

                render_card("Themes", theme_badges)
                render_card("Keywords", keyword_badges)

                st.markdown('<div class="app-card-title">Important Passages</div>', unsafe_allow_html=True)
                for highlight in insights.get("highlights", []):
                    st.markdown(f'<div class="app-source">{safe_text(highlight)}</div>', unsafe_allow_html=True)
            except requests.RequestException as exc:
                st.error(f"Could not read the document: {exc}")

    with tab_chat:
        st.markdown('<div class="app-card-title">Question</div>', unsafe_allow_html=True)
        question = st.text_area(
            "Question",
            placeholder="Example: What is the main purpose of this document?",
            height=128,
        )
        can_ask = selected is not None and bool(question.strip())
        if st.button("Ask Question", use_container_width=True, disabled=not can_ask):
            try:
                with st.spinner("Retrieving relevant passages and generating an answer..."):
                    answer = ask_question(api_url, selected["id"], question.strip())

                render_card(
                    "Answer",
                    f'<div class="app-panel">{safe_text(answer["answer"])}</div>',
                )

                st.markdown('<div class="app-card-title">Sources</div>', unsafe_allow_html=True)
                for source in answer["sources"]:
                    render_source(source["page_number"], source["content"])
            except requests.RequestException as exc:
                st.error(f"Could not answer the question: {exc}")
