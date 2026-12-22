import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from groq import (
    APIConnectionError,
    APIError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    Groq,
    RateLimitError,
)

load_dotenv(Path(__file__).resolve().with_name(".env"))

DEFAULT_MODEL = "openai/gpt-oss-120b"
SYSTEM_PROMPT = (
    "You are Saro Chatbot, a helpful, friendly assistant. Give clear, accurate, and concise answers. "
    "If you are unsure, say so."
)

st.set_page_config(
    page_title="Saro Chatbot",
    page_icon="⚡",
    layout="centered",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .block-container { max-width: 900px; padding-top: 2rem; padding-bottom: 5rem; }
    [data-testid="stChatMessage"] {
        border: 1px solid rgba(128, 128, 128, 0.18);
        border-radius: 1rem;
        padding: 1rem 1.1rem;
        margin-bottom: 0.8rem;
    }
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
        background: rgba(99, 102, 241, 0.10);
    }
    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
        background: rgba(128, 128, 128, 0.07);
    }
    [data-testid="stChatInput"] textarea { border-radius: 1rem; }
    div.stButton > button { border-radius: 0.8rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = []

if "model" not in st.session_state:
    st.session_state.model = os.getenv("GROQ_MODEL") or DEFAULT_MODEL

if "history_index" not in st.session_state:
    st.session_state.history_index = 0


def get_conversation_turns(messages):
    turns = []
    for index in range(0, len(messages), 2):
        pair = messages[index:index + 2]
        if pair and pair[0]["role"] == "user":
            turns.append(pair)
    return turns


conversation_turns = get_conversation_turns(st.session_state.messages)
if not conversation_turns:
    st.session_state.history_index = 0
elif st.session_state.history_index < 0:
    st.session_state.history_index = 0
elif st.session_state.history_index >= len(conversation_turns):
    st.session_state.history_index = len(conversation_turns) - 1

with st.sidebar:
    st.markdown("## ⚡ Saro Chatbot")
    st.caption("A conversational AI assistant powered by Groq.")
    model = st.text_input(
        "Groq model ID",
        key="model",
        help="Use a model ID available to your Groq account. You can also set GROQ_MODEL in .env.",
    ).strip()
    st.divider()
    st.markdown("**Your conversations stay in this browser session.**")
    st.caption("The API key is read from `.env` and is never shown in the chat.")
    st.divider()
    st.markdown("### Chat history")
    if conversation_turns:
        st.caption(
            f"Turn {st.session_state.history_index + 1} of {len(conversation_turns)}"
        )
        previous_column, next_column = st.columns(2)
        if previous_column.button(
            "← Previous",
            use_container_width=True,
            disabled=st.session_state.history_index == 0,
        ):
            st.session_state.history_index -= 1
            st.rerun()
        if next_column.button(
            "Next →",
            use_container_width=True,
            disabled=st.session_state.history_index >= len(conversation_turns) - 1,
        ):
            st.session_state.history_index += 1
            st.rerun()
    else:
        st.caption("No previous turns yet.")
    if st.button("🗑️  Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.history_index = 0
        st.session_state.pop("pending_prompt", None)
        st.rerun()

st.title("⚡ Saro Chatbot")
st.markdown(
    "Ask a question, explore an idea, or get help with a task. "
    "Your conversation is sent to Groq to generate each reply."
)

if not conversation_turns:
    st.markdown("### Welcome! What would you like to work on?")
    suggestions = [
        "Explain a tricky concept simply",
        "Help me brainstorm project ideas",
        "Improve this piece of writing",
    ]
    suggestion_columns = st.columns(len(suggestions))
    for index, (column, suggestion) in enumerate(zip(suggestion_columns, suggestions)):
        if column.button(suggestion, key=f"suggestion_{index}", use_container_width=True):
            st.session_state.pending_prompt = suggestion
            st.rerun()

if conversation_turns:
    selected_turn_index = min(
        max(st.session_state.history_index, 0),
        len(conversation_turns) - 1,
    )
    st.session_state.history_index = selected_turn_index
    for message in conversation_turns[selected_turn_index]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

prompt = st.chat_input("Message Saro Chatbot...")
if prompt is None:
    prompt = st.session_state.pop("pending_prompt", None)

if prompt and prompt.strip():
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        st.error("GROQ_API_KEY is missing. Add your key to the .env file, then restart the app.")
    elif not model:
        st.error("Enter a Groq model ID in the sidebar.")
    else:
        prompt = prompt.strip()
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    client = Groq(api_key=api_key, timeout=30.0, max_retries=1)
                    completion = client.chat.completions.create(
                        model=model,
                        messages=[
                            {"role": "system", "content": SYSTEM_PROMPT},
                            *st.session_state.messages,
                        ],
                    )
                    response = completion.choices[0].message.content
                    if not response or not response.strip():
                        st.error("Groq returned an empty response. Please try again.")
                    else:
                        st.markdown(response)
                        st.session_state.messages.append(
                            {"role": "assistant", "content": response}
                        )
                        st.session_state.history_index = (
                            len(get_conversation_turns(st.session_state.messages)) - 1
                        )
                except AuthenticationError:
                    st.error("Groq rejected the API key. Check GROQ_API_KEY in your .env file.")
                except RateLimitError:
                    st.warning("Groq rate limit reached. Wait a little, then try again.")
                except APITimeoutError:
                    st.error("Groq took too long to respond. Please try again.")
                except APIConnectionError:
                    st.error("Could not connect to Groq. Check your internet connection and try again.")
                except APIStatusError as error:
                    if error.status_code == 404:
                        st.error(
                            f"Model '{model}' was not found or is unavailable to your Groq account. "
                            "Choose an available model in the sidebar, such as openai/gpt-oss-120b."
                        )
                    else:
                        st.error(
                            f"Groq returned an API error (HTTP {error.status_code}). Please try again."
                        )
                except APIError:
                    st.error("Groq could not complete the request. Please try again.")
