"""Render one aggregate simulate-stage5 JSON report to offline HTML on stdout."""

import json
import sys
from html import escape

from sentbench.artifacts import digest
from sentbench.planning import Plan

HEADER = """<!doctype html>
<html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Stage 5E | SentBench</title>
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
</style><body><main><small>SENTBENCH &nbsp; / &nbsp; STAGE 5E</small>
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


def render(result):
    plan = Plan.model_validate(result["config"])
    if digest(plan.model_dump()) != result["config_digest"]:
        raise ValueError("Inconsistent simulation configuration")
    print(HEADER)
    print(
        f"<p>{escape(plan.name)} · {plan.replicates:,} studies per scenario · "
        f"{plan.draws:,} bootstrap draws per supported study</p>"
    )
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
                    " · family-wise target ≤5%</td></tr>"
                )
        print("</tbody></table></section>")
    print(
        f"<p>Generator seed {plan.generator_seed} · bootstrap seed {result['bootstrap_seed']} "
        f"· NumPy {escape(result['numpy'])}</p><code>{result['config_digest']}</code></main></body></html>"
    )


if __name__ == "__main__":
    render(json.load(sys.stdin))
