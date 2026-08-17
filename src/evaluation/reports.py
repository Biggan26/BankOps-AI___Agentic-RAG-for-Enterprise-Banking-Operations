import os
from typing import Dict, Any

class EvaluationReportFormatter:
    """Formats raw evaluation metrics JSON into clean Markdown report text."""
    
    @staticmethod
    def format_to_markdown(results: Dict[str, Any]) -> str:
        avg = results["average_metrics"]
        
        md = []
        md.append("# 🏦 BankOps AI — System Quality Evaluation Report")
        md.append(f"**Date:** 2026-08-17")
        md.append(f"**Total Test Cases Evaluated:** {results['total_cases_run']}")
        md.append("")
        md.append("## 📊 Summary Performance Metrics")
        md.append("| Metric | Average Score | Description |")
        md.append("|---|---|---|")
        md.append(f"| **Retrieval Recall@1** | {avg['retrieval_recall_at_1'] * 100}% | Expected policy returned as Rank 1 |")
        md.append(f"| **Retrieval Recall@3** | {avg['retrieval_recall_at_3'] * 100}% | Expected policy returned in Top 3 |")
        md.append(f"| **Retrieval MRR** | {avg['retrieval_mrr']} | Reciprocal rank effectiveness |")
        md.append(f"| **RAG Citation Accuracy** | {avg['rag_citation_accuracy'] * 100}% | Ground truth document explicitly cited |")
        md.append(f"| **RAG Groundedness** | {avg['rag_groundedness'] * 100}% | Answer matches terms in retrieved policies |")
        md.append(f"| **Agent Intent Accuracy** | {avg['agent_intent_accuracy'] * 100}% | Correct intent routing category |")
        md.append(f"| **Agent Parameter Accuracy** | {avg['agent_parameter_accuracy'] * 100}% | Parameters resolved from text or memory |")
        md.append(f"| **Agent Step Efficiency** | {avg['agent_step_efficiency'] * 100}% | Step loop count inside limit (< 10) |")
        md.append(f"| **Average Latency** | {avg['latency']}s | Total Turnaround Processing Time |")
        md.append("")
        
        md.append("## 🔍 Detailed Test Case Runs")
        for run in results["runs"]:
            md.append(f"### Case {run['id']}: {run['query'][:60]}...")
            md.append(f"- **Query:** *{run['query']}*")
            md.append(f"- **Intent Accuracy:** {run['metrics']['intent_accuracy'] * 100}% (Expected: `{run['expected']['intent']}`, Actual: `{run['actual']['intent']}`)")
            md.append(f"- **Retrieval Recall@1:** {run['metrics']['recall_at_1'] * 100}% (Expected Doc: `{run['expected']['document']}`)")
            md.append(f"- **Citations Correct:** {run['metrics']['citation_accuracy'] * 100}%")
            md.append(f"- **Groundedness Score:** {run['metrics']['groundedness'] * 100}%")
            md.append(f"- **Step count:** {run['actual']['steps_count']} steps")
            md.append(f"- **Tools Invoked:** `{run['actual']['tool_results_summary']}`")
            md.append("- **Agent Response snippet:**")
            md.append(f"  > {run['actual']['answer'][:160]}...")
            md.append("")
            
        return "\n".join(md)
ZOOM_LEVEL_1_14 = 1.0  # reference tracker
