"""Render one aggregate simulate-stage5 JSON report to offline HTML on stdout."""

import argparse
import json
import sys
from decimal import Decimal
from html import escape

from sentbench.artifacts import digest
from sentbench.capacity import Capacity, assess
from sentbench.planning import Plan
from sentbench.registry import load_config

HEADER = """<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Stage {stage} | SentBench</title>
<style>
body{font:16px/1.5 system-ui;color:#163139;background:#f2f6f6;max-width:1100px;margin:3rem auto;padding:0 1rem}
h1,h2{line-height:1.2}h2{margin-top:2rem}p{max-width:82ch}
section{background:white;padding:1rem;border:1px solid #cddede;border-radius:12px;overflow:auto}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;text-align:left}
td,th{padding:.6rem;border-bottom:1px solid #e3eeee;vertical-align:top}
small{display:block;color:#456168}code{overflow-wrap:anywhere}
span{display:block;height:6px;width:6rem;background:#e3eeee;border-radius:4px}
i{display:block;height:100%;background:#08776b;border-radius:4px}
strong{color:#934014}
</style><body><main><small>SENTBENCH &nbsp; / &nbsp; STAGE {stage}</small>
<h1>How much can the design detect?</h1>
<p><strong>Synthetic planning only.</strong> Each row summarizes repeated hypothetical studies.
No human labels, model predictions or test scores entered the simulation.</p>"""


def bar(x):
    if x is None:
        return "Unavailable"
    return f"{x:.1%}<span><i style='width:{min(x, 1):.2%}'></i></span>"


def frequency(item):
    if item is None:
        return "Unavailable"
    lo, hi = item["wilson95"]
    return bar(item["rate"]) + f"<small>{lo:.1%} to {hi:.1%}</small>"


def staffing(result, capacity):
    report = assess(capacity, result)
    probability = Decimal(str(capacity.min_joint_budget_probability))
    percentile = f"{(probability * 100).normalize():f}"
    print("<h2>Hours to budget for two readers</h2>")
    print(f"<p>{escape(capacity.assumptions)}</p>")
    print(
        "<p>Each row includes every submitted attempt. A and B each do both validation "
        "passes. The coordinator column combines evidence review, adjudication and "
        "administration. The diagnostic writer must be independent of the two readers "
        "and the adjudicator. The total person-hour budget at "
        f"P{percentile} covers at least {percentile}% of simulated workloads "
        "under the assumptions for that row.</p>"
        "<section><table><thead><tr><th>Texts</th><th>Effort</th><th>A</th><th>B</th>"
        f"<th>Writer</th><th>Coordinator</th><th>Mean total</th><th>P{percentile} total</th>"
        "</tr></thead><tbody>"
    )
    for row in report["designs"]:
        for name, effort in row["workload"].items():
            roles = {k: sum(v.values()) for k, v in effort["mean_task_hours"].items()}
            coordinator = roles["evidence"] + roles["adjudicator"] + roles["administration"]
            print(
                f"<tr><th>{row['submitted_texts']:,}</th><td>{escape(name)}</td>"
                f"<td>{roles['reviewer_a']:.1f}</td><td>{roles['reviewer_b']:.1f}</td>"
                f"<td>{roles['author']:.1f}</td><td>{coordinator:.1f}</td>"
                f"<td>{effort['mean_person_hours']:.1f}</td>"
                f"<td>{effort['marginal_budget_quantile_hours']['total']:.1f}</td></tr>"
            )
    print("</tbody></table></section>")
    if not report["full_simulation_resolution"]:
        print(
            "<p><strong>Preliminary screen.</strong> Selection requires at least 2,000 "
            "studies per scenario, 10,000 bootstrap draws and confirmed capacity. "
            "No allocation is approved.</p>"
        )
    print(
        f"<small>Workload seed {capacity.workload_seed} · "
        f"{capacity.workload_replicates:,} replicates · {escape(capacity.name)}</small>"
    )


def render(result, capacity=None):
    plan = Plan.model_validate(result["config"])
    if digest(plan.model_dump()) != result["config_digest"]:
        raise ValueError("Inconsistent simulation configuration")
    print(HEADER.replace("{stage}", "5 F3" if plan.name.startswith("stage5-f3") else "5E"))
    print(
        f"<p>{escape(plan.name)} · {plan.replicates:,} studies per scenario · "
        f"{plan.draws:,} bootstrap draws per supported study</p>"
    )
    if capacity is not None:
        staffing(result, capacity)
    print(
        "<p>C1: equal-domain macro-F1 difference. C2: sarcasm interaction. "
        "C3: implicit complaint interaction. Both interactions measure how much more "
        "negative recall drops in informal language relative to literal complaints. "
        "Power and precision include unsupported studies as failures. Interval widths "
        "and coverage use supported studies only. Ranges show 95% Wilson intervals "
        "for Monte Carlo rates. All bars use a 0–100% scale.</p>"
    )
    print(
        f"<p>Proposed targets: {plan.power:.0%} power and {plan.precision_probability:.0%} "
        f"probability of support with half-width at most {plan.half_width[0]:.1%} for C1, "
        f"{plan.half_width[1]:.1%} for C2 and {plan.half_width[2]:.1%} for C3. "
        "Large null rejection rates make apparent power unreliable.</p>"
    )
    for row in result["designs"]:
        d = row["design"]
        print(
            f"<h2>{row['submitted_texts']} submitted texts · "
            f"{row['first_pass_person_hours']:.2f} first-pass person-hours</h2>"
            f"<p>{d['per_domain']} natural comments per domain · {d['families']} family "
            f"attempts · {d['controls']} praise controls. Time excludes writing, "
            "validation and adjudication.</p><section><table><thead><tr>"
            "<th>Scenario</th><th>Effect</th><th>Supported</th><th>Power or false positive</th>"
            "<th>Mean half-width</th><th>Support + precision</th><th>Coverage</th>"
            "</tr></thead><tbody>"
        )
        for study in row["studies"]:
            for key, c in study["contrasts"].items():
                metric = "power" if c["target"] else "false_positive"
                print(
                    f"<tr><th>{escape(study['scenario'])}<small>{escape(key)}</small></th>"
                    f"<td>{c['target']:+.1%}</td><td>{c['supported']}/{plan.replicates}</td>"
                    f"<td>{frequency(c[metric])}<small>{metric.replace('_', ' ')}</small></td>"
                    f"<td>{bar(c['mean_half_width'])}</td>"
                    f"<td>{frequency(c['support_and_precision'])}</td>"
                    f"<td>{frequency(c['conditional_coverage'])}</td></tr>"
                )
            fwer = study["familywise_false_positive"]
            if fwer:
                print(
                    "<tr><td colspan='7'><strong>Any false rejection "
                    f"({escape(study['scenario'])}): {fwer['count']}/{plan.replicates}</strong>"
                    " · family-wise target ≤5%"
                    + (f" · {frequency(fwer)}" if capacity is not None else "")
                    + "</td></tr>"
                )
        print("</tbody></table></section>")
    print(
        f"<p>Generator seed {plan.generator_seed} · bootstrap seed {result['bootstrap_seed']} "
        f"· NumPy {escape(result['numpy'])}</p><code>{result['config_digest']}</code></main></body></html>"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capacity", help="Optional workload config in configs/simulations.")
    args = parser.parse_args()
    config = load_config("simulations", args.capacity, Capacity) if args.capacity else None
    render(json.load(sys.stdin), config)
