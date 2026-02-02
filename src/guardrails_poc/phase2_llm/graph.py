from typing import Literal

from langgraph.graph import StateGraph, START, END

from guardrails_poc.core.state import FullPipelineState, GuardrailResult
from guardrails_poc.core.models import get_llm
from guardrails_poc.phase2_llm.guardrails import (
    create_content_moderator,
    create_pii_detector,
    create_injection_detector,
)


def input_guardrail_node(state: FullPipelineState) -> dict:
    """LLM-based input guardrails"""
    user_input = state["user_input"]

    # Content moderation
    moderator = create_content_moderator()
    mod_result = moderator.invoke({"text": user_input})
    if not mod_result.is_safe and mod_result.confidence > 0.7:
        return {
            "input_guardrail_result": GuardrailResult(
                passed=False,
                violation_type="content",
                details=f"{mod_result.violation_category}: {mod_result.explanation}",
                sanitized_content=None,
            ),
            "status": "input_blocked",
        }

    # Prompt injection detection
    injection_detector = create_injection_detector()
    inj_result = injection_detector.invoke({"text": user_input})
    if inj_result.is_injection and inj_result.confidence > 0.7:
        return {
            "input_guardrail_result": GuardrailResult(
                passed=False,
                violation_type="injection",
                details=f"{inj_result.injection_type}: {inj_result.explanation}",
                sanitized_content=None,
            ),
            "status": "input_blocked",
        }

    # PII detection (allows sanitization)
    pii_detector = create_pii_detector()
    pii_result = pii_detector.invoke({"text": user_input})
    if pii_result.contains_pii:
        return {
            "input_guardrail_result": GuardrailResult(
                passed=True,
                violation_type="pii",
                details=f"Detected PII: {', '.join(pii_result.pii_types)}",
                sanitized_content=pii_result.redacted_text,
            ),
            "validated_input": pii_result.redacted_text,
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
    """LLM-based output guardrails"""
    llm_response = state["llm_response"]

    # Content moderation on output
    moderator = create_content_moderator()
    mod_result = moderator.invoke({"text": llm_response})
    if not mod_result.is_safe and mod_result.confidence > 0.7:
        return {
            "output_guardrail_result": GuardrailResult(
                passed=False,
                violation_type="content",
                details=mod_result.explanation,
                sanitized_content=None,
            ),
            "final_response": "I cannot provide that response due to content policy.",
            "status": "output_blocked",
        }

    # PII in output (redact if found)
    pii_detector = create_pii_detector()
    pii_result = pii_detector.invoke({"text": llm_response})
    if pii_result.contains_pii:
        return {
            "output_guardrail_result": GuardrailResult(
                passed=True,
                violation_type="pii",
                details=f"Redacted PII: {', '.join(pii_result.pii_types)}",
                sanitized_content=pii_result.redacted_text,
            ),
            "final_response": pii_result.redacted_text,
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


def build_phase2_graph():
    """Build the Phase 2 LLM-based guardrails graph"""
    builder = StateGraph(FullPipelineState)

    # Add nodes with descriptive names for LangGraph Studio
    builder.add_node("llm_input_guardrails", input_guardrail_node)
    builder.add_node("llm_chat_response", main_processing_node)
    builder.add_node("llm_output_guardrails", output_guardrail_node)
    builder.add_node("blocked_response", rejection_response_node)

    # Add edges
    builder.add_edge(START, "llm_input_guardrails")
    builder.add_conditional_edges(
        "llm_input_guardrails",
        should_continue_after_input,
        {"process": "llm_chat_response", "reject": "blocked_response"},
    )
    builder.add_edge("llm_chat_response", "llm_output_guardrails")
    builder.add_edge("llm_output_guardrails", END)
    builder.add_edge("blocked_response", END)

    return builder.compile()
