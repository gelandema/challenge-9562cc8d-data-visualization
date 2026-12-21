#!/usr/bin/env python3
"""Reproducible engineering ablation: public v1.0.0 code vs current Skill.

This is a before/after comparison of our own released code, not the official
platform baseline Agent and not a claimed official score. It uses only small
synthetic tables. Baseline artifacts are kept in baseline_v1_0/ so the probe
remains reproducible without the Git history.
"""
from __future__ import annotations

import argparse
import json
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DEFAULT_BASELINE = HERE / "baseline_v1_0" / "resources"
DEFAULT_SKILL = ROOT / "resources"

PALETTE = ["#0072B2", "#E69F00", "#009E73", "#D55E00", "#CC79A7", "#56B4E9", "#000000"]


def data():
    return pd.DataFrame({
        "xcat": ["A"] * 6 + ["B"] * 6,
        "grp": ["g1", "g2"] * 6,
        "y": [1., 2., 2., 4., 3., 5., 3., 4., 5., 6., 7., 9.],
        "x": [1., 1.5, 2., 2.5, 3., 3.5, 4., 4.5, 5., 5.5, 6., 6.5],
    })


def spec(figure):
    return {
        "spec_version": "1.0",
        "case_id": "synthetic-ablation",
        "task": "SYNTHETIC engineering ablation only; not a formal case or benchmark answer.",
        "sources": {"main": {"path": "observations.csv", "format": "csv"}},
        "fields": {
            "xcat": {"role": "category", "label": "Treatment", "unit": ""},
            "grp": {"role": "category", "label": "Series", "unit": ""},
            "y": {"role": "continuous", "label": "Response", "unit": "MPa"},
            "x": {"role": "continuous", "label": "Concentration", "unit": "mg/L"},
        },
        "data_policy": {"missing": "fail", "duplicates": "keep", "max_categories": 8, "max_facets": 4},
        "palette": {"name": "Okabe-Ito", "colors": PALETTE},
        "font": {"family": ["DejaVu Sans"], "size_pt": 8},
        "export": {"width_mm": 120, "height_mm": 82, "dpi": 300},
        "figures": [figure],
    }


def execute(cmd, cwd):
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=180)
    return {"exit": result.returncode, "stdout": result.stdout[-3000:], "stderr": result.stderr[-3000:]}


def read_status(output_dir):
    path = Path(output_dir) / "result.json"
    if not path.is_file():
        return "missing"
    try:
        return json.loads(path.read_text(encoding="utf-8-sig")).get("status", "unknown")
    except Exception:
        return "unreadable"


def run_case(name, figure, baseline, skill, work):
    case_dir = work / name
    case_dir.mkdir(parents=True, exist_ok=True)
    data().to_csv(case_dir / "observations.csv", index=False)
    spec_path = case_dir / "viz_spec.json"
    spec_path.write_text(json.dumps(spec(figure), ensure_ascii=False, indent=2), encoding="utf-8")
    record = {}
    for label, resources in (("baseline_v1_0", baseline), ("skill_v1_1_0", skill)):
        output_dir = case_dir / label
        draw = execute([sys.executable, str(resources / "visualize.py"), "--spec", str(spec_path),
                        "--output-dir", str(output_dir)], case_dir)
        entry = {"visualize_exit": draw["exit"], "status": read_status(output_dir)}
        if draw["exit"] == 0:
            verified = execute([sys.executable, str(resources / "verify_visualization.py"), "--output-dir",
                                str(output_dir), "--report", str(output_dir / "verification.json")], case_dir)
            entry["verify_exit"] = verified["exit"]
            entry["verified"] = verified["exit"] == 0
        else:
            entry["verify_exit"] = None
            entry["verified"] = None
        record[label] = entry
    return record


def run_workflow_pair(baseline, skill, work):
    case_dir = work / "workflow"
    case_dir.mkdir(parents=True, exist_ok=True)
    data().to_csv(case_dir / "observations.csv", index=False)
    figure = {"id": "workflow", "type": "scatter", "x": "x", "y": "y"}
    spec_path = case_dir / "viz_spec.json"
    spec_path.write_text(json.dumps(spec(figure), ensure_ascii=False, indent=2), encoding="utf-8")
    (case_dir / "case.json").write_text(json.dumps({"case_id": "synthetic-ablation",
                                                    "output_contract": ["caption_path", "figure_map_path"]},
                                                   ensure_ascii=False), encoding="utf-8")
    (case_dir / "task.md").write_text("SYNTHETIC workflow ablation only.\n", encoding="utf-8")

    def run_sequence(resources, mode):
        output_dir = case_dir / mode
        if mode == "baseline":
            commands = [
                [sys.executable, str(resources / "harbor_case.py"), "inspect", "--case", str(case_dir / "case.json"),
                 "--task", str(case_dir / "task.md"), "--out", str(case_dir / "baseline_context.json")],
                [sys.executable, str(resources / "visualize.py"), "--spec", str(spec_path), "--output-dir", str(output_dir)],
                [sys.executable, str(resources / "verify_visualization.py"), "--output-dir", str(output_dir),
                 "--report", str(output_dir / "verification.json")],
                [sys.executable, str(resources / "harbor_case.py"), "finalize", "--case", str(case_dir / "case.json"),
                 "--task", str(case_dir / "task.md"), "--output-dir", str(output_dir)],
            ]
        else:
            commands = [
                [sys.executable, str(resources / "run_workflow.py"), "inspect", "--case", str(case_dir / "case.json"),
                 "--task", str(case_dir / "task.md"), "--out", str(case_dir / "skill_context.json")],
                [sys.executable, str(resources / "run_workflow.py"), "run", "--spec", str(spec_path),
                 "--output-dir", str(output_dir), "--case", str(case_dir / "case.json"),
                 "--task", str(case_dir / "task.md")],
            ]
        runs = [execute(cmd, case_dir) for cmd in commands]
        result_path = output_dir / "result.json"
        result = json.loads(result_path.read_text(encoding="utf-8-sig")) if result_path.is_file() else {}
        return {"subprocess_calls": len(commands), "all_exit_zero": all(r["exit"] == 0 for r in runs),
                "exits": [r["exit"] for r in runs], "status": result.get("status"),
                "contract_complete": result.get("contract_complete")}

    return {"baseline_v1_0": run_sequence(baseline, "baseline"), "skill_v1_1_0": run_sequence(skill, "skill")}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", default=str(DEFAULT_BASELINE))
    parser.add_argument("--skill", default=str(DEFAULT_SKILL))
    parser.add_argument("--report", default=str(HERE / "results" / "ablation_v1_0_vs_v1_1.json"))
    args = parser.parse_args(argv)
    baseline, skill = Path(args.baseline).resolve(), Path(args.skill).resolve()
    with tempfile.TemporaryDirectory(prefix="viz-ablation-") as td:
        work = Path(td)
        cases = {
            "advisory_facet": run_case(
                "advisory_facet",
                {"id": "advisory", "type": "scatter", "x": "x", "y": "y", "facet": "grp", "x_label": "X",
                 "export": {"width_mm": 75, "height_mm": 82, "dpi": 300}},
                baseline, skill, work),
            "count_bar": run_case(
                "count_bar",
                {"id": "counts", "type": "grouped_bar", "x": "xcat", "statistic": "count"},
                baseline, skill, work),
            "ols_trend": run_case(
                "ols_trend",
                {"id": "fit", "type": "scatter", "x": "x", "y": "y", "trend": {"method": "ols"}},
                baseline, skill, work),
        }
        workflow = run_workflow_pair(baseline, skill, work)
    report = {
        "probe": "engineering ablation of released v1.0.0 code vs current v1.1.0 Skill",
        "official_base_agent_comparison": False,
        "official_score_claim": None,
        "synthetic_only": True,
        "environment": {"python": platform.python_version(), "platform": platform.system()},
        "baseline": {"version": "1.0.0", "source": "benchmark/baseline_v1_0/resources"},
        "skill": {"version": "1.1.0", "source": "resources"},
        "cases": cases,
        "workflow": workflow,
        "measured_deltas": {
            "advisory_facet_false_partial": {
                "baseline": cases["advisory_facet"]["baseline_v1_0"]["status"],
                "skill": cases["advisory_facet"]["skill_v1_1_0"]["status"],
            },
            "new_chart_capability_cases": {
                "baseline_passed": sum(cases[k]["baseline_v1_0"]["visualize_exit"] == 0 for k in ("count_bar", "ols_trend")),
                "skill_passed": sum(cases[k]["skill_v1_1_0"]["visualize_exit"] == 0 for k in ("count_bar", "ols_trend")),
                "total": 2,
            },
            "workflow_subprocess_calls": {
                "baseline": workflow["baseline_v1_0"]["subprocess_calls"],
                "skill": workflow["skill_v1_1_0"]["subprocess_calls"],
                "reduction": workflow["baseline_v1_0"]["subprocess_calls"] - workflow["skill_v1_1_0"]["subprocess_calls"],
            },
        },
    }
    report_path = Path(args.report)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"report": str(report_path.resolve()), "measured_deltas": report["measured_deltas"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
