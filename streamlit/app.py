import streamlit as st
from uuid import uuid4
from langchain_community.llms import Ollama
from langchain_core.prompts import ChatPromptTemplate

# ---------- PAGE CONFIG ----------
st.set_page_config(
    page_title="Gemma 2 Chatbot",
    page_icon="🤖",
    layout="wide"
)

# ---------- CSS STYLING ----------
st.markdown("""
    <style>

    /* Chat bubbles */
    .user-msg {
        background: #006400;
        padding: 12px;
        border-radius: 12px;
        margin: 8px 0;
        width: fit-content;
        max-width: 75%;
    }
    .bot-msg {
        background: #666161;
        padding: 12px;
        border-radius: 12px;
        margin: 8px 0;
        width: fit-content;
        max-width: 75%;
    }

    /* Center chat */
    .main-container {
        max-width: 850px;
        margin: auto;
    }

    /* Sidebar styling */
    .sidebar-title {
        font-size: 20px;
        font-weight: bold;
        margin-bottom: 12px;
    }
    .chat-item {
        padding: 10px;
        border-radius: 8px;
        margin-bottom: 6px;
        cursor: pointer;
        background: #f0f2f6;
    }
    .chat-item:hover {
        background: #dce3ee;
    }
    .new-chat-btn > button {
        width: 100%;
        background: #1e88e5 !important;
        color: white !important;
        font-weight: bold;
    }

    </style>
""", unsafe_allow_html=True)


# ---------- SESSION STATE SETUP ----------
if "conversations" not in st.session_state:
    st.session_state.conversations = {}   # {id: [{"role":..., "content":...}]}

if "current_chat" not in st.session_state:
    st.session_state.current_chat = str(uuid4())  # default first chat
    st.session_state.conversations[st.session_state.current_chat] = []


# ---------- SIDEBAR (ChatGPT Style) ----------
with st.sidebar:
    st.markdown("<div class='sidebar-title'>💬 Conversations</div>", unsafe_allow_html=True)

    # New chat button
    if st.button("➕ New Chat", key="new_chat", help="Start a fresh conversation"):
        new_id = str(uuid4())
        st.session_state.current_chat = new_id
        st.session_state.conversations[new_id] = []
        st.rerun()

    # Show chat history list
    for chat_id in st.session_state.conversations:
        label = st.session_state.conversations[chat_id][0]["content"][:30] + "..." \
                if st.session_state.conversations[chat_id] else "New Chat"

        if st.button(label, key=chat_id):
            st.session_state.current_chat = chat_id
            st.rerun()


# Current chat messages
messages = st.session_state.conversations[st.session_state.current_chat]


# ---------- MAIN CHAT UI ----------
st.title("🤖 Gemma 2 Chatbot (Offline)")

model = Ollama(model="gemma:2b")

chat_container = st.container()
with chat_container:
    st.markdown("<div class='main-container'>", unsafe_allow_html=True)

    # Display the conversation
    for msg in messages:
        if msg["role"] == "user":
            st.markdown(f"<div class='user-msg'><b>You:</b> {msg['content']}</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='bot-msg'><b>Bot:</b> {msg['content']}</div>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)


# ---------- CHAT INPUT ----------
user_input = st.chat_input("Ask anything...")

if user_input:
    # Save user message
    messages.append({"role": "user", "content": user_input})

    # Prepare LLM prompt
    prompt = ChatPromptTemplate.from_template("{question}")
    formatted = prompt.format(question=user_input)

    # Get model response
    response = model.invoke(formatted)

    # Save assistant reply
    messages.append({"role": "assistant", "content": response})

    st.rerun()
