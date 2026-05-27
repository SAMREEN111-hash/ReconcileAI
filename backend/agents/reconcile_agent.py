"""
ReconcileAI Agent
-----------------
An AI agent that autonomously reconciles bank vs ERP transactions.
Uses tool-calling to: fetch data → analyze discrepancies → match records → generate audit report.
Powered by OpenRouter (free tier) — no paid API key needed.
"""

import httpx
import json
import os
from datetime import datetime
from typing import Any

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
# Free models on OpenRouter that support tool calling:
# "mistralai/mistral-7b-instruct:free"  — fast, free
# "meta-llama/llama-3.1-8b-instruct:free" — good reasoning
# "google/gemma-3-27b-it:free" — strong tool use
MODEL = "mistralai/mistral-7b-instruct:free"


def call_openrouter(messages: list, tools: list) -> dict:
    """Call OpenRouter API synchronously."""
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/SAMREEN111-hash/ReconcileAI",
        "X-Title": "ReconcileAI"
    }
    payload = {
        "model": MODEL,
        "messages": messages,
        "tools": tools,
        "tool_choice": "auto",
        "max_tokens": 2048,
        "temperature": 0.1
    }
    with httpx.Client(timeout=60) as client:
        response = client.post(OPENROUTER_URL, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "fetch_unmatched_transactions",
            "description": "Fetches all unmatched transactions from both BANK and ERP sources for reconciliation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "source": {
                        "type": "string",
                        "enum": ["BANK", "ERP", "ALL"],
                        "description": "Which source to fetch from"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Max records to fetch"
                    }
                },
                "required": ["source"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "attempt_match",
            "description": "Attempts to match a BANK transaction with an ERP transaction based on amount, date tolerance, counterparty, and description similarity.",
            "parameters": {
                "type": "object",
                "properties": {
                    "bank_ref": {"type": "string", "description": "Bank transaction reference ID"},
                    "erp_ref": {"type": "string", "description": "ERP transaction reference ID"},
                    "confidence": {"type": "number", "description": "Match confidence 0-1 based on your analysis"},
                    "match_reason": {"type": "string", "description": "Why these transactions match"}
                },
                "required": ["bank_ref", "erp_ref", "confidence", "match_reason"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "flag_exception",
            "description": "Flags a transaction as an exception requiring human review — used when amounts differ significantly, dates are far apart, or no match found.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ref_id": {"type": "string", "description": "Transaction reference ID"},
                    "reason": {"type": "string", "description": "Why this is flagged as exception"},
                    "severity": {"type": "string", "enum": ["LOW", "MEDIUM", "HIGH"], "description": "Exception severity"}
                },
                "required": ["ref_id", "reason", "severity"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "generate_reconciliation_report",
            "description": "Generates a final audit-ready reconciliation summary with stats, findings, and recommendations.",
            "parameters": {
                "type": "object",
                "properties": {
                    "matched_count": {"type": "integer"},
                    "unmatched_count": {"type": "integer"},
                    "exception_count": {"type": "integer"},
                    "total_amount_reconciled": {"type": "number"},
                    "key_findings": {"type": "array", "items": {"type": "string"}},
                    "recommendations": {"type": "array", "items": {"type": "string"}}
                },
                "required": ["matched_count", "unmatched_count", "exception_count", "total_amount_reconciled", "key_findings", "recommendations"]
            }
        }
    }
]


def execute_tool(tool_name: str, tool_input: dict, transactions_data: dict) -> Any:
    """Simulate tool execution with real data from our DB snapshot."""
    
    if tool_name == "fetch_unmatched_transactions":
        source = tool_input.get("source", "ALL")
        limit = tool_input.get("limit", 100)
        
        if source == "ALL":
            result = transactions_data.get("bank", []) + transactions_data.get("erp", [])
        else:
            result = transactions_data.get(source.lower(), [])
        
        return {"transactions": result[:limit], "count": len(result[:limit])}
    
    elif tool_name == "attempt_match":
        bank_ref = tool_input["bank_ref"]
        erp_ref = tool_input["erp_ref"]
        confidence = tool_input["confidence"]
        reason = tool_input["match_reason"]
        
        status = "MATCHED" if confidence >= 0.85 else "PARTIAL"
        
        return {
            "success": True,
            "bank_ref": bank_ref,
            "erp_ref": erp_ref,
            "status": status,
            "confidence": confidence,
            "reason": reason
        }
    
    elif tool_name == "flag_exception":
        return {
            "success": True,
            "ref_id": tool_input["ref_id"],
            "flagged": True,
            "severity": tool_input["severity"],
            "reason": tool_input["reason"]
        }
    
    elif tool_name == "generate_reconciliation_report":
        return {
            "report_id": f"RPT-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
            "generated_at": datetime.utcnow().isoformat(),
            **tool_input
        }
    
    return {"error": "Unknown tool"}


async def run_reconciliation_agent(transactions_data: dict, job_id: str) -> dict:
    """
    The main agentic loop.
    The agent autonomously decides which tools to call and in what order.
    Uses OpenRouter free tier — no paid API needed.
    """

    bank_count = len(transactions_data.get("bank", []))
    erp_count = len(transactions_data.get("erp", []))

    system_prompt = """You are ReconcileAI, an expert financial reconciliation agent for enterprise banking and fintech.

Your job: autonomously reconcile BANK transactions against ERP (internal ledger) transactions using the tools provided.

Reconciliation rules:
1. Exact match: Same amount ±0.01, same counterparty, date within 2 days → confidence ≥ 0.95
2. Near match: Amount within ±1%, date within 5 days → confidence 0.85-0.94
3. Partial: Amount differs >1% but counterparty matches → confidence 0.60-0.84
4. Exception: No match or amount discrepancy >5% → flag_exception

Steps you MUST follow:
1. Call fetch_unmatched_transactions with source="ALL"
2. For each BANK transaction, find the best ERP match and call attempt_match
3. For any transaction with no good match, call flag_exception
4. Finally call generate_reconciliation_report with totals and findings

Be systematic and process every transaction."""

    user_message = f"""Run full reconciliation for Job ID: {job_id}

{bank_count} BANK transactions and {erp_count} ERP transactions need reconciling.

Start now: fetch all transactions, match them, flag exceptions, generate report."""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message}
    ]

    agent_steps = []
    tool_results_log = []
    final_report = None
    max_iterations = 20
    iteration = 0

    while iteration < max_iterations:
        iteration += 1

        try:
            response = call_openrouter(messages, TOOLS)
        except Exception as e:
            agent_steps.append({"type": "thought", "content": f"API error: {str(e)}"})
            break

        choice = response.get("choices", [{}])[0]
        message = choice.get("message", {})
        finish_reason = choice.get("finish_reason", "stop")

        content = message.get("content") or ""
        tool_calls = message.get("tool_calls") or []

        if content:
            agent_steps.append({"type": "thought", "content": content})

        # Done
        if finish_reason == "stop" and not tool_calls:
            break

        # Process tool calls
        if tool_calls:
            # Add assistant turn to history
            messages.append({"role": "assistant", "content": content, "tool_calls": tool_calls})

            for tc in tool_calls:
                fn_name = tc["function"]["name"]
                try:
                    fn_input = json.loads(tc["function"]["arguments"])
                except Exception:
                    fn_input = {}

                result = execute_tool(fn_name, fn_input, transactions_data)

                tool_results_log.append({
                    "tool": fn_name,
                    "input": fn_input,
                    "output": result
                })

                agent_steps.append({
                    "type": "tool_call",
                    "tool": fn_name,
                    "input": fn_input,
                    "result": result
                })

                if fn_name == "generate_reconciliation_report":
                    final_report = result

                # Feed result back
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc["id"],
                    "content": json.dumps(result)
                })
        else:
            break

    summary_parts = [s["content"] for s in agent_steps if s["type"] == "thought" and s["content"]]
    agent_summary = " ".join(summary_parts[-2:]) if summary_parts else "Reconciliation completed."

    return {
        "job_id": job_id,
        "agent_steps": agent_steps,
        "tool_results": tool_results_log,
        "final_report": final_report,
        "agent_summary": agent_summary[:2000],
        "iterations": iteration
    }
