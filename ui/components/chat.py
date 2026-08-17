import streamlit as st
from typing import List, Dict

def render_chat_messages(messages: List[Dict[str, str]]):
    """Render conversation message history list."""
    for msg in messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
