from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .engine import check_paths
from .model import Report


def _print_text(report: Report, *, strict: bool) -> None:
    for f in report.findings:
        loc = f.file
        if f.field:
            loc += f":{f.field}"
        print(f"{f.severity.upper()}: {loc}: [{f.rule}] {f.message}")
    mode = "strict" if strict else "default(V2)"
    print(
        f"Summary ({mode}): {len(report.errors)} error(s), {len(report.warnings)} warning(s), {len(report.findings)} finding(s)"
    )


def cmd_check(args: argparse.Namespace) -> int:
    try:
        report, policy = check_paths(args.paths, profile_name=args.profile, strict=args.strict)
    except (FileNotFoundError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # noqa: BLE001
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.format == "json":
        payload = report.to_dict()
        payload["policy"] = {"name": policy.name, "strict": policy.strict}
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        _print_text(report, strict=args.strict)

    return policy.exit_code(report.findings)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="mrkverify", description="MRKutils Markdown frontmatter verifier")
    sub = parser.add_subparsers(dest="command", required=True)

    check = sub.add_parser("check", help="Validate frontmatter against a profile")
    check.add_argument("paths", nargs="+", help="Markdown file(s) or directories to scan")
    check.add_argument("--profile", default="s1", help="Profile name (default: s1)")
    check.add_argument("--strict", action="store_true", help="Treat warnings as failing")
    check.add_argument("--format", choices=["text", "json"], default="text", help="Output format")
    check.set_defaults(func=cmd_check)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
