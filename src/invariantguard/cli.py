from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from invariantguard.agent import InvariantPlanner
from invariantguard.integrations import load_local_merge_request
from invariantguard.models import MergeRequestContext
from invariantguard.report import render_markdown_report
from invariantguard.runner import execute_plan


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="invariantguard", description="Physics-aware CI MVP")
    subparsers = parser.add_subparsers(dest="command", required=True)

    review_parser = subparsers.add_parser("review", help="review a local MR JSON fixture")
    review_parser.add_argument("fixture", type=Path)
    review_parser.add_argument("--json", action="store_true", help="print machine-readable JSON")

    demo_parser = subparsers.add_parser("demo", help="run a built-in scenario")
    demo_parser.add_argument("scenario", choices=["heat", "orbit", "wave"])
    demo_parser.add_argument("--fixed", action="store_true", help="run the passing version when available")
    demo_parser.add_argument("--json", action="store_true", help="print machine-readable JSON")

    args = parser.parse_args(argv)

    if args.command == "review":
        context = load_local_merge_request(args.fixture)
    elif args.command == "demo":
        context = _make_demo_context(args.scenario, fixed=args.fixed)
    else:
        parser.error("unknown command")

    planner = InvariantPlanner()
    plan = planner.plan(context)
    result = execute_plan(context, plan)

    if args.json:
        print(json.dumps(result.to_dict(), indent=2, sort_keys=True))
    else:
        print(render_markdown_report(result))

    return 1 if result.check.status.value == "failed" else 0


def _make_demo_context(scenario: str, *, fixed: bool) -> MergeRequestContext:
    if scenario == "heat":
        diff = (
            "- u_next[0] = u[0] + alpha * (u[1] - u[0])\n"
            "- u_next[-1] = u[-1] + alpha * (u[-2] - u[-1])\n"
            "+ u_next[0] = 0.0\n"
            "+ u_next[-1] = 0.0\n"
        )
        if fixed:
            diff = diff.replace("+ u_next[0] = 0.0", "+ u_next[0] = u[0] + alpha * (u[1] - u[0])")
            diff = diff.replace("+ u_next[-1] = 0.0", "+ u_next[-1] = u[-1] + alpha * (u[-2] - u[-1])")
        return MergeRequestContext(
            title="Optimize heat solver boundary update",
            description="No-flux heat equation solver boundary update.",
            changed_files=("sim/heat_solver.py",),
            diff=diff,
            ci_log="Basic unit tests passed.",
            source="builtin_demo",
        )

    if scenario == "orbit":
        return MergeRequestContext(
            title="Refactor orbital state units",
            description="Two-body orbit simulation.",
            changed_files=("sim/orbit.py",),
            diff="radius_m = radius_km\nmu = mu_m3_s2\n" if not fixed else "radius_m = radius_km * 1000.0\nmu = mu_m3_s2\n",
            ci_log="Basic smoke tests passed.",
            source="builtin_demo",
        )

    return MergeRequestContext(
        title="Increase wave solver time step",
        description="Explicit 1D wave equation update.",
        changed_files=("sim/wave.py",),
        diff="c = 1.0\ndx = 0.01\ndt = 0.0142\n" if not fixed else "c = 1.0\ndx = 0.01\ndt = 0.005\n",
        ci_log="Shape and no-NaN tests passed.",
        source="builtin_demo",
    )


if __name__ == "__main__":
    raise SystemExit(main())
