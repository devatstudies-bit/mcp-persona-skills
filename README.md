# mcp-persona-skills

An MCP server that exposes the **spec-kit pipeline** as five persona-based tools. Each tool is a specialized AI persona that reads/writes structured Markdown artifacts, forming a deterministic spec → plan → tasks pipeline.

Editor-agnostic: works in Claude Code, Cursor, Windsurf, Cline, and GitHub Copilot via MCP bridge.

## Pipeline

```mermaid
flowchart TD
    INPUT(["Feature Description"])

    subgraph S1 ["Stage 1"]
        SPEC_TOOL["spec_tool\nSystem Architect"]
    end

    SPEC_MD[("SPEC.md")]

    subgraph S2 ["Stage 2"]
        PLAN_TOOL["plan_tool\nProduct Manager"]
    end

    PLAN_MD[("PLAN.md")]

    subgraph S3 ["Stage 3 - parallel"]
        FE_TOOL["task_frontend\nFrontend Developer"]
        BE_TOOL["task_backend\nBackend Developer"]
        DO_TOOL["task_devops\nDevOps Engineer"]
    end

    FE_OUT[("TASKS-FRONTEND.md")]
    BE_OUT[("TASKS-BACKEND.md")]
    DO_OUT[("TASKS-DEVOPS.md")]

    INPUT --> SPEC_TOOL
    SPEC_TOOL --> SPEC_MD
    SPEC_MD --> PLAN_TOOL
    PLAN_TOOL --> PLAN_MD
    PLAN_MD --> FE_TOOL
    PLAN_MD --> BE_TOOL
    PLAN_MD --> DO_TOOL
    SPEC_MD -.->|also reads| BE_TOOL
    SPEC_MD -.->|also reads| DO_TOOL
    FE_TOOL --> FE_OUT
    BE_TOOL --> BE_OUT
    DO_TOOL --> DO_OUT

    classDef input   fill:#6366f1,stroke:#4338ca,color:#fff,font-weight:bold
    classDef stage1  fill:#0ea5e9,stroke:#0284c7,color:#fff,font-weight:bold
    classDef stage2  fill:#10b981,stroke:#059669,color:#fff,font-weight:bold
    classDef fe      fill:#f59e0b,stroke:#d97706,color:#fff,font-weight:bold
    classDef be      fill:#ef4444,stroke:#dc2626,color:#fff,font-weight:bold
    classDef devops  fill:#8b5cf6,stroke:#7c3aed,color:#fff,font-weight:bold
    classDef artifact fill:#f8fafc,stroke:#94a3b8,color:#334155

    class INPUT input
    class SPEC_TOOL stage1
    class PLAN_TOOL stage2
    class FE_TOOL fe
    class BE_TOOL be
    class DO_TOOL devops
    class SPEC_MD,PLAN_MD,FE_OUT,BE_OUT,DO_OUT artifact
```

Stage 3 tools (`task_frontend`, `task_backend`, `task_devops`) are independent and run in parallel. Note that `task_backend` and `task_devops` also read back to `SPEC.md` (dashed arrows) — they need the technical contracts and NFRs in addition to the plan.

## Setup

```bash
# 1. Clone
git clone <repo-url> && cd mcp-persona-skills

# 2. Create virtualenv (Python 3.11 required)
python3.11 -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure API key
cp .env.example .env
# Edit .env and set ANTHROPIC_API_KEY=sk-ant-...
```

## Usage (direct)

```bash
source .venv/bin/activate
python server.py
```

## Example: Run the full pipeline

A runnable script in [examples/pipeline.py](examples/pipeline.py) drives all five tools end-to-end and prints a stage-by-stage summary.

```bash
source .venv/bin/activate

# Run against the built-in sample feature (writes to a temp dir, auto-cleaned up)
python examples/pipeline.py

# Run against your own feature description, output to ./output
python examples/pipeline.py --feature "Add a user notification system" --out ./output

# Pipe in a longer brief from a file
python examples/pipeline.py --feature "$(cat my-brief.txt)" --out ./output
```

Example output:

```
============================================================
  Stage 1 — System Architect  →  SPEC.md
============================================================
  feature  : Add a dark mode toggle to the user settings page...
  artifact : SPEC.md
  sections_written    : 11
  acceptance_criteria : 6
  tokens   : 412 in / 1847 out

============================================================
  Stage 2 — Product Manager   →  PLAN.md
============================================================
  artifact : PLAN.md
  phases              : 3
  deliverables        : 14
  tokens   : 2103 in / 1205 out

============================================================
  Stage 3 — Dev Teams (parallel)  →  TASKS-*.md
============================================================

  [task_frontend (Frontend Dev)]
  artifact : TASKS-FRONTEND.md
  tasks               : 7
  acceptance_criteria : 21

  [task_backend  (Backend Dev) ]
  artifact : TASKS-BACKEND.md
  tasks               : 6
  acceptance_criteria : 18

  [task_devops   (DevOps Eng)  ]
  artifact : TASKS-DEVOPS.md
  tasks               : 5
  acceptance_criteria : 12

============================================================
  Done
============================================================
  output dir : ./output
  PLAN.md                     3,241 bytes
  SPEC.md                     4,892 bytes
  TASKS-BACKEND.md            5,104 bytes
  TASKS-DEVOPS.md             4,217 bytes
  TASKS-FRONTEND.md           5,631 bytes
```

The script uses `ThreadPoolExecutor` for Stage 3 so all three task tools run concurrently — same parallelism you get when an AI agent invokes them via MCP.

## MCP Editor Configuration

### Claude Code

Add to your project or user MCP settings:

```json
{
  "mcpServers": {
    "persona-skills": {
      "command": "/path/to/mcp-persona-skills/.venv/bin/python",
      "args": ["/path/to/mcp-persona-skills/server.py"],
      "env": { "ANTHROPIC_API_KEY": "sk-ant-..." }
    }
  }
}
```

A pre-wired config is at [.claude/mcp.json](.claude/mcp.json) — update the absolute paths if you move the repo.

### Cursor

Add the same block to `~/.cursor/mcp.json` (global) or `.cursor/mcp.json` (project). A pre-wired project config is at [.cursor/mcp.json](.cursor/mcp.json).

### Windsurf

Add to `~/.codeium/windsurf/mcp_config.json`:

```json
{
  "mcpServers": {
    "persona-skills": {
      "command": "/path/to/.venv/bin/python",
      "args": ["/path/to/mcp-persona-skills/server.py"],
      "env": { "ANTHROPIC_API_KEY": "sk-ant-..." }
    }
  }
}
```

### Cline (VS Code)

In VS Code settings, under **Cline > MCP Servers**, add:

```json
{
  "persona-skills": {
    "command": "/path/to/.venv/bin/python",
    "args": ["/path/to/mcp-persona-skills/server.py"],
    "env": { "ANTHROPIC_API_KEY": "sk-ant-..." }
  }
}
```

### GitHub Copilot via MCP Bridge

Configure your MCP bridge to point to `server.py` using the same `command`/`args` pattern above.

## Tools

| Tool | Persona | Reads | Writes |
|------|---------|-------|--------|
| `spec_tool` | System Architect | feature description (arg) | `SPEC.md` |
| `plan_tool` | Product Manager | `SPEC.md` | `PLAN.md` |
| `task_frontend` | Frontend Developer | `PLAN.md` | `TASKS-FRONTEND.md` |
| `task_backend` | Backend Developer | `SPEC.md` + `PLAN.md` | `TASKS-BACKEND.md` |
| `task_devops` | DevOps Engineer | `SPEC.md` + `PLAN.md` | `TASKS-DEVOPS.md` |

All tools accept a `project_root` argument (defaults to cwd) controlling where artifacts are read from and written to.

## Guard Rails

- `plan_tool` refuses if `SPEC.md` is absent.
- `task_*` tools refuse if `PLAN.md` is absent.
- `task_backend` and `task_devops` also require `SPEC.md`.
- Every output file gets a metadata footer: `> Generated by: <Persona> | <UTC timestamp>`.

## Project Structure

```
mcp-persona-skills/
├── server.py               MCP server entry point (FastMCP)
├── tools/
│   ├── spec.py             System Architect tool
│   ├── plan.py             Product Manager tool
│   ├── task_frontend.py    Frontend Developer tool
│   ├── task_backend.py     Backend Developer tool
│   └── task_devops.py      DevOps Engineer tool
├── personas/               Persona system prompts (Markdown, loaded at runtime)
│   ├── system-architect.md
│   ├── product-manager.md
│   ├── frontend-dev.md
│   ├── backend-dev.md
│   └── devops.md
├── utils/
│   └── file_io.py          Artifact read/write helpers
├── .claude/mcp.json        Claude Code MCP config
├── .cursor/mcp.json        Cursor MCP config
├── .env.example
└── requirements.txt
```

## Relation to copilot-persona-skills

This repo is the editor-agnostic continuation of [copilot-persona-skills](https://github.com/devatstudies-bit/copilot-persona-skills). That repo implements the same personas natively for GitHub Copilot via `.github/chatmodes/`. This repo re-implements them as an MCP server so the same personas work across all MCP-compatible editors without duplicating config per editor.
