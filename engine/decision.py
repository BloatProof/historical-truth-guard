# engine/decision.py

from engine.override import validate_override


def decide(diffs, override=None):
    if not diffs:
        return {
            "decision": "ALLOW",
            "reason": "No historical changes detected"
        }

    is_valid, message = validate_override(override)

    if is_valid:
        return {
            "decision": "ALLOW",
            "reason": f"Override approved: {message}"
        }

    return {
        "decision": "BLOCK",
        "reason": "Published history would be modified without explicit override"
    }

