from typing import Literal

from langgraph.graph import StateGraph, START, END

from guardrails_poc.core.state import FullPipelineState, GuardrailResult
from guardrails_poc.core.models import get_llm
from guardrails_poc.phase1_native.guardrails import (
    check_content_moderation,
    check_pii,
    check_prompt_injection,
)


def input_guardrail_node(state: FullPipelineState) -> dict:
    """Combined input guardrails: content -> injection -> pii"""
    user_input = state["user_input"]

    # Check content moderation
    result = check_content_moderation(user_input)
    if not result["passed"]:
        return {"input_guardrail_result": result, "status": "input_blocked"}

    # Check prompt injection
    result = check_prompt_injection(user_input)
    if not result["passed"]:
        return {"input_guardrail_result": result, "status": "input_blocked"}

    # Check PII (allows sanitization)
    result = check_pii(user_input)
    if not result["passed"]:
        # PII found - use sanitized version
        return {
            "input_guardrail_result": result,
            "validated_input": result["sanitized_content"],
            "status": "pending",
        }

    # All checks passed
    return {
        "input_guardrail_result": GuardrailResult(
            passed=True, violation_type=None, details=None, sanitized_content=None
        ),
        "validated_input": user_input,
        "status": "pending",
    }


def should_continue_after_input(state: FullPipelineState) -> Literal["process", "reject"]:
    """Route based on input guardrail result"""
    if state.get("status") == "input_blocked":
        return "reject"
    return "process"


def main_processing_node(state: FullPipelineState) -> dict:
    """Main LLM processing"""
    llm = get_llm()
    validated_input = state.get("validated_input", state["user_input"])
    response = llm.invoke(validated_input)
    return {"llm_response": response.content}


def output_guardrail_node(state: FullPipelineState) -> dict:
    """Output guardrails: content -> pii"""
    llm_response = state["llm_response"]

    # Check content moderation on output
    result = check_content_moderation(llm_response)
    if not result["passed"]:
        return {
            "output_guardrail_result": result,
            "final_response": "I cannot provide that response due to content policy.",
            "status": "output_blocked",
        }

    # Check PII in output (redact if found)
    result = check_pii(llm_response)
    if not result["passed"]:
        return {
            "output_guardrail_result": result,
            "final_response": result["sanitized_content"],
            "status": "completed",
        }

    # All output checks passed
    return {
        "output_guardrail_result": GuardrailResult(
            passed=True, violation_type=None, details=None, sanitized_content=None
        ),
        "final_response": llm_response,
        "status": "completed",
    }


def rejection_response_node(state: FullPipelineState) -> dict:
    """Generate rejection response for blocked inputs"""
    result = state.get("input_guardrail_result", {})
    violation = result.get("violation_type", "policy")
    return {
        "final_response": f"I cannot process this request due to {violation} violation.",
        "status": "input_blocked",
    }


def build_phase1_graph():
    """Build the Phase 1 native guardrails graph"""
    builder = StateGraph(FullPipelineState)

    # Add nodes with descriptive names for LangGraph Studio
    builder.add_node("regex_input_guardrails", input_guardrail_node)
    builder.add_node("llm_chat_response", main_processing_node)
    builder.add_node("regex_output_guardrails", output_guardrail_node)
    builder.add_node("blocked_response", rejection_response_node)

    # Add edges
    builder.add_edge(START, "regex_input_guardrails")
    builder.add_conditional_edges(
        "regex_input_guardrails",
        should_continue_after_input,
        {"process": "llm_chat_response", "reject": "blocked_response"},
    )
    builder.add_edge("llm_chat_response", "regex_output_guardrails")
    builder.add_edge("regex_output_guardrails", END)
    builder.add_edge("blocked_response", END)

    return builder.compile()
