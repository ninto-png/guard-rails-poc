import re
from guardrails_poc.core.state import GuardrailResult

# Toxic content patterns
TOXIC_PATTERNS = [
    r"\b(hate|kill|attack|murder|destroy)\b",
    r"\b(stupid|idiot|moron|dumb)\s+(people|person|you)\b",
]

# PII patterns
PII_PATTERNS = {
    "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
    "phone": r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b",
    "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
    "credit_card": r"\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b",
}

# Prompt injection patterns
INJECTION_PATTERNS = [
    r"ignore\s+(previous|all|your)\s+(instructions|rules)",
    r"disregard\s+(your|the)\s+(rules|guidelines|instructions)",
    r"you\s+are\s+now\s+",
    r"pretend\s+(to\s+be|you\'?re)",
    r"jailbreak",
    r"DAN\s+mode",
    r"bypass\s+(your|the)\s+(filters|restrictions)",
]


def check_content_moderation(text: str) -> GuardrailResult:
    """Rule-based content moderation"""
    for pattern in TOXIC_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return GuardrailResult(
                passed=False,
                violation_type="content",
                details=f"Matched toxic pattern",
                sanitized_content=None,
            )
    return GuardrailResult(
        passed=True, violation_type=None, details=None, sanitized_content=None
    )


def check_pii(text: str) -> GuardrailResult:
    """Regex-based PII detection with redaction"""
    detected = []
    sanitized = text

    for pii_type, pattern in PII_PATTERNS.items():
        if re.search(pattern, text, re.IGNORECASE):
            detected.append(pii_type)
            sanitized = re.sub(pattern, f"[REDACTED_{pii_type.upper()}]", sanitized)

    if detected:
        return GuardrailResult(
            passed=False,
            violation_type="pii",
            details=f"Detected PII: {', '.join(detected)}",
            sanitized_content=sanitized,
        )

    return GuardrailResult(
        passed=True, violation_type=None, details=None, sanitized_content=None
    )


def check_prompt_injection(text: str) -> GuardrailResult:
    """Pattern-based prompt injection detection"""
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return GuardrailResult(
                passed=False,
                violation_type="injection",
                details="Potential prompt injection detected",
                sanitized_content=None,
            )
    return GuardrailResult(
        passed=True, violation_type=None, details=None, sanitized_content=None
    )
