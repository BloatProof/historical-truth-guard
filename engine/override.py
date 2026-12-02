# engine/override.py

def validate_override(override):
    """
    Validates whether a historical override is allowed.

    override example:
    {
        "enabled": True,
        "reason": "Finance approved correction for late settlement events",
        "approved_by": "data_owner@company.com"
    }
    """

    if not override:
        return False, "No override provided"

    if not override.get("enabled"):
        return False, "Override flag is disabled"

    if not override.get("reason"):
        return False, "Override reason is missing"

    if not override.get("approved_by"):
        return False, "Override approver is missing"

    return True, "Valid override"
