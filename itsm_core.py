"""Shared ITSM business rules for the MCP server and the REST API."""

# Allowed values for impact and urgency.
LEVELS = ("High", "Medium", "Low")

# Priority matrix: PRIORITY_MATRIX[impact][urgency] gives P1 to P4.
PRIORITY_MATRIX = {
    "High": {"High": "P1", "Medium": "P2", "Low": "P3"},
    "Medium": {"High": "P2", "Medium": "P3", "Low": "P4"},
    "Low": {"High": "P3", "Medium": "P4", "Low": "P4"},
}

# SLA targets in minutes for each priority.
SLA_TARGETS = {
    "P1": {"response": 15, "resolution": 240},
    "P2": {"response": 30, "resolution": 480},
    "P3": {"response": 120, "resolution": 1440},
    "P4": {"response": 480, "resolution": 4320},
}

# At or above 80% of the resolution target, an incident is at risk.
AT_RISK_THRESHOLD = 0.8

# Short first-response checklists for each runbook category.
RUNBOOKS = {
    "network": [
        "Confirm which users, sites or devices are affected.",
        "Check link lights, cabling and the local switch or Wi-Fi access point.",
        "Run ping and ipconfig /all to test connectivity, DNS and DHCP.",
        "Escalate to the network team if more than one user is affected.",
    ],
    "email": [
        "Confirm the user can sign in to Outlook on the web.",
        "Check the Microsoft 365 service health page for known outages.",
        "Check mailbox size and any delivery or rules errors.",
        "Recreate the Outlook profile if only the desktop app fails.",
    ],
    "access": [
        "Verify the user's identity before making any change.",
        "Check whether the account is locked, disabled or expired.",
        "Check group membership and licences for the resource.",
        "Reset the password or re-register MFA if required.",
    ],
    "hardware": [
        "Record the device asset tag and serial number.",
        "Check power, cables and any error lights or beep codes.",
        "Restart the device and test with a known-good peripheral.",
        "Arrange a swap or repair if the fault remains.",
    ],
    "software": [
        "Record the application name, version and exact error message.",
        "Restart the application, then the device.",
        "Check for pending updates or recent changes.",
        "Repair or reinstall the application if the issue continues.",
    ],
}


def _clean_level(value: str, name: str) -> str:
    """Return a tidy impact or urgency value, or raise ValueError.

    Args:
        value: The text entered, such as "high" or " Medium ".
        name: The field name used in the error message.
    """
    # Accept any capitalisation and stray spaces, e.g. "high" becomes "High".
    level = value.strip().title()
    if level not in LEVELS:
        raise ValueError(f"{name} must be High, Medium or Low.")
    return level


def calculate_priority(impact: str, urgency: str) -> dict:
    """Return the priority (P1 to P4) for an impact and urgency.

    Args:
        impact: How widely the incident affects the business: High, Medium or Low.
        urgency: How quickly the incident needs fixing: High, Medium or Low.
    """
    impact = _clean_level(impact, "Impact")
    urgency = _clean_level(urgency, "Urgency")
    return {
        "impact": impact,
        "urgency": urgency,
        "priority": PRIORITY_MATRIX[impact][urgency],
    }


def check_sla(priority: str, minutes_open: int) -> dict:
    """Return how much of the resolution target has been used, and the SLA status.

    Args:
        priority: The incident priority: P1, P2, P3 or P4.
        minutes_open: Minutes since the incident was logged; must not be negative.
    """
    priority = priority.strip().upper()
    if priority not in SLA_TARGETS:
        raise ValueError("Priority must be P1, P2, P3 or P4.")
    if minutes_open < 0:
        raise ValueError("minutes_open cannot be negative.")

    target = SLA_TARGETS[priority]["resolution"]
    used = minutes_open / target

    # Compare the unrounded value so rounding never changes the status.
    if used < AT_RISK_THRESHOLD:
        status = "Within SLA"
    elif used <= 1:
        status = "At risk"
    else:
        status = "Breached"

    return {
        "priority": priority,
        "resolution_target": target,
        "percentage_used": round(used * 100, 1),
        "status": status,
    }


def get_runbook(category: str) -> list:
    """Return the first-response checklist for a runbook category.

    Args:
        category: One of network, email, access, hardware or software.
    """
    category = category.strip().lower()
    if category not in RUNBOOKS:
        raise ValueError("Category must be network, email, access, hardware or software.")
    return RUNBOOKS[category]