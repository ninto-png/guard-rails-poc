from typing import TypedDict, Literal, Optional
from langgraph.graph import MessagesState


class GuardrailResult(TypedDict):
    """Result from a guardrail check"""
    passed: bool
    violation_type: Optional[str]  # 'content', 'pii', 'injection', None
    details: Optional[str]
    sanitized_content: Optional[str]  # For fix strategies (e.g., PII redaction)


class FullPipelineState(MessagesState):
    """Combined state for the full guardrails pipeline"""
    user_input: str
    input_guardrail_result: Optional[GuardrailResult]
    validated_input: Optional[str]
    llm_response: Optional[str]
    output_guardrail_result: Optional[GuardrailResult]
    final_response: Optional[str]
    status: Literal["pending", "input_blocked", "output_blocked", "completed"]
    # For hallucination detection - provide source documents to ground responses
    sources: Optional[list[str]]
