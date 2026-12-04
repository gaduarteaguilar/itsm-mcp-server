# Development Journal - ITSM Incident Priority & SLA Checker

**Student:** Gustavo Duarte
**Unit:** ICTPRG553 - Build AI Apps with REST API & MCP
**Repository:** https://github.com/gaduarteaguilar/itsm-mcp-server

---

## 1. Planning

**Goal:** Build an ITSM incident priority and SLA checker that an AI client can use
through MCP and a normal application can use through REST.

**Why this idea:** It matches my work in IT support, where incidents are prioritised
by impact and urgency and tracked against SLA targets.

**Design decisions**

| Decision | Reason |
|---|---|
| 3-file architecture | Business rules written once in `itsm_core.py` and reused by both servers |
| Project in `C:\dev`, not OneDrive | Avoid sync conflicts with `.venv` and `.git` |
| MCP on port 8000, REST on port 8001 | Both servers can run at the same time |
| Built in 6 milestones | Each step tested and committed before moving on |

**Milestones:** 1 Setup -> 2 Core logic -> 3 MCP server and Inspector ->
4 FastAPI -> 5 Tests and artifacts -> 6 Documentation and release.

---

## 2. Version Control

- Git repository `itsm-mcp-server` on GitHub, branch `main`.
- Small conventional commits: `chore:` setup, `feat:` code, `test:` tests, `docs:` evidence.
- Evidence screenshots committed after each milestone.
- Final release tagged `v1.0.0`.

---

## 3. Challenges

| # | Problem | Cause | Fix |
|---|---|---|---|
| 1 | `git` not recognised | Git was not installed | Installed with `winget install Git.Git` |
| 2 | venv activation blocked | PowerShell execution policy | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| 3 | First push rejected | GitHub repo created with a README, so histories differed | Force-pushed once to the new empty repo |
| 4 | Quotes stripped in `python -c` | PowerShell 5.1 removes inner double quotes | Double quotes outside, single quotes inside |
| 5 | Files saved as 0 bytes, `NameError` | Windows 11 Notepad keeps unsaved text in its session | Checked size with `dir`, wrote files with PowerShell here-strings |
| 6 | `node` not recognised after install | Terminal loaded PATH before the install | Confirmed `node.exe` with `Test-Path`, added it to PATH for the session |
| 7 | Inspector card named `itsm-http` was really STDIO | Transport dropdown left on its default | Renamed it `itsm-stdio`, added a real Streamable HTTP card |
| 8 | `WinError 10048` | Port 8000 already used by an earlier server | Checked `/health` to confirm which server was running |
| 9 | `WinError 10061` | No server running on port 8000 | Started the MCP server before running the script |
| 10 | pytest "import file mismatch" | Notepad had saved script code into a stray `test_itsm_core.py` in the project root | Confirmed it was untracked (`??`), deleted it and `__pycache__` |

---

## 4. Key Learning

*(Write each point in your own words.)*

- **MCP vs REST:** ...
- **Tools, resources and prompts - when to use each:** ...
- **STDIO vs Streamable HTTP:** ...
- **Why `/mcp` shows "Missing session ID" in a browser but `/health` works:** ...
- **The MCP handshake (`initialize` -> session ID -> `notifications/initialized`):** ...
- **Tool errors (`isError: true`) vs JSON-RPC protocol errors (`-32601`):** ...
- **Why I tested boundary values (383, 384, 480, 481):** ...
- **Why the shared core file matters:** ...

---

## 5. Reflection

*(Write in your own words.)*

- **What went well:** ...
- **What I would do differently:** ...
- **How this could be used at work:** ...
- **What I would add next:** ...

---

## Evidence index

| # | Screenshot |
|---|---|
| 01-04 | Setup, venv, first commit, GitHub |
| 05 | Core logic checks |
| 06-07 | MCP server running, `/health` |
| 08-09c | Inspector STDIO and HTTP connections |
| 10-16 | Tools, resources, prompts, error case |
| 17-21 | FastAPI, Swagger, endpoints, error case |
| 22 | `openapi.json` export |
| 23 | JSON-RPC script output |
| 24 | pytest - 34 passed |
| 25-26 | Commit history, `v1.0.0` tag |
