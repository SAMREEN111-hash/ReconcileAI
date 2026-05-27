"""
ReconcileAI Agent
-----------------
An AI agent that autonomously reconciles bank vs ERP transactions.
Uses tool-calling to: fetch data → analyze discrepancies → match records → generate audit report.
"""

import anthropic
import json
from datetime import datetime
from typing import Any

client = anthropic.Anthropic()

TOOLS = [
    {
        "name": "fetch_unmatched_transactions",
        "description": "Fetches all unmatched transactions from both BANK and ERP sources for reconciliation.",
        "input_schema": {
            "type": "object",
            "properties": {
                "source": {
                    "type": "string",
                    "enum": ["BANK", "ERP", "ALL"],
                    "description": "Which source to fetch from"
                },
                "limit": {
                    "type": "integer",
                    "description": "Max records to fetch",
                    "default": 100
                }
            },
            "required": ["source"]
        }
    },
    {
        "name": "attempt_match",
        "description": "Attempts to match a BANK transaction with an ERP transaction based on amount, date tolerance, counterparty, and description similarity.",
        "input_schema": {
            "type": "object",
            "properties": {
                "bank_ref": {"type": "string", "description": "Bank transaction reference ID"},
                "erp_ref": {"type": "string", "description": "ERP transaction reference ID"},
                "confidence": {"type": "number", "description": "Match confidence 0-1 based on your analysis"},
                "match_reason": {"type": "string", "description": "Why these transactions match"}
            },
            "required": ["bank_ref", "erp_ref", "confidence", "match_reason"]
        }
    },
    {
        "name": "flag_exception",
        "description": "Flags a transaction as an exception requiring human review — used when amounts differ significantly, dates are far apart, or no match found.",
        "input_schema": {
            "type": "object",
            "properties": {
                "ref_id": {"type": "string", "description": "Transaction reference ID"},
                "reason": {"type": "string", "description": "Why this is flagged as exception"},
                "severity": {"type": "string", "enum": ["LOW", "MEDIUM", "HIGH"], "description": "Exception severity"}
            },
            "required": ["ref_id", "reason", "severity"]
        }
    },
    {
        "name": "generate_reconciliation_report",
        "description": "Generates a final audit-ready reconciliation summary with stats, findings, and recommendations.",
        "input_schema": {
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
    """
    
    bank_count = len(transactions_data.get("bank", []))
    erp_count = len(transactions_data.get("erp", []))
    
    system_prompt = """You are ReconcileAI, an expert financial reconciliation agent for enterprise banking and fintech operations.

Your job is to autonomously reconcile BANK transactions against ERP (internal ledger) transactions.

Reconciliation rules:
1. Exact match: Same amount ±0.01, same counterparty, date within 2 days → MATCHED (confidence ≥ 0.95)
2. Near match: Amount within ±1%, description similar, date within 5 days → MATCHED (confidence 0.85-0.94)
3. Partial: Amount differs > 1% but counterparty matches → PARTIAL (confidence 0.60-0.84)
4. Exception: No reasonable match found, or amount discrepancy > 5% → flag as EXCEPTION

Always:
- First fetch ALL transactions
- Analyze each BANK transaction against ERP records
- Attempt matches where reasonable
- Flag genuine exceptions with clear reasons
- End by generating a comprehensive report

Be precise, audit-ready, and systematic.
"""

    user_message = f"""Please run a full reconciliation for Job ID: {job_id}

We have {bank_count} BANK transactions and {erp_count} ERP transactions to reconcile.

Start by fetching all unmatched transactions, analyze them carefully, match what you can, flag exceptions, then generate the final audit report."""

    messages = [{"role": "user", "content": user_message}]
    
    agent_steps = []
    tool_results_log = []
    final_report = None
    max_iterations = 15
    iteration = 0

    while iteration < max_iterations:
        iteration += 1
        
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4096,
            system=system_prompt,
            tools=TOOLS,
            messages=messages
        )

        # Collect text from this turn
        turn_text = ""
        tool_uses = []
        
        for block in response.content:
            if block.type == "text":
                turn_text += block.text
            elif block.type == "tool_use":
                tool_uses.append(block)

        if turn_text:
            agent_steps.append({"type": "thought", "content": turn_text})

        # If agent is done
        if response.stop_reason == "end_turn":
            break

        # Process tool calls
        if tool_uses:
            # Add assistant message
            messages.append({"role": "assistant", "content": response.content})
            
            tool_results = []
            for tool_use in tool_uses:
                result = execute_tool(tool_use.name, tool_use.input, transactions_data)
                tool_results_log.append({
                    "tool": tool_use.name,
                    "input": tool_use.input,
                    "output": result
                })
                
                agent_steps.append({
                    "type": "tool_call",
                    "tool": tool_use.name,
                    "input": tool_use.input,
                    "result": result
                })
                
                if tool_use.name == "generate_reconciliation_report":
                    final_report = result
                
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tool_use.id,
                    "content": json.dumps(result)
                })
            
            messages.append({"role": "user", "content": tool_results})
        else:
            break

    # Extract summary from agent steps
    summary_parts = [s["content"] for s in agent_steps if s["type"] == "thought"]
    agent_summary = " ".join(summary_parts[-2:]) if summary_parts else "Reconciliation completed."

    return {
        "job_id": job_id,
        "agent_steps": agent_steps,
        "tool_results": tool_results_log,
        "final_report": final_report,
        "agent_summary": agent_summary[:2000],
        "iterations": iteration
    }
