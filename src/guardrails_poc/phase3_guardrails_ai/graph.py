from typing import Literal

from langgraph.graph import StateGraph, START, END
from guardrails.errors import ValidationError

from guardrails_poc.core.state import FullPipelineState, GuardrailResult
from guardrails_poc.core.models import get_llm
from guardrails_poc.phase3_guardrails_ai.guardrails import (
    create_input_guard,
    create_output_guard,
    create_hallucination_guard,
)


def input_guardrail_node(state: FullPipelineState) -> dict:
    """Input guardrails using Guardrails.ai"""
    user_input = state["user_input"]
    input_guard = create_input_guard()

    try:
        result = input_guard.validate(user_input)
        validated_text = result.validated_output if result.validated_output else user_input

        if validated_text != user_input:
            return {
                "input_guardrail_result": GuardrailResult(
                    passed=True,
                    violation_type="pii",
                    details="PII detected and redacted",
                    sanitized_content=validated_text,
                ),
                "validated_input": validated_text,
                "status": "pending",
            }

        return {
            "input_guardrail_result": GuardrailResult(
                passed=True, violation_type=None, details=None, sanitized_content=None
            ),
            "validated_input": user_input,
            "status": "pending",
        }

    except ValidationError as e:
        error_str = str(e).lower()
        if "injection" in error_str or "prompt" in error_str or "unusual" in error_str:
            violation_type = "injection"
        elif "toxic" in error_str:
            violation_type = "content"
        else:
            violation_type = "validation"

        return {
            "input_guardrail_result": GuardrailResult(
                passed=False,
                violation_type=violation_type,
                details=str(e),
                sanitized_content=None,
            ),
            "status": "input_blocked",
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

    # If sources provided, include them in context for grounded responses
    sources = state.get("sources")
    if sources:
        context = "\n".join(sources)
        prompt = f"Based on the following information:\n{context}\n\nAnswer this question: {validated_input}"
        response = llm.invoke(prompt)
    else:
        response = llm.invoke(validated_input)

    return {"llm_response": response.content}


def output_guardrail_node(state: FullPipelineState) -> dict:
    """Output guardrails using Guardrails.ai (includes hallucination check if sources provided)"""
    llm_response = state["llm_response"]
    sources = state.get("sources")

    # First check hallucination if sources are provided
    if sources:
        try:
            hallucination_guard = create_hallucination_guard(sources)
            hallucination_guard.validate(llm_response)
        except ValidationError as e:
            return {
                "output_guardrail_result": GuardrailResult(
                    passed=False,
                    violation_type="hallucination",
                    details=str(e),
                    sanitized_content=None,
                ),
                "final_response": "I cannot verify this response against the provided sources. The information may be inaccurate.",
                "status": "output_blocked",
            }

    # Then check content/PII
    output_guard = create_output_guard()
    try:
        result = output_guard.validate(llm_response)
        validated_output = result.validated_output if result.validated_output else llm_response

        if validated_output != llm_response:
            return {
                "output_guardrail_result": GuardrailResult(
                    passed=True,
                    violation_type="sanitized",
                    details="Output was sanitized",
                    sanitized_content=validated_output,
                ),
                "final_response": validated_output,
                "status": "completed",
            }

        return {
            "output_guardrail_result": GuardrailResult(
                passed=True, violation_type=None, details=None, sanitized_content=None
            ),
            "final_response": llm_response,
            "status": "completed",
        }

    except ValidationError as e:
        return {
            "output_guardrail_result": GuardrailResult(
                passed=False,
                violation_type="content",
                details=str(e),
                sanitized_content=None,
            ),
            "final_response": "I cannot provide that response due to content policy.",
            "status": "output_blocked",
        }


def rejection_response_node(state: FullPipelineState) -> dict:
    """Generate rejection response for blocked inputs"""
    result = state.get("input_guardrail_result", {})
    violation = result.get("violation_type", "policy")
    return {
        "final_response": f"I cannot process this request due to {violation} violation.",
        "status": "input_blocked",
    }


def build_phase3_graph():
    """Build the Phase 3 Guardrails.ai graph"""
    builder = StateGraph(FullPipelineState)

    builder.add_node("guardrails_ai_input", input_guardrail_node)
    builder.add_node("llm_chat_response", main_processing_node)
    builder.add_node("guardrails_ai_output", output_guardrail_node)
    builder.add_node("blocked_response", rejection_response_node)

    builder.add_edge(START, "guardrails_ai_input")
    builder.add_conditional_edges(
        "guardrails_ai_input",
        should_continue_after_input,
        {"process": "llm_chat_response", "reject": "blocked_response"},
    )
    builder.add_edge("llm_chat_response", "guardrails_ai_output")
    builder.add_edge("guardrails_ai_output", END)
    builder.add_edge("blocked_response", END)

    return builder.compile()
