from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from pydantic import ValidationError

from models.permit_models import PermitSubmission
from orchestration.compliance_orchestrator import run_compliance_workflow
from reporting.reporting import (
    report_as_json,
    report_as_markdown,
    report_findings_as_csv,
)
from rules.rule_engine import DEFAULT_RULE_PACK_ID
from semantic.exporter import report_to_turtle


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Evaluate a structured building-permit submission."
    )
    parser.add_argument("submission", type=Path)
    parser.add_argument(
        "--format",
        choices=("json", "markdown", "csv", "turtle"),
        default="json",
    )
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--rule-pack",
        default=DEFAULT_RULE_PACK_ID,
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        raw = json.loads(args.submission.read_text(encoding="utf-8"))
        submission = PermitSubmission.model_validate(raw)
        report = run_compliance_workflow(submission, args.rule_pack)
        renderers = {
            "json": lambda: report_as_json(report),
            "markdown": lambda: report_as_markdown(report),
            "csv": lambda: report_findings_as_csv(report),
            "turtle": lambda: report_to_turtle(
                submission.model_dump(mode="json"), report
            ),
        }
        rendered = renderers[args.format]()
    except FileNotFoundError:
        print(f"File not found: {args.submission}")
        return 2
    except json.JSONDecodeError as exc:
        print(f"Invalid JSON: {exc}")
        return 2
    except (ValidationError, KeyError, ValueError) as exc:
        print(f"Evaluation failed: {exc}")
        return 2

    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
        print(f"Report written to {args.output}")
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
