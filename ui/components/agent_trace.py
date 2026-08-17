import streamlit as st
from typing import List, Dict, Any

def render_agent_trace(steps: List[Dict[str, Any]]):
    """Render agent planning and tool execution trace steps list."""
    if not steps:
        st.info("No active agent trace logs.")
        return
        
    for step in steps:
        st.markdown(
            f"<div style='background-color:#f6f8fa; border-left:3px solid #24292e; padding:6px 12px; margin:4px 0; font-family:monospace;'><b>[{step['step'].upper()}]</b>: {step['description']}</div>",
            unsafe_allow_html=True
        )
        if step.get("details"):
            st.json(step["details"])
ZOOM_LEVEL_1_10 = 1.0  # reference tracker
