# BankOps AI — Project Mapping

## 1. Decision Gate

| **Decision**     | **Choice**         | **Reason**                                                                                                                                                                           |
| ---------------- | ------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Prompting**    | YES                | Defines the banking operations assistant persona, response rules, grounding boundaries, tool-use behavior, and safety constraints.                                                   |
| **RAG**          | YES                | Banking policies, SOPs, compliance documents, and operational guidelines require external knowledge retrieval rather than relying only on model parameters.                          |
| **Agentic AI**   | YES — Single Agent | A single agent can route between knowledge retrieval, structured data lookup, memory, and controlled banking tools without the complexity of multi-agent coordination.               |
| **MCP**          | NO — V1            | The application has a small, controlled set of internal tools. Direct application-level tool execution is simpler and more appropriate for the current scope.                        |
| **Fine-Tuning**  | NO — V1            | Prompting + RAG + tool use are sufficient for the current business workflows. Fine-tuning can be considered later if domain-specific behavior or classification quality requires it. |
| **Distillation** | NO — V1            | The initial system does not require a custom student model or large-scale inference optimization.                                                                                    |
| **LLMOps**       | YES — Lightweight  | Structured logging, evaluation, configuration, guardrails, latency tracking, and error monitoring are required for a reliable Applied AI system.                                     |

---

## 2. RAG

| **Decision**         | **Choice**                                | **Reason**                                                                                                                                             |
| -------------------- | ----------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Knowledge Source** | Banking Policies + SOPs + Compliance Docs | Provides the authoritative knowledge required for KYC, cards, transactions, fraud, complaints, and other operational workflows.                        |
| **Document Formats** | PDF / DOCX / TXT / MD / JSON / CSV        | Supports realistic enterprise knowledge sources and structured reference data.                                                                         |
| **Chunking**         | Structure-Aware + Recursive               | Preserves policy sections, procedures, headings, and related instructions while controlling chunk size.                                                |
| **Embeddings**       | Configurable Local Embedding Model        | Keeps retrieval configurable and CPU-friendly without hardwiring the application to one provider.                                                      |
| **Vector DB**        | Qdrant                                    | Provides local, fast, metadata-aware vector storage suitable for the project's scale.                                                                  |
| **Indexing**         | Qdrant HNSW                               | Provides efficient approximate nearest-neighbor vector search for the knowledge base.                                                                  |
| **Retrieval**        | Hybrid Dense + Sparse                     | Dense retrieval handles semantic questions while sparse retrieval improves exact matching of transaction IDs, case IDs, policy names, and error codes. |
| **Reranking**        | YES                                       | Improves relevance ordering when multiple policy/SOP chunks are retrieved for the same banking issue.                                                  |
| **Generation**       | LLM + Grounded Context                    | Generates responses using retrieved evidence and instructs the model to avoid unsupported banking policy claims.                                       |
| **Citations**        | YES                                       | Retrieved documents are exposed as sources so users can trace the knowledge behind the response.                                                       |

---

## 3. Agentic AI

| **Decision**        | **Choice**                          | **Reason**                                                                                                                               |
| ------------------- | ----------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| **Architecture**    | Single Agent                        | One orchestration agent is sufficient for the current banking workflows and avoids unnecessary multi-agent complexity.                   |
| **Model**           | Configurable LLM Provider           | Keeps the application independent from a single model/vendor and allows provider changes through configuration.                          |
| **Planning**        | Bounded Tool-Oriented Loop          | The agent can decide whether to retrieve knowledge, access structured data, call a tool, or finish while preventing unbounded execution. |
| **Tools**           | Banking Operations Tools            | Tools provide controlled access to customer, account, card, transaction, payment, KYC, fraud, and case operations.                       |
| **Tool Risk**       | Read / Write / Sensitive            | Read-only tools can execute directly; write and sensitive operations require validation, authorization, and audit logging.               |
| **Memory**          | Session-Level + Operational Context | Supports follow-up questions and relevant previous case/context information without storing unnecessary raw conversation history.        |
| **Business Rules**  | Deterministic Application Logic     | Banking rules such as SLA, escalation, priority, and authorization should not depend entirely on LLM reasoning.                          |
| **Database Access** | Indirect                            | The agent never directly modifies PostgreSQL; all operations go through tools, services, validation, and repositories.                   |
| **MCP**             | NO — V1                             | The initial tool set is internal and small enough that direct application-level tool execution is simpler.                               |

---

## 4. Database & Operational Tools

| **Decision**             | **Choice**                     | **Reason**                                                                     |
| ------------------------ | ------------------------------ | ------------------------------------------------------------------------------ |
| **Operational Database** | PostgreSQL                     | Stores structured synthetic banking data and transactional state.              |
| **ORM**                  | SQLAlchemy                     | Provides maintainable database models and repository access.                   |
| **Migrations**           | Alembic                        | Keeps schema changes versioned and reproducible.                               |
| **Data**                 | Synthetic                      | Prevents the use of real customer or financial information.                    |
| **Tool Layer**           | Dedicated Banking Tools        | Keeps agent reasoning separate from deterministic application operations.      |
| **Authorization**        | Role-Based + Action Validation | Prevents unauthorized or unsafe tool execution.                                |
| **Audit Trail**          | YES                            | Important operational actions must be traceable, especially sensitive actions. |

---

## 5. Evaluation

| **Decision**             | **Choice**                                        | **Reason**                                                                                      |
| ------------------------ | ------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| **Retrieval Evaluation** | Recall@K, Precision@K, MRR                        | Measures whether relevant banking documents are being retrieved effectively.                    |
| **RAG Evaluation**       | Faithfulness, Context Relevance, Answer Relevance | Measures whether responses are grounded in retrieved evidence and relevant to the user request. |
| **Citation Evaluation**  | Source/Citation Correctness                       | Verifies whether returned sources actually support the generated response.                      |
| **Agent Evaluation**     | Tool Selection, Task Completion, Step Efficiency  | Measures whether the agent chooses and uses tools correctly.                                    |
| **Business Evaluation**  | Resolution, Escalation, Priority, Policy Routing  | Measures whether the system makes the expected operational decision.                            |
| **Dataset**              | Golden Evaluation Dataset                         | Provides repeatable test cases for regression and quality measurement.                          |

---

## 6. LLMOps

| **Decision**          | **Choice**                                              | **Reason**                                                                              |
| --------------------- | ------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| **Serving**           | Configurable LLM API                                    | Allows the model/provider to be changed without rewriting the core application.         |
| **Deployment**        | Docker + Docker Compose                                 | Provides reproducible local infrastructure for the application, PostgreSQL, and Qdrant. |
| **Configuration**     | Pydantic Settings + `.env`                              | Keeps secrets and runtime configuration outside source code.                            |
| **Logging**           | Structured JSON Logging                                 | Captures requests, tool calls, errors, and runtime events in a machine-readable format. |
| **Metrics**           | Latency + Error + AI Metrics                            | Tracks API latency, retrieval latency, LLM latency, tool execution, and failures.       |
| **Tracing**           | Lightweight Request/Agent Tracing                       | Helps understand how a request moved through API → Agent → RAG/Tools → Response.        |
| **Guardrails**        | Input Validation + Tool Authorization + Grounding Rules | Reduces unsafe tool usage, invalid inputs, and unsupported answers.                     |
| **Evaluation**        | Automated Golden Dataset                                | Enables repeatable quality checks instead of relying only on manual testing.            |
| **Cost Optimization** | Configurable Models + Bounded Retrieval/Agent Steps     | Controls inference cost and prevents unnecessary model/tool calls.                      |

---

## 7. Core Business Workflows

| **Workflow**                   | **Primary Components**                               |
| ------------------------------ | ---------------------------------------------------- |
| **KYC Issue**                  | RAG + KYC Tool + Customer Data + Business Rules      |
| **Failed/Pending Transaction** | Transaction Tool + RAG + Business Rules + Case Tool  |
| **Lost/Blocked Card**          | Card Tool + RAG + Authorization + Audit              |
| **Complaint Escalation**       | Case Tool + SLA Rules + Memory                       |
| **Fraud Alert**                | Fraud Tool + Fraud RAG + Severity Rules + Escalation |

Additional domains supported by the architecture include:

```text
Account Operations
Payments
Digital Banking
Loans
Branch Operations
Compliance
```

---

## 8. What We Deliberately Did NOT Build

1. **Multi-Agent Architecture** — A single agent is sufficient for the current workflow scope; multiple agents would add coordination overhead without a clear business benefit.

2. **MCP in V1** — The tool ecosystem is internal and small, so direct application-level tool calling is simpler.

3. **Fine-Tuning** — No clear evidence yet that fine-tuning is required beyond prompting, RAG, tool calling, and deterministic business logic.

4. **Distillation** — There is no current requirement to train a smaller custom student model.

5. **Real Banking Integration** — The system uses synthetic data and mock operational services for safety and reproducibility.

6. **Unnecessary Cloud Infrastructure** — Local Docker-based PostgreSQL and Qdrant are sufficient for the initial development and evaluation environment.

7. **Unbounded Agent Loops** — Agent execution is intentionally limited to prevent runaway tool calls and unnecessary inference cost.
