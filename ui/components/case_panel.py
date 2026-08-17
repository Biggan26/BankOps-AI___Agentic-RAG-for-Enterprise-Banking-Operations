import streamlit as st
from typing import Dict, Any

def render_case_details(case: Dict[str, Any]):
    """Render structured Case details panel."""
    if not case or "id" not in case:
        st.info("No case loaded.")
        return
        
    st.subheader(f"Case Summary: {case['id']}")
    st.write(f"**Customer ID:** {case.get('customer_id')}")
    st.write(f"**Title:** {case.get('title')}")
    st.write(f"**Category:** {case.get('category')}")
    st.write(f"**Status:** :orange[{case.get('status')}]")
    st.write(f"**Priority:** :red[{case.get('priority')}]")
    st.write(f"**Assigned Role:** {case.get('assigned_role')}")
    st.write(f"**SLA Deadline:** {case.get('sla_deadline')}")
    st.write(f"**Description:** {case.get('description')}")
