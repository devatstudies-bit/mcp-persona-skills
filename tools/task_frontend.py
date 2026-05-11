"""task_frontend tool — Frontend Developer persona reads PLAN.md and writes TASKS-FRONTEND.md."""

import os
import anthropic
from utils.file_io import artifact_exists, load_persona, read_artifact, write_artifact


def run(project_root: str | None) -> dict:
    if not artifact_exists("plan", project_root):
        return {
            "status": "error",
            "error": "PLAN.md not found. Run the plan tool first.",
        }

    plan_content = read_artifact("plan", project_root)
    persona = load_persona("frontend-dev")
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=8192,
        system=persona,
        messages=[
            {
                "role": "user",
                "content": (
                    "Read the following PLAN.md and produce TASKS-FRONTEND.md. "
                    "Output only the Markdown document — no preamble, no explanation.\n\n"
                    f"<plan>\n{plan_content}\n</plan>"
                ),
            }
        ],
    )

    content = message.content[0].text
    output_path = write_artifact("frontend", content, project_root)

    lines = content.splitlines()
    task_count = sum(1 for l in lines if l.startswith("### TASK-FE-"))
    ac_count = sum(1 for l in lines if l.strip().startswith("- [ ]"))

    return {
        "status": "ok",
        "artifact": str(output_path),
        "tasks": task_count,
        "acceptance_criteria": ac_count,
        "usage": {
            "input_tokens": message.usage.input_tokens,
            "output_tokens": message.usage.output_tokens,
        },
    }
