"""spec tool — System Architect persona writes SPEC.md."""

import os
import anthropic
from utils.file_io import load_persona, write_artifact


def run(feature_description: str, project_root: str | None) -> dict:
    persona = load_persona("system-architect")
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=8192,
        system=persona,
        messages=[
            {
                "role": "user",
                "content": (
                    "Write a SPEC.md for the following feature. "
                    "Output only the Markdown document — no preamble, no explanation.\n\n"
                    f"{feature_description}"
                ),
            }
        ],
    )

    spec_content = message.content[0].text
    output_path = write_artifact("spec", spec_content, project_root)

    lines = spec_content.splitlines()
    section_count = sum(1 for l in lines if l.startswith("## "))
    ac_count = sum(1 for l in lines if l.strip().startswith("- [ ]"))

    return {
        "status": "ok",
        "artifact": str(output_path),
        "sections_written": section_count,
        "acceptance_criteria": ac_count,
        "usage": {
            "input_tokens": message.usage.input_tokens,
            "output_tokens": message.usage.output_tokens,
        },
    }
