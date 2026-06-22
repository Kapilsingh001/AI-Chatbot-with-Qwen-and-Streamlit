"""
AI Chatbot — Streamlit front end for a FastAPI + Qwen backend.

Run with:
    pip install streamlit requests
    streamlit run app.py
"""

import re
import streamlit as st
import requests
from datetime import datetime

DEFAULT_API_URL = "http://127.0.0.1:8000/chat"
URL_PATTERN = re.compile(r"^https?://[^\s/]+(?::\d+)?(/[^\s]*)?$")

st.set_page_config(
    page_title="AI Chatbot",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------------------------------
# Theme — "calm conversation": soft pastel gradient, rounded everything,
# gentle motion. The header's breathing orb is the one signature touch;
# everything else stays quiet around it.
# --------------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Quicksand:wght@600;700&family=Inter:wght@400;500;600&display=swap');

    :root {
        --grad-a: #f6f3ff;
        --grad-b: #eafaf6;
        --grad-c: #fff7f0;
        --surface: #ffffff;
        --surface-soft: #faf9ff;
        --border: #ece9f7;
        --text: #3a3950;
        --text-muted: #9392ab;

        --mint: #3cc7a0;
        --mint-soft: #e6faf2;
        --peach: #ff9d72;
        --peach-soft: #fff1ea;
        --lavender: #8b7cf0;
        --lavender-soft: #f1edfe;
        --sky: #4a9de0;
        --sky-soft: #eaf4fd;
        --rose: #e0628a;
        --rose-soft: #fff0f4;
        --amber: #e3a23c;
        --amber-soft: #fdf3e3;
    }

    @keyframes bgDrift {
        0%   { background-position: 0% 50%; }
        50%  { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    @keyframes floatIn {
        from { opacity: 0; transform: translateY(8px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    @keyframes breathe {
        0%, 100% { transform: scale(1);   box-shadow: 0 0 0 0 rgba(139,124,240,.25); }
        50%      { transform: scale(1.07); box-shadow: 0 0 0 6px rgba(139,124,240,0); }
    }
    @keyframes dotBounce {
        0%, 80%, 100% { transform: scale(0.4); opacity: .5; }
        40%           { transform: scale(1);   opacity: 1; }
    }

    .stApp {
        background: linear-gradient(120deg, var(--grad-a), var(--grad-b), var(--grad-c), var(--grad-b));
        background-size: 300% 300%;
        animation: bgDrift 22s ease infinite;
    }
    [data-testid="stAppViewContainer"], [data-testid="stMarkdownContainer"] p {
        color: var(--text);
        font-family: 'Inter', sans-serif;
    }

    /* ================= HEADER ================= */
    .console-header {
        display: flex;
        align-items: center;
        gap: .8rem;
        padding: 1rem 1.2rem;
        background: linear-gradient(135deg, var(--lavender-soft), var(--mint-soft));
        border: 1px solid var(--border);
        border-radius: 20px;
        margin-bottom: 1.2rem;
        box-shadow: 0 8px 24px rgba(139,124,240,.10);
        animation: floatIn .4s ease;
    }
    .header-orb {
        width: 38px; height: 38px;
        border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        font-size: 1.1rem;
        background: linear-gradient(135deg, var(--lavender), var(--mint));
        animation: breathe 3.2s ease-in-out infinite;
        flex-shrink: 0;
    }
    .header-text { display: flex; flex-direction: column; }
    .console-title {
        font-family: 'Quicksand', sans-serif;
        font-weight: 700;
        font-size: 1.15rem;
        color: var(--text);
        line-height: 1.2;
    }
    .console-sub {
        font-family: 'Inter', sans-serif;
        font-size: .78rem;
        color: var(--text-muted);
    }
    .header-status {
        margin-left: auto;
        display: flex;
        align-items: center;
        gap: .4rem;
        font-family: 'Inter', sans-serif;
        font-size: .76rem;
        font-weight: 500;
        padding: .35rem .75rem;
        border-radius: 999px;
        white-space: nowrap;
    }
    .status-dot {
        width: 8px; height: 8px; border-radius: 50%;
        background: var(--mint);
        flex-shrink: 0;
        animation: breathe 2s ease-in-out infinite;
    }
    .status-dot.offline { background: var(--rose); animation: none; }
    .header-status.ok   { background: var(--mint-soft); color: #1f8f6f; }
    .header-status.bad  { background: var(--rose-soft); color: var(--rose); }

    /* ================= MESSAGE BUBBLES ================= */
    [data-testid="stChatMessage"] { background: transparent; border: none; padding: .2rem 0; animation: floatIn .35s ease; }
    .bubble-tag {
        font-family: 'Inter', sans-serif;
        font-size: .72rem;
        font-weight: 600;
        color: var(--text-muted);
        margin-bottom: .3rem;
    }
    .bubble {
        border-radius: 18px;
        padding: .75rem 1rem;
        font-size: .95rem;
        line-height: 1.55;
        box-shadow: 0 3px 10px rgba(60,50,100,.05);
    }
    .bubble-user { background: var(--peach-soft); color: var(--text); border: 1px solid #ffe4d4; }
    .bubble-assistant { background: var(--mint-soft); color: var(--text); border: 1px solid #d3f3e7; }
    .bubble-error { background: var(--rose-soft); color: #9c3f5d; border: 1px solid #ffd9e3; }
    .bubble-time {
        font-family: 'Inter', sans-serif;
        font-size: .65rem;
        color: var(--text-muted);
        margin-top: .35rem;
        text-align: right;
    }
    .typing-dots span {
        display: inline-block;
        width: 6px; height: 6px;
        border-radius: 50%;
        background: var(--mint);
        margin-right: 3px;
        animation: dotBounce 1.1s infinite ease-in-out;
    }
    .typing-dots span:nth-child(2) { animation-delay: .15s; }
    .typing-dots span:nth-child(3) { animation-delay: .3s; }

    /* ================= EMPTY STATE ================= */
    .empty-state {
        text-align: center;
        padding: 2.6rem 1rem;
        color: var(--text-muted);
        font-family: 'Inter', sans-serif;
        font-size: .88rem;
        border: 1.5px dashed #ddd7f7;
        border-radius: 20px;
        margin-bottom: 1rem;
        background: rgba(255,255,255,.4);
    }
    .empty-state .big { font-size: 1.6rem; display: block; margin-bottom: .4rem; }

    /* ================= SIDEBAR SHELL ================= */
    section[data-testid="stSidebar"] {
        background: var(--surface-soft);
        border-right: 1px solid var(--border);
    }
    section[data-testid="stSidebar"] > div { padding-top: .5rem; }
    .sidebar-label {
        display: flex;
        align-items: center;
        gap: .35rem;
        font-family: 'Quicksand', sans-serif;
        font-weight: 600;
        font-size: .8rem;
        color: var(--text);
        margin: 1.1rem 0 .5rem 0;
    }

    /* ================= ENDPOINT FIELD ================= */
    section[data-testid="stSidebar"] [data-testid="stTextInput"] input {
        background: var(--surface) !important;
        border: 1.5px solid var(--border) !important;
        border-radius: 14px !important;
        color: var(--lavender) !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 500 !important;
        font-size: .82rem !important;
        padding: .6rem .8rem !important;
        transition: border-color .15s ease, box-shadow .15s ease;
    }
    section[data-testid="stSidebar"] [data-testid="stTextInput"] input:focus {
        border-color: var(--mint) !important;
        box-shadow: 0 0 0 3px rgba(60,199,160,.15) !important;
    }
    section[data-testid="stSidebar"] [data-testid="stTextInput"] input::placeholder {
        color: var(--text-muted) !important;
        opacity: .8;
    }

    .conn-pill {
        display: flex;
        align-items: center;
        justify-content: space-between;
        font-family: 'Inter', sans-serif;
        font-size: .72rem;
        font-weight: 500;
        padding: .5rem .8rem;
        border-radius: 999px;
        margin: .6rem 0 .9rem 0;
    }
    .pill-online  { color: #1f8f6f; background: var(--mint-soft); }
    .pill-offline { color: var(--rose); background: var(--rose-soft); }
    .pill-invalid { color: var(--amber); background: var(--amber-soft); }
    .conn-pill-time { color: var(--text-muted); font-weight: 400; }
    .conn-pill::before {
        content: "●";
        margin-right: .35rem;
        font-size: .6rem;
    }

    /* ================= BUTTONS (pill, pastel, lifty) ================= */
    section[data-testid="stSidebar"] [data-testid="stButton"] button,
    section[data-testid="stSidebar"] [data-testid="stDownloadButton"] button {
        background: var(--lavender-soft) !important;
        border: none !important;
        color: var(--lavender) !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 600 !important;
        font-size: .8rem !important;
        border-radius: 999px !important;
        padding: .5rem .6rem !important;
        transition: transform .15s ease, box-shadow .15s ease, background .15s ease;
    }
    section[data-testid="stSidebar"] [data-testid="stButton"] button:hover,
    section[data-testid="stSidebar"] [data-testid="stDownloadButton"] button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 14px rgba(139,124,240,.20);
    }
    section[data-testid="stSidebar"] [data-testid="stButton"] button:active,
    section[data-testid="stSidebar"] [data-testid="stDownloadButton"] button:active {
        transform: translateY(0);
    }
    section[data-testid="stSidebar"] [data-testid="stButton"] button:disabled,
    section[data-testid="stSidebar"] [data-testid="stDownloadButton"] button:disabled {
        opacity: .4 !important;
        transform: none !important;
        box-shadow: none !important;
    }
    /* give each action its own gentle color, in DOM order: Recheck, Reset, Clear */
    section[data-testid="stSidebar"] [data-testid="stButton"]:nth-of-type(1) button {
        background: var(--sky-soft) !important; color: var(--sky) !important;
    }
    section[data-testid="stSidebar"] [data-testid="stButton"]:nth-of-type(1) button:hover { background: var(--sky) !important; color: #fff !important; }
    section[data-testid="stSidebar"] [data-testid="stButton"]:nth-of-type(3) button {
        background: var(--rose-soft) !important; color: var(--rose) !important;
    }
    section[data-testid="stSidebar"] [data-testid="stButton"]:nth-of-type(3) button:hover { background: var(--rose) !important; color: #fff !important; }
    section[data-testid="stSidebar"] [data-testid="stDownloadButton"] button {
        background: var(--mint-soft) !important; color: #1f8f6f !important;
    }
    section[data-testid="stSidebar"] [data-testid="stDownloadButton"] button:hover { background: var(--mint) !important; color: #fff !important; }

    .msg-count-pill {
        display: inline-flex;
        align-items: center;
        gap: .5rem;
        font-family: 'Inter', sans-serif;
        font-size: .85rem;
        color: var(--text);
    }
    .msg-count-pill b {
        background: var(--lavender-soft);
        color: var(--lavender);
        border-radius: 999px;
        padding: .1rem .55rem;
        font-weight: 700;
    }

    /* ================= CHAT INPUT ================= */
    [data-testid="stChatInput"] {
        border-radius: 999px !important;
    }
    [data-testid="stChatInput"] textarea {
        background: var(--surface) !important;
        border: 1.5px solid var(--border) !important;
        border-radius: 999px !important;
        color: var(--text) !important;
        padding-left: .9rem !important;
    }
    [data-testid="stChatInput"] textarea:focus {
        border-color: var(--mint) !important;
        box-shadow: 0 0 0 3px rgba(60,199,160,.15) !important;
    }

    /* ================= FOOTER ================= */
    .status-bar-wrap { display: flex; justify-content: center; margin-top: .8rem; }
    .status-bar {
        font-family: 'Inter', sans-serif;
        font-size: .72rem;
        color: var(--text-muted);
        text-align: center;
        padding: .45rem 1.1rem;
        border-radius: 999px;
        background: rgba(255,255,255,.55);
        border: 1px solid var(--border);
    }
    .status-bar .ok  { color: #1f8f6f; font-weight: 600; }
    .status-bar .bad { color: var(--rose); font-weight: 600; }
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------
# State
# --------------------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "api_url" not in st.session_state:
    st.session_state.api_url = DEFAULT_API_URL
if "online" not in st.session_state:
    st.session_state.online = None  # None = unknown, True/False once checked
if "last_checked" not in st.session_state:
    st.session_state.last_checked = None


def is_valid_url(url: str) -> bool:
    return bool(URL_PATTERN.match(url.strip()))


def check_connection(url: str) -> bool:
    """Best-effort reachability check. A non-connection error (e.g. 404/405)
    still means a server answered, so it counts as online."""
    base = url.rsplit("/chat", 1)[0] if url.endswith("/chat") else url
    try:
        requests.get(base or "/", timeout=2)
        return True
    except requests.exceptions.ConnectionError:
        return False
    except Exception:
        return True


if st.session_state.online is None and is_valid_url(st.session_state.api_url):
    st.session_state.online = check_connection(st.session_state.api_url)
    st.session_state.last_checked = datetime.now().strftime("%H:%M:%S")

# --------------------------------------------------------------------------
# Sidebar
# --------------------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="sidebar-label">🔗 Endpoint</div>', unsafe_allow_html=True)

    url_input = st.text_input(
        "Endpoint",
        value=st.session_state.api_url,
        label_visibility="collapsed",
        placeholder="http://127.0.0.1:8000/chat",
    )

    if url_input != st.session_state.api_url:
        st.session_state.api_url = url_input
        if is_valid_url(url_input):
            st.session_state.online = check_connection(url_input)
        else:
            st.session_state.online = False
        st.session_state.last_checked = datetime.now().strftime("%H:%M:%S")
        st.rerun()

    valid = is_valid_url(st.session_state.api_url)
    if not valid:
        pill_class, pill_text = "pill-invalid", "That doesn't look like a URL"
    elif st.session_state.online:
        pill_class, pill_text = "pill-online", "Reachable"
    else:
        pill_class, pill_text = "pill-offline", "Can't reach it"

    checked_str = f"checked {st.session_state.last_checked}" if st.session_state.last_checked else ""
    st.markdown(
        f'<div class="conn-pill {pill_class}"><span>{pill_text}</span>'
        f'<span class="conn-pill-time">{checked_str}</span></div>',
        unsafe_allow_html=True,
    )

    bcol1, bcol2 = st.columns(2)
    with bcol1:
        if st.button("↻ Recheck", use_container_width=True):
            st.session_state.online = check_connection(st.session_state.api_url) if valid else False
            st.session_state.last_checked = datetime.now().strftime("%H:%M:%S")
            st.rerun()
    with bcol2:
        if st.button("⟲ Reset", use_container_width=True, disabled=st.session_state.api_url == DEFAULT_API_URL):
            st.session_state.api_url = DEFAULT_API_URL
            st.session_state.online = check_connection(DEFAULT_API_URL)
            st.session_state.last_checked = datetime.now().strftime("%H:%M:%S")
            st.rerun()

    st.markdown('<div class="sidebar-label">💬 Session</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="msg-count-pill"><b>{len(st.session_state.messages)}</b> messages so far</div>',
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        if st.button("🗑 Clear", use_container_width=True, disabled=not st.session_state.messages):
            st.session_state.messages = []
            st.rerun()
    with c2:
        log = "\n\n".join(
            f"[{m.get('time', '')}] {m['role'].upper()}: {m['content']}"
            for m in st.session_state.messages
        )
        st.download_button(
            "⬇ Export",
            data=log,
            file_name="chat_log.txt",
            use_container_width=True,
            disabled=not st.session_state.messages,
        )

    st.markdown('<div class="sidebar-label">ℹ️ About</div>', unsafe_allow_html=True)
    st.caption("FastAPI backend · Qwen model\nA calm little space to chat.")

# --------------------------------------------------------------------------
# Header
# --------------------------------------------------------------------------
status_class = "header-status ok" if st.session_state.online else "header-status bad"
dot_class = "status-dot" if st.session_state.online else "status-dot offline"
status_text = "Connected" if st.session_state.online else "Reconnecting…"
st.markdown(
    f"""
    <div class="console-header">
        <div class="header-orb">🤖</div>
        <div class="header-text">
            <div class="console-title">AI Chatbot</div>
            <div class="console-sub">Take your time — ask me anything</div>
        </div>
        <div class="{status_class}"><span class="{dot_class}"></span>{status_text}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------
# History
# --------------------------------------------------------------------------
if not st.session_state.messages:
    st.markdown(
        '<div class="empty-state"><span class="big">🌿</span>Nothing here yet — say hi whenever you\'re ready.</div>',
        unsafe_allow_html=True,
    )

for msg in st.session_state.messages:
    role = msg["role"]
    is_error = msg.get("is_error", False)
    bubble_class = "bubble-error" if is_error else f"bubble-{role}"
    tag = "Hmm" if is_error else ("You" if role == "user" else "Assistant")
    with st.chat_message(role):
        st.markdown(
            f"""
            <div class="bubble-tag">{tag}</div>
            <div class="bubble {bubble_class}">{msg["content"]}</div>
            <div class="bubble-time">{msg.get("time", "")}</div>
            """,
            unsafe_allow_html=True,
        )

# --------------------------------------------------------------------------
# Input
# --------------------------------------------------------------------------
prompt = st.chat_input("Ask something...")

if prompt:
    now = datetime.now().strftime("%H:%M:%S")
    st.session_state.messages.append({"role": "user", "content": prompt, "time": now})
    with st.chat_message("user"):
        st.markdown(
            f'<div class="bubble-tag">You</div>'
            f'<div class="bubble bubble-user">{prompt}</div>'
            f'<div class="bubble-time">{now}</div>',
            unsafe_allow_html=True,
        )

    with st.chat_message("assistant"):
        placeholder = st.empty()
        placeholder.markdown(
            '<div class="bubble-tag">Assistant</div>'
            '<div class="bubble bubble-assistant">'
            '<span class="typing-dots"><span></span><span></span><span></span></span></div>',
            unsafe_allow_html=True,
        )
        is_error = False
        try:
            response = requests.post(
                st.session_state.api_url, json={"message": prompt}, timeout=120
            )
            response.raise_for_status()
            reply = response.json().get("reply", "")
            if not reply:
                reply = "(I got an empty response back — want to try rephrasing?)"
            st.session_state.online = True
        except requests.exceptions.ConnectionError:
            reply = "I couldn't reach the server just now. Check the endpoint in the sidebar and make sure it's running."
            is_error = True
            st.session_state.online = False
        except requests.exceptions.Timeout:
            reply = "That took a little too long, so I stopped waiting. Feel free to try again."
            is_error = True
        except Exception as e:
            reply = f"Something went wrong on my end: {e}"
            is_error = True

        st.session_state.last_checked = datetime.now().strftime("%H:%M:%S")
        now2 = datetime.now().strftime("%H:%M:%S")
        bubble_class = "bubble-error" if is_error else "bubble-assistant"
        tag = "Hmm" if is_error else "Assistant"
        placeholder.markdown(
            f'<div class="bubble-tag">{tag}</div>'
            f'<div class="bubble {bubble_class}">{reply}</div>'
            f'<div class="bubble-time">{now2}</div>',
            unsafe_allow_html=True,
        )

    st.session_state.messages.append(
        {"role": "assistant", "content": reply, "time": now2, "is_error": is_error}
    )

status_word = '<span class="ok">connected</span>' if st.session_state.online else '<span class="bad">offline</span>'
st.markdown(
    f'<div class="status-bar-wrap"><div class="status-bar">{st.session_state.api_url} · {status_word} · '
    f'{len(st.session_state.messages)} messages</div></div>',
    unsafe_allow_html=True,
)
