"""CLI for infra-multiarch-dockerfiles."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import list_templates, render, validate_file


def build_parser():
    p = argparse.ArgumentParser(
        prog="infra-multiarch-dockerfiles",
        description="Render and validate hardened multi-arch Dockerfile templates.",
    )
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="list template names")
    r = sub.add_parser("render", help="print a template Dockerfile")
    r.add_argument("template", choices=["python", "node", "go"])
    r.add_argument("--output", "-o", type=Path)
    v = sub.add_parser("validate", help="validate a Dockerfile")
    v.add_argument("path", type=Path)
    v.add_argument("--json", action="store_true")
    v.add_argument("--fail-on-findings", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "list":
            print("\n".join(list_templates()))
            return 0
        if args.command == "render":
            text = render(args.template)
            if args.output:
                args.output.write_text(text, encoding="utf-8")
            else:
                sys.stdout.write(text)
            return 0
        findings = validate_file(args.path)
        if args.json:
            print(json.dumps([f.to_dict() for f in findings], indent=2))
        else:
            for finding in findings:
                print(f"{finding.rule}: {finding.message}")
            print(f"findings: {len(findings)}")
        return 1 if args.fail_on_findings and findings else 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
