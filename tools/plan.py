"""plan tool — Product Manager persona reads SPEC.md and writes PLAN.md."""

import os
import anthropic
from utils.file_io import artifact_exists, load_persona, read_artifact, write_artifact


def run(project_root: str | None) -> dict:
    if not artifact_exists("spec", project_root):
        return {
            "status": "error",
            "error": "SPEC.md not found. Run the spec tool first.",
        }

    spec_content = read_artifact("spec", project_root)
    persona = load_persona("product-manager")
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=8192,
        system=persona,
        messages=[
            {
                "role": "user",
                "content": (
                    "Read the following SPEC.md and produce a PLAN.md. "
                    "Output only the Markdown document — no preamble, no explanation.\n\n"
                    f"<spec>\n{spec_content}\n</spec>"
                ),
            }
        ],
    )

    plan_content = message.content[0].text
    output_path = write_artifact("plan", plan_content, project_root)

    lines = plan_content.splitlines()
    phase_count = sum(1 for l in lines if l.startswith("### Phase"))
    deliverable_count = sum(1 for l in lines if l.strip().startswith("- [ ]"))

    return {
        "status": "ok",
        "artifact": str(output_path),
        "phases": phase_count,
        "deliverables": deliverable_count,
        "usage": {
            "input_tokens": message.usage.input_tokens,
            "output_tokens": message.usage.output_tokens,
        },
    }
