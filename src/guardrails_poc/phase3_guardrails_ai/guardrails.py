from guardrails import Guard
from guardrails.hub import DetectPII, ToxicLanguage, UnusualPrompt, ProvenanceLLM


def create_input_guard() -> Guard:
    """Create a Guard for input validation with multiple validators"""
    guard = Guard(name="input_guard")

    # Prompt injection detection
    guard.use(
        UnusualPrompt(
            on_fail="exception",
        )
    )
    # Content moderation
    guard.use(
        ToxicLanguage(
            threshold=0.5,
            validation_method="sentence",
            on_fail="exception",
        )
    )
    # PII detection with redaction
    guard.use(
        DetectPII(
            pii_entities=["EMAIL_ADDRESS", "PHONE_NUMBER", "US_SSN", "CREDIT_CARD"],
            on_fail="fix",
        )
    )

    return guard


def create_output_guard() -> Guard:
    """Create a Guard for output validation"""
    guard = Guard(name="output_guard")

    # Content moderation
    guard.use(
        ToxicLanguage(
            threshold=0.5,
            validation_method="sentence",
            on_fail="fix",
        )
    )
    # PII redaction
    guard.use(
        DetectPII(
            pii_entities=["EMAIL_ADDRESS", "PHONE_NUMBER", "US_SSN", "CREDIT_CARD"],
            on_fail="fix",
        )
    )

    return guard


def create_hallucination_guard(sources: list[str]) -> Guard:
    """Create a Guard for hallucination detection (requires source documents)"""
    guard = Guard(name="hallucination_guard")

    guard.use(
        ProvenanceLLM(
            sources=sources,
            on_fail="exception",
        )
    )

    return guard
