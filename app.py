
import streamlit as st

from chatbot.ollama_client import get_ai_response
from chatbot.config import SYSTEM_PROMPT
from chatbot.rag import ask_question
import streamlit.components.v1 as components
from chatbot.database import initialize_database
from chatbot.conversation_manager import (
    create_conversation,
    get_conversation,
    list_conversations,
    delete_conversation,
    add_message,
)

st.set_page_config(
    page_title="Local AI Assistant",
    page_icon="🤖"
)
@st.cache_resource
def setup_database():
    initialize_database()

setup_database()
st.title("🤖 Local AI Assistant")


# Select chat mode
mode = st.radio(
    "Choose mode:",
    ["Normal Chat", "Document Q&A"],
    horizontal=True,
    key="chat_mode"
)
mode_changed = st.session_state.get("previous_mode") != mode
st.session_state.previous_mode = mode

if "normal_conversation" not in st.session_state:
    st.session_state.normal_conversation = None

if "document_conversation" not in st.session_state:
    st.session_state.document_conversation = None

if "normal_new_chat_pending" not in st.session_state:
    st.session_state.normal_new_chat_pending = False

if "document_new_chat_pending" not in st.session_state:
    st.session_state.document_new_chat_pending = False

# Conversation sidebar
def open_conversation(conversation_id):
    saved_conversation = get_conversation(conversation_id)

    st.session_state.chat_mode = saved_conversation["mode"]

    if saved_conversation["mode"] == "Normal Chat":
        st.session_state.normal_conversation = saved_conversation
        st.session_state.document_conversation = None
    else:
        st.session_state.document_conversation = saved_conversation
        st.session_state.normal_conversation = None

    st.session_state.normal_new_chat_pending = False
    st.session_state.document_new_chat_pending = False

st.sidebar.title("💬 Conversations")

conversations = list_conversations()

for item in conversations:
    conversation_id = item["id"]

    saved_conversation = get_conversation(conversation_id)

    first_user_message = next(
    (
        message["content"]
        for message in saved_conversation["messages"]
        if message["role"] == "user"
    ),
    "New Chat"
    )

    title = first_user_message.replace("\n", " ").strip()

    if len(title) > 30:
        title = title[:30] + "..."

    st.sidebar.button(
        title,
        key=f"conversation_{conversation_id}",
        use_container_width=True,
        on_click=open_conversation,
        args=(conversation_id,)
    )

# Select active conversation
if mode == "Normal Chat":
    conversation = st.session_state.normal_conversation
else:
    conversation = st.session_state.document_conversation

messages = conversation["messages"] if conversation else []

# New Chat button
if st.button("＋ New Chat"):
    if mode == "Normal Chat":
        st.session_state.normal_conversation = None
        st.session_state.normal_new_chat_pending = True
    else:
        st.session_state.document_conversation = None
        st.session_state.document_new_chat_pending = True

    st.rerun()

# Display conversation
for message in messages:
    if message["role"] == "system":
        continue

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User input
new_chat_pending = (
    st.session_state.normal_new_chat_pending
    if mode == "Normal Chat"
    else st.session_state.document_new_chat_pending
)

if conversation is not None or new_chat_pending:
    if prompt := st.chat_input("Ask me anything..."):
        if conversation is None:
            conversation_id = create_conversation(mode)
            conversation = get_conversation(conversation_id)

            if mode == "Normal Chat":
                st.session_state.normal_conversation = conversation
                st.session_state.normal_new_chat_pending = False
            else:
                st.session_state.document_conversation = conversation
                st.session_state.document_new_chat_pending = False

        messages = conversation["messages"]

        if mode == "Normal Chat":

            add_message(conversation, "user", prompt)

            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):

                response_placeholder = st.empty()
                response_parts = []

                def stream_to_ui(token):
                    response_parts.append(token)

                    response_placeholder.markdown(
                        "".join(response_parts) + "▌"
                    )

            response = get_ai_response(
                messages,
                stream_callback=stream_to_ui
            )

            response_placeholder.markdown(response or "Something went wrong.")

            add_message(conversation, "assistant", response)
            st.rerun()

        else:

            add_message(conversation, "user", prompt)

            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):

                response_placeholder = st.empty()
                response_parts = []

                def stream_to_ui(token):
                    response_parts.append(token)

                    response_placeholder.markdown(
                        "".join(response_parts) + "▌"
                    )

                with st.spinner("Searching your document..."):
                    response = ask_question(
                        prompt,
                        messages,
                        stream_callback=stream_to_ui
                    )

                if response is None:
                    response = "I couldn't find relevant information in the document."

                response_placeholder.markdown(response)

            add_message(conversation, "assistant", response)
            st.rerun()

if mode_changed:
    components.html(
        """
        <script>
            setTimeout(() => {
                const chatInput = window.parent.document.querySelector(
                    '[data-testid="stChatInput"] textarea'
                );

                if (chatInput) {
                    chatInput.focus();
                }
            }, 300);
        </script>
        """,
        height=0,
    )