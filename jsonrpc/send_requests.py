"""Send each JSON-RPC request file to the MCP server and save the real responses.

Start the server first (python itsm_mcp_server.py), then run:
    python jsonrpc/send_requests.py
"""

import json
from pathlib import Path

import requests

MCP_URL = "http://127.0.0.1:8000/mcp"
FOLDER = Path(__file__).parent
REQUESTS_DIR = FOLDER / "requests"
RESPONSES_DIR = FOLDER / "responses"

# Streamable HTTP clients must accept both plain JSON and an event stream.
HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json, text/event-stream",
}


def read_reply(response: requests.Response) -> dict:
    """Return the JSON-RPC message from a plain JSON or event-stream reply."""
    if response.headers.get("content-type", "").startswith("text/event-stream"):
        # Event-stream replies put the JSON on a line that starts with "data:".
        for line in response.text.splitlines():
            if line.startswith("data:"):
                return json.loads(line[len("data:"):])
    return response.json()


def start_session() -> dict:
    """Run the MCP handshake and return headers that include the session ID."""
    initialize = {
        "jsonrpc": "2.0",
        "id": 0,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "itsm-jsonrpc-script", "version": "1.0.0"},
        },
    }
    response = requests.post(MCP_URL, json=initialize, headers=HEADERS, timeout=10)
    response.raise_for_status()
    session_headers = dict(HEADERS)
    session_headers["Mcp-Session-Id"] = response.headers["mcp-session-id"]

    # Tell the server the client is ready before sending real requests.
    ready = {"jsonrpc": "2.0", "method": "notifications/initialized"}
    requests.post(MCP_URL, json=ready, headers=session_headers, timeout=10)
    return session_headers


def main():
    RESPONSES_DIR.mkdir(exist_ok=True)
    session_headers = start_session()
    print(f"Connected to {MCP_URL}")

    for request_file in sorted(REQUESTS_DIR.glob("*.json")):
        payload = json.loads(request_file.read_text())
        response = requests.post(MCP_URL, json=payload, headers=session_headers, timeout=10)
        reply = read_reply(response)

        (RESPONSES_DIR / request_file.name).write_text(json.dumps(reply, indent=2))

        # A tool error comes back as a result with isError; a protocol error as "error".
        if "error" in reply:
            outcome = "error: " + reply["error"]["message"]
        elif reply.get("result", {}).get("isError"):
            outcome = "tool error (isError)"
        else:
            outcome = "ok"
        print(f"{request_file.name:<36} {outcome}")

    print(f"Saved responses to {RESPONSES_DIR}")


if __name__ == "__main__":
    main()
