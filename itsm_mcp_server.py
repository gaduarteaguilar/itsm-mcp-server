"""Expose the ITSM priority and SLA rules through a local MCP server."""

from fastmcp import FastMCP
from starlette.requests import Request
from starlette.responses import JSONResponse

from itsm_core import SLA_TARGETS, calculate_priority, check_sla, get_runbook

mcp = FastMCP(name="ITSM Incident Server")


@mcp.custom_route("/health", methods=["GET"])
async def health(request: Request) -> JSONResponse:
    """Return a simple status so we can check the HTTP server is running."""
    return JSONResponse({"status": "ok", "server": "ITSM Incident Server"})


@mcp.tool()
def calculate_incident_priority(impact: str, urgency: str) -> dict:
    """Return the incident priority (P1 to P4) from impact and urgency.

    Args:
        impact: How widely the incident affects the business: High, Medium or Low.
        urgency: How quickly the incident needs fixing: High, Medium or Low.
    """
    return calculate_priority(impact, urgency)


@mcp.tool()
def check_sla_status(priority: str, minutes_open: int) -> dict:
    """Return the resolution target, percentage used and SLA status for an incident.

    Args:
        priority: The incident priority: P1, P2, P3 or P4.
        minutes_open: Minutes since the incident was logged, such as 300.
    """
    return check_sla(priority, minutes_open)


@mcp.resource("itsm://sla-policy", mime_type="text/plain")
def sla_policy() -> str:
    """Describe the SLA response and resolution targets for each priority."""
    lines = ["SLA policy (targets in minutes):"]
    for priority, target in SLA_TARGETS.items():
        lines.append(
            f"{priority}: response {target['response']}, resolution {target['resolution']}"
        )
    lines.append("Within SLA below 80% of resolution; At risk 80-100%; Breached above 100%.")
    return "\n".join(lines)


@mcp.resource("itsm://runbooks/{category}", mime_type="text/plain")
def runbook(category: str) -> str:
    """Return the first-response checklist for a category such as network or email."""
    steps = get_runbook(category)
    # Number the steps so they read as a checklist.
    numbered = [f"{number}. {step}" for number, step in enumerate(steps, start=1)]
    return f"Runbook: {category.strip().lower()}\n" + "\n".join(numbered)


@mcp.prompt()
def summarise_incident_for_handover(
    incident_id: str, category: str, priority: str, minutes_open: int, summary: str
) -> str:
    """Prepare a request for a structured shift-handover note."""
    return (
        f"Write a shift-handover note for incident {incident_id}.\n"
        f"Category: {category}. Priority: {priority}. Open for {minutes_open} minutes.\n"
        f"Summary so far: {summary}\n"
        "Use these headings: Current status, Actions taken, Next steps, SLA risk. "
        "Keep it short and factual."
    )


@mcp.prompt()
def draft_user_update(incident_id: str, priority: str, status_text: str) -> str:
    """Prepare a request for a plain-language update to the affected user."""
    return (
        f"Write a short, friendly status update for the user affected by incident {incident_id}.\n"
        f"Priority: {priority}. Current status: {status_text}\n"
        "Use plain language with no technical jargon. Say what is happening, "
        "what the user can do now, and when they will hear from us next."
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Run the ITSM incident MCP server.")
    parser.add_argument(
        "--transport", choices=("http", "stdio"), default="http",
        help="Choose HTTP for separate terminals or stdio for a client-managed subprocess.",
    )
    args = parser.parse_args()
    if args.transport == "stdio":
        # Reserve stdout for protocol messages when connected through pipes.
        mcp.run(transport="stdio")
    else:
        # HTTP remains the default for testing with MCP Inspector.
        mcp.run(
            transport="http",  # Use Streamable HTTP.
            host="127.0.0.1",  # Accept connections from this computer.
            port=8000,  # Serve MCP requests at http://127.0.0.1:8000/mcp.
        )