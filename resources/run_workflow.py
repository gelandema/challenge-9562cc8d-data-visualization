#!/usr/bin/env python3
"""Two-command Harbor wrapper around the tested visualization components.

Typical normal use:
  1. inspect the actual case/task once;
  2. run generate + independent verify + dynamic contract finalize in one call.

The wrapper never invents a viz_spec or scientific result. A successful render
does not bypass verifier errors or unresolved official contract fields.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import harbor_case
import verify_visualization
import visualize


def failure(output_dir, spec_path, exc):
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    case_id = None
    try:
        case_id = json.loads(Path(spec_path).read_text(encoding="utf-8-sig")).get("case_id")
    except Exception:
        pass
    record = {
        "case_id": case_id,
        "status": "failed",
        "pipeline_status": "rejected before trusted figure generation",
        "error": str(exc),
        "uncertainty": [str(exc)],
        "figures": [],
        "artifacts": [],
    }
    visualize.dump_json(out / "result.json", record)
    return 2


def run(spec, output_dir, case=None, task=None):
    try:
        summary = visualize.run_spec(spec, output_dir)
    except Exception as exc:
        failure(output_dir, spec, exc)
        print(json.dumps({"status": "failed", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    errors = verify_visualization.verify(output_dir)
    report = {
        "status": "passed" if not errors else "failed",
        "output_dir": str(Path(output_dir).resolve()),
        "checks": [
            "input/source CSV/spec/map/artifact hashes",
            "raw point values and SVG marker coordinates",
            "bar/count/histogram/error semantics and geometry",
            "box quartiles/series/n",
            "OLS trend slope/intercept/R2/CI and SVG geometry",
            "correlation coefficients/pairwise n/cell colors/colorbar",
            "unit/legend/panel/caption text",
            "SVG/PDF/PNG signatures, physical dimensions and PNG DPI",
        ],
        "errors": errors,
    }
    (Path(output_dir) / "verification.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    result_path = Path(output_dir) / "result.json"
    if result_path.is_file():
        result = json.loads(result_path.read_text(encoding="utf-8-sig"))
        result.setdefault("summary", {})["verification"] = (
            "passed: verification.json (0 errors)" if not errors else "failed: see verification.json"
        )
        result["verification_report"] = "verification.json"
        result_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    outcome = {"render": summary, "verification": report}
    if errors:
        print(json.dumps(outcome, ensure_ascii=False))
        for error in errors:
            print("ERROR:", error, file=sys.stderr)
        return 1
    if case and task:
        try:
            contract_exit = harbor_case.finalize(case, task, output_dir)
        except Exception as exc:
            outcome["contract"] = {"status": "failed", "error": str(exc)}
            print(json.dumps(outcome, ensure_ascii=False))
            return 1
        outcome["contract"] = {"status": "complete" if contract_exit == 0 else "partial", "exit": contract_exit}
        print(json.dumps(outcome, ensure_ascii=False))
        return contract_exit
    print(json.dumps(outcome, ensure_ascii=False))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("inspect")
    p.add_argument("--case", required=True)
    p.add_argument("--task", required=True)
    p.add_argument("--out", required=True)
    p = sub.add_parser("run")
    p.add_argument("--spec", required=True)
    p.add_argument("--output-dir", required=True)
    p.add_argument("--case")
    p.add_argument("--task")
    p = sub.add_parser("finalize")
    p.add_argument("--case", required=True)
    p.add_argument("--task", required=True)
    p.add_argument("--output-dir", required=True)
    args = parser.parse_args(argv)
    if args.command == "inspect":
        harbor_case.inspect(args.case, args.task, args.out)
        return 0
    if args.command == "run":
        return run(args.spec, args.output_dir, args.case, args.task)
    return harbor_case.finalize(args.case, args.task, args.output_dir)


if __name__ == "__main__":
    raise SystemExit(main())
