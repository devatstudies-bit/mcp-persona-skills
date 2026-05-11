"""MCP Persona Skills server — exposes the spec-kit pipeline as MCP tools."""

import json
import sys
from pathlib import Path

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

# Ensure tools/ and utils/ resolve correctly regardless of working directory
sys.path.insert(0, str(Path(__file__).parent))

from tools import spec as spec_mod  # noqa: E402
from tools import plan as plan_mod
from tools import task_frontend as fe_mod
from tools import task_backend as be_mod
from tools import task_devops as do_mod

mcp = FastMCP(
    name="mcp-persona-skills",
    instructions=(
        "Spec-kit pipeline: run spec → plan → (task_frontend, task_backend, task_devops in parallel). "
        "Each tool writes a Markdown artifact. Always pass project_root so artifacts land in the right directory."
    ),
)


@mcp.tool()
def spec_tool(
    feature_description: str,
    project_root: str = "",
) -> str:
    """
    [Stage 1] System Architect — writes SPEC.md.

    Takes a plain-language feature description and produces a formal specification
    document covering goals, architecture, data models, API contracts, NFRs, and
    acceptance criteria.

    Args:
        feature_description: Plain-language description of the feature to specify.
        project_root: Directory where SPEC.md will be written. Defaults to cwd.
    """
    result = spec_mod.run(feature_description, project_root or None)
    return json.dumps(result, indent=2)


@mcp.tool()
def plan_tool(
    project_root: str = "",
) -> str:
    """
    [Stage 2] Product Manager — reads SPEC.md, writes PLAN.md.

    Produces a phased implementation plan with deliverables, dependencies, critical
    path, risks, and success metrics. Requires spec_tool to have been run first.

    Args:
        project_root: Directory containing SPEC.md and where PLAN.md will be written.
    """
    result = plan_mod.run(project_root or None)
    return json.dumps(result, indent=2)


@mcp.tool()
def task_frontend(
    project_root: str = "",
) -> str:
    """
    [Stage 3 — parallel] Frontend Developer — reads PLAN.md, writes TASKS-FRONTEND.md.

    Breaks frontend work into granular tasks with component inventory, acceptance
    criteria, edge cases, and accessibility checklist. Requires plan_tool to have run.

    Args:
        project_root: Directory containing PLAN.md and where TASKS-FRONTEND.md will be written.
    """
    result = fe_mod.run(project_root or None)
    return json.dumps(result, indent=2)


@mcp.tool()
def task_backend(
    project_root: str = "",
) -> str:
    """
    [Stage 3 — parallel] Backend Developer — reads PLAN.md + SPEC.md, writes TASKS-BACKEND.md.

    Breaks backend work into granular tasks with API contracts, database changes,
    security considerations, and error cases. Requires both spec_tool and plan_tool.

    Args:
        project_root: Directory containing SPEC.md, PLAN.md, and where TASKS-BACKEND.md will be written.
    """
    result = be_mod.run(project_root or None)
    return json.dumps(result, indent=2)


@mcp.tool()
def task_devops(
    project_root: str = "",
) -> str:
    """
    [Stage 3 — parallel] DevOps Engineer — reads SPEC.md + PLAN.md, writes TASKS-DEVOPS.md.

    Breaks infrastructure and operations work into tasks covering CI/CD, infra,
    observability, security, and runbooks. Requires both spec_tool and plan_tool.

    Args:
        project_root: Directory containing SPEC.md, PLAN.md, and where TASKS-DEVOPS.md will be written.
    """
    result = do_mod.run(project_root or None)
    return json.dumps(result, indent=2)


if __name__ == "__main__":
    mcp.run()
