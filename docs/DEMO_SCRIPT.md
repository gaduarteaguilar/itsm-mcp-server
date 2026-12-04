# Live Demo Script - ITSM Incident Priority & SLA Checker (about 5 minutes)

## Before the demo

- Tab 1: `cd C:\dev\itsm-mcp-server; .\.venv\Scripts\Activate.ps1`
- Tab 2: same, then `python itsm_mcp_server.py` (MCP on port 8000)
- Tab 3: same, then `uvicorn main:app --port 8001` (REST on port 8001)
- Browser tabs ready: http://127.0.0.1:8000/health and http://127.0.0.1:8001/docs
- MCP Inspector open, `itsm-http` card ready to connect

## 1. The idea (30 seconds)

"In IT support, incidents get a priority from impact and urgency, and each priority
has an SLA target. This project gives that logic to an AI client through MCP and
to normal applications through a REST API."

## 2. The architecture (45 seconds)

Show the three files.
"The rules live only in `itsm_core.py`. The MCP server and the FastAPI app both
import the same functions, so they can never disagree."

## 3. MCP server (90 seconds)

- Show Tab 2 running and the `/health` page.
- In MCP Inspector, connect `itsm-http` and point out the HTTP badge and URL.
- Tools: `calculate_incident_priority` with High / Medium -> **P2**.
- Tools: `check_sla_status` with P2 / 400 -> **83.3%, At risk**.
- Resources: `itsm://sla-policy`, then `itsm://runbooks/network`.
- Prompts: `draft_user_update`.
- Error: `check_sla_status` with P9 -> clear error message.

## 4. REST API (60 seconds)

- Open `/docs` and show the Pydantic schemas.
- `/sla-check` with P2 / 400 -> **83.3%, At risk**.
- "Same input, same answer as the MCP tool, because both call `check_sla()`."
- `/priority` with a typo like `Medum` -> **400 Bad Request** with a clear message.

## 5. Proof it works (45 seconds)

- Tab 1: `python -m pytest -q` -> **34 passed**, including the 80% and 100% boundaries.
- Tab 1: `python jsonrpc\send_requests.py` -> raw JSON-RPC, 10 ok and 5 error cases.

## 6. Wrap-up (30 seconds)

- Show the GitHub repo: conventional commits and the `v1.0.0` tag.
- "The hardest part was the environment, not the code: Git, PATH, ports and
  Notepad all caused problems. I recorded each one in my journal."

## If something goes wrong

| Problem | Quick fix |
|---|---|
| `WinError 10061` | MCP server not running: start Tab 2 |
| `WinError 10048` | Port already in use: a server is already running |
| `node` not recognised | `$env:Path += ";C:\Program Files\nodejs;$env:APPDATA\npm"` |
| Inspector will not connect | Check the card says HTTP and the URL ends in `/mcp` |
