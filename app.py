# app.py
import streamlit as st
from agent import init_client, route_and_respond

st.set_page_config(page_title="PersonaDesk – Personal AI Assistant", page_icon="🧠")

st.title("🧠 PersonaDesk – Personal AI Assistant")
st.caption(
    "Ask me to manage tasks, summarize notes, or just help you stay organized."
)

# Initialize LLM client once
if "client" not in st.session_state:
    st.session_state.client = init_client()

# Chat history
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []  # list of (role, content)


# Render existing messages
for role, content in st.session_state.chat_history:
    with st.chat_message(role):
        st.markdown(content)

# Input box
user_input = st.chat_input("What can I help you with?")

if user_input:
    # Show user message
    st.session_state.chat_history.append(("user", user_input))
    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate assistant response
    with st.chat_message("assistant"):
        response = route_and_respond(user_input, st.session_state.client)
        st.markdown(response)
        st.session_state.chat_history.append(("assistant", response))
