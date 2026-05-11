"""task_backend tool — Backend Developer persona reads PLAN.md + SPEC.md and writes TASKS-BACKEND.md."""

import os
import anthropic
from utils.file_io import artifact_exists, load_persona, read_artifact, write_artifact


def run(project_root: str | None) -> dict:
    missing = [k for k in ("plan", "spec") if not artifact_exists(k, project_root)]
    if missing:
        names = " and ".join(f"{k.upper()}.md" for k in missing)
        return {
            "status": "error",
            "error": f"{names} not found. Run the preceding tools first.",
        }

    plan_content = read_artifact("plan", project_root)
    spec_content = read_artifact("spec", project_root)
    persona = load_persona("backend-dev")
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=8192,
        system=persona,
        messages=[
            {
                "role": "user",
                "content": (
                    "Read the following SPEC.md and PLAN.md, then produce TASKS-BACKEND.md. "
                    "Output only the Markdown document — no preamble, no explanation.\n\n"
                    f"<spec>\n{spec_content}\n</spec>\n\n"
                    f"<plan>\n{plan_content}\n</plan>"
                ),
            }
        ],
    )

    content = message.content[0].text
    output_path = write_artifact("backend", content, project_root)

    lines = content.splitlines()
    task_count = sum(1 for l in lines if l.startswith("### TASK-BE-"))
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
