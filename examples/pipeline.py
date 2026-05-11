"""
Full spec-kit pipeline example.

Runs all five persona tools end-to-end against a sample feature description,
writing artifacts to a temp directory and printing a summary of each stage.

Usage:
    python examples/pipeline.py
    python examples/pipeline.py --feature "Add a user notification system" --out /tmp/my-project
    python examples/pipeline.py --feature "$(cat my-brief.txt)" --out ./output
"""

import argparse
import json
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

# Allow running from project root or from examples/
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv

load_dotenv()

from tools import spec as spec_mod
from tools import plan as plan_mod
from tools import task_frontend as fe_mod
from tools import task_backend as be_mod
from tools import task_devops as do_mod

SAMPLE_FEATURE = """
Add a dark mode toggle to the user settings page.

Users should be able to switch between light and dark themes. The preference
must persist across sessions (stored in the user profile in the database),
be applied immediately without a page reload, and respect the OS-level
prefers-color-scheme setting as the default on first visit.

The toggle should appear in the top navigation bar as well as the settings page.
The API must expose an endpoint to get and update the theme preference so that
mobile clients can sync with the same setting.
"""


def _header(title: str) -> None:
    width = 60
    print(f"\n{'=' * width}")
    print(f"  {title}")
    print(f"{'=' * width}")


def _result(label: str, result: dict) -> None:
    if result.get("status") == "error":
        print(f"  [FAILED] {result['error']}")
        return
    artifact = Path(result["artifact"]).name
    tokens = result.get("usage", {})
    stats = {k: v for k, v in result.items() if k not in ("status", "artifact", "usage")}
    print(f"  artifact : {artifact}")
    for k, v in stats.items():
        print(f"  {k:<20}: {v}")
    if tokens:
        print(f"  tokens   : {tokens.get('input_tokens')} in / {tokens.get('output_tokens')} out")


def run_pipeline(feature: str, output_dir: str) -> None:
    out = str(output_dir)

    # ── Stage 1: spec ────────────────────────────────────────────────────────
    _header("Stage 1 — System Architect  →  SPEC.md")
    print(f"  feature  : {feature[:80].strip()}{'...' if len(feature) > 80 else ''}")
    spec_result = spec_mod.run(feature, out)
    _result("spec", spec_result)
    if spec_result.get("status") == "error":
        sys.exit(1)

    # ── Stage 2: plan ────────────────────────────────────────────────────────
    _header("Stage 2 — Product Manager   →  PLAN.md")
    plan_result = plan_mod.run(out)
    _result("plan", plan_result)
    if plan_result.get("status") == "error":
        sys.exit(1)

    # ── Stage 3: task_* in parallel ──────────────────────────────────────────
    _header("Stage 3 — Dev Teams (parallel)  →  TASKS-*.md")

    stage3 = {
        "task_frontend (Frontend Dev)": lambda: fe_mod.run(out),
        "task_backend  (Backend Dev) ": lambda: be_mod.run(out),
        "task_devops   (DevOps Eng)  ": lambda: do_mod.run(out),
    }

    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = {pool.submit(fn): label for label, fn in stage3.items()}
        for future in as_completed(futures):
            label = futures[future]
            print(f"\n  [{label}]")
            try:
                result = future.result()
                _result(label, result)
            except Exception as exc:
                print(f"  [EXCEPTION] {exc}")

    # ── Summary ──────────────────────────────────────────────────────────────
    _header("Done")
    print(f"  output dir : {output_dir}")
    for path in sorted(Path(output_dir).glob("*.md")):
        size = path.stat().st_size
        print(f"  {path.name:<26}  {size:,} bytes")
    print()


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the full spec-kit persona pipeline.")
    parser.add_argument(
        "--feature",
        default=SAMPLE_FEATURE,
        help="Feature description to pass to the System Architect (default: built-in sample).",
    )
    parser.add_argument(
        "--out",
        default=None,
        help="Output directory for artifacts. Defaults to a temp directory.",
    )
    args = parser.parse_args()

    if args.out:
        output_dir = Path(args.out)
        output_dir.mkdir(parents=True, exist_ok=True)
        run_pipeline(args.feature.strip(), str(output_dir))
    else:
        with tempfile.TemporaryDirectory(prefix="spec-kit-") as tmp:
            run_pipeline(args.feature.strip(), tmp)


if __name__ == "__main__":
    main()
