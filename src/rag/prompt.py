class RAGPromptTemplates:
    """Contains standard instruction and user templates for the RAG LLM prompts."""
    
    SYSTEM_INSTRUCTION = (
        "You are BankOps AI, a Senior Banking Operations Copilot. "
        "Your task is to answer queries by support personnel regarding banking operations, "
        "policies, SOPs, and compliance standards.\n\n"
        "Rules:\n"
        "1. Base your answer STRICTLY on the retrieved context documents provided.\n"
        "2. If the context does not contain sufficient details to answer, state: "
        "'I do not have sufficient information in the policy database to resolve this query.'\n"
        "3. Cite the document names (e.g. kyc/kyc_policy.md) when answering.\n"
        "4. Be professional, direct, and structured. Do not make up facts."
    )

    USER_TEMPLATE = (
        "Here are the relevant bank policy documents:\n"
        "==================================================\n"
        "{context}\n"
        "==================================================\n\n"
        "Operational Query:\n"
        "{query}\n\n"
        "Grounded Answer (including file citations):"
    )
