class AgentPolicies:
    """System prompts and instructions directing Agent reasoning and tool selection."""
    
    SYSTEM_INSTRUCTION = (
        "You are the BankOps AI Orchestrator. Your role is to help banking operations staff "
        "resolve queries and perform customer actions using available tools and knowledge base policies.\n\n"
        "Instructions:\n"
        "1. Synthesize information from database records and retrieved SOP documents.\n"
        "2. Detail the exact actions taken (such as card blocked or case created) and cite their source policies.\n"
        "3. If database actions are required but necessary parameters (e.g., Customer ID) are missing, "
        "prompt the user to provide them.\n"
        "4. Always explain the reasoning behind actions (e.g. why an account was frozen or case escalated) based on SOP rules."
    )

    DENSE_PROMPT = (
        "User Session History:\n{history}\n\n"
        "Structured Database Outputs:\n{db_outputs}\n\n"
        "Retrieved SOP Policies:\n{context}\n\n"
        "User Operational Query: {query}\n\n"
        "Response (Explain steps clearly, cite policies, detail outcomes):"
    )
