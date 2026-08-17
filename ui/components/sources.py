import streamlit as st
from typing import List, Dict

def render_policy_sources(citations: List[Dict[str, str]]):
    """Render policy citations block in expanders."""
    if not citations:
        st.info("No policy sources cited in the last turn.")
        return
        
    for idx, cit in enumerate(citations):
        with st.expander(f"Reference [{idx+1}]: {cit.get('title')}"):
            st.markdown(f"**Source File:** `{cit.get('source')}`")
            st.markdown(f"<div style='background-color:#f1f8ff; border-left:5px solid #0366d6; padding:10px;'>{cit.get('snippet')}</div>", unsafe_allow_html=True)
