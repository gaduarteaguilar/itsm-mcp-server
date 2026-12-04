# ITSM Incident Priority & SLA Checker

TAFE ICTPRG553 project: one set of ITSM business rules exposed two ways,
as an **MCP server** (FastMCP) for AI clients and as a **REST API** (FastAPI).

## Architecture

| File | Role |
|---|---|
| `itsm_core.py` | Business rules only: priority matrix, SLA targets, runbooks, validation |
| `itsm_mcp_server.py` | FastMCP server: 2 tools, 2 resources, 2 prompts, `/health` |
| `main.py` | FastAPI REST API: `/`, `/priority`, `/sla-check` |

Both servers import the same functions from `itsm_core.py`, so the same input
always gives the same answer through MCP and REST.

## Setup (Windows PowerShell)

    py -m venv .venv
    .\.venv\Scripts\Activate.ps1
    pip install -r requirements.txt

## Run

| What | Command | Address |
|---|---|---|
| MCP server (HTTP) | `python itsm_mcp_server.py` | http://127.0.0.1:8000/mcp |
| MCP server (STDIO) | `python itsm_mcp_server.py --transport stdio` | used by MCP Inspector |
| Health check | (with the MCP server running) | http://127.0.0.1:8000/health |
| REST API | `uvicorn main:app --port 8001 --reload` | http://127.0.0.1:8001/docs |
| MCP Inspector | `npx @modelcontextprotocol/inspector` | needs Node.js |

## Test

    python -m pytest -v
    python jsonrpc\send_requests.py

- `tests/` has 34 pytest tests, including the 80% and 100% SLA boundaries and every error case.
- `jsonrpc/requests/` has 15 JSON-RPC requests (all 6 primitives and 5 error cases).
- `jsonrpc/responses/` has the real server responses saved by the script.
- `openapi.json` is the exported REST API schema.

## Business rules

- **Priority:** impact x urgency matrix gives P1 to P4.
- **SLA targets (minutes):** P1 15/240, P2 30/480, P3 120/1440, P4 480/4320 (response/resolution).
- **SLA status:** Within SLA below 80% of resolution, At risk 80-100%, Breached above 100%.

## Evidence

Screenshots 01-24 in `docs/screenshots/`. Development journal and demo script in `docs/`.

## Versions used

Python 3.14.6, FastMCP 4.2.6, FastAPI 0.165.0, pytest 9.2.0, Node.js 26.14.0, MCP Inspector 2.17.0.
