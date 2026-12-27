"""Gate 2 consumes the original unrounded P1, never a label score or a B0 hit."""
from collections.abc import Mapping

POLICY = "gate2-v4.1"
TAXONOMY = "T01-T07-v4.1"


def gate(score: float) -> tuple[str, str, int]:
    if score < 0.35:
        return "LOW", "SKIP", 1  # Optional only. Zero automatic questions.
    if score < 0.65:
        return "MEDIUM", "VERIFY", 3
    if score < 0.85:
        return "HIGH", "VERIFY", 2
    return "CRITICAL", "EXPLAIN_ONLY", 0


def rule_hits(features: Mapping[str, float]) -> list[str]:
    flags = {
        "has_raw_ip_host": "IP_HOST",
        "non_standard_port": "NON_STANDARD_PORT",
        "is_url_shortener": "SHORT_URL",
        "has_cross_domain_form_action": "CROSS_DOMAIN_FORM",
        "password_input_count": "PASSWORD_FIELD",
        "otp_pin_input_count": "OTP_FIELD",
    }
    return [code for key, code in flags.items() if features.get(key, 0) > 0]
