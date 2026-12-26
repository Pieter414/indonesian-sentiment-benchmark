# /// script
# requires-python = ">=3.11"
# dependencies = ["markdown-it-py==4.3.0", "matplotlib==3.11.2"]
# ///
"""Check the blog against the public benchmark tables and render it offline."""

import argparse
import io
import re
from html import escape
from string import Template

from markdown_it import MarkdownIt
from research_status import ROOT, read_record


def rows(text, heading):
    _, found, section = text.partition(f"## {heading}\n")
    if not found:
        raise ValueError(f"Missing section: {heading}")
    section = section.split("\n## ", 1)[0]
    lines = [line for line in section.splitlines() if line.startswith("|")]
    return [[cell.strip() for cell in line[1:-1].split("|")] for line in lines[2:]]


def check_results(post, track_a, track_b):
    binary = rows(track_b, "Binary label space")
    sizes = {row[0]: int(row[1]) for row in rows(track_b, "Primary macro-F1")}
    for source in ("IndoLEM", "PRDECT-ID"):
        if f"{sizes[source + ' official']:,} " not in post:
            raise ValueError(f"Check the {source} population size")
    scores = []
    for code, name in (("B03", "IndoBERTweet"), ("B04", "NusaBERT")):
        (indo,) = [row for row in binary if row[:2] == ["IndoLEM official", code]]
        (reviews,) = [row for row in binary if row[:2] == ["PRDECT-ID official", code]]
        scores.append([name, indo[3], indo[4]])
        correct, wrong = map(int, indo[6].split(" / "))
        decisions = f"**{name}** chose neutral {float(indo[2]):.2%}"
        counts = f"{correct:,} times out of {correct + wrong:,}, or {float(indo[7]):.2%}"
        if not any(decisions in line and counts in line for line in post.splitlines()):
            raise ValueError(f"Check the neutral decisions for {name}")
        rate = f"{float(reviews[2]):.2%}"
        if f"{name} picked neutral on {rate}" not in post and f"{name} on {rate}" not in post:
            raise ValueError(f"Check the PRDECT-ID rate for {name}")
        if code == "B03":
            (example,) = [line for line in post.splitlines() if line.startswith(f"> {name} ")]
            values = re.findall(r"\d+\.\d+%?", example)
            if values != [indo[3], indo[4], f"{float(indo[2]):.2%}"]:
                raise ValueError("Check the suggested reporting example")
    if rows(post, "The lead switched in all three runs") != scores:
        raise ValueError("Check the mean scores against the official IndoLEM results")

    # The paired gaps were computed before rounding the individual model scores.
    pairs = rows(track_b, "Exploratory binary gaps: IndoBERTweet minus NusaBERT")
    gaps = []
    for source in ("IndoLEM", "PRDECT-ID"):
        for rule, label in (
            ("unrestricted", "neutral allowed"),
            ("polarity_only", "forced choice"),
        ):
            (row,) = [r for r in pairs if r[:2] == [f"{source} official", rule]]
            mean, interval = row[3].split(" ", 1)
            interval, sd = interval.split(" / ")
            gaps.append(
                [f"{source}, {label}", mean.replace("-", "−"), interval.replace("-", "−"), sd]
            )
            seeds = [float(v) for v in row[2].split(", ")]
            if source == "IndoLEM":
                if len(seeds) != 3 or not all(
                    v < 0 if rule == "unrestricted" else v > 0 for v in seeds
                ):
                    raise ValueError("Review the ordering in each seed")
                if rule == "polarity_only" and f"{min(seeds):.4f} to {max(seeds):.4f}" not in post:
                    raise ValueError("Check the forced gap range")
            elif not -float(sd) < float(mean) < 0:
                raise ValueError("Review the PRDECT-ID seed noise claim")
    if rows(post, "How I checked the comparison") != gaps:
        raise ValueError("Check the paired gaps, intervals and seed SDs")
    ensemble = rows(track_a, "Ensemble gaps")
    for rule, label in (
        ("unrestricted", "with neutral allowed"),
        ("polarity only", "under forced choice"),
    ):
        (gap,) = [r[3] for r in ensemble if r[0] == f"IndoLEM official {rule}"]
        signed = re.sub(r"-?\d+\.\d+", lambda m: f"{float(m[0]):+.4f}", gap).replace("-", "−")
        if f"{signed} {label}" not in post:
            raise ValueError("Check the Nuansa comparison")
    return scores


def chart(scores):
    import matplotlib as mpl
    from matplotlib.figure import Figure

    mpl.rcParams.update({"svg.hashsalt": "sentiment-blog", "svg.fonttype": "none"})
    fig = Figure(figsize=(7, 4.6), facecolor="#f3f6f6")
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 1), ylim=(0.455, 0.91))
    ax.set_axis_off()
    ink, muted = "#172835", "#465a66"
    ax.text(0.045, 0.856, "IndoLEM · Fold 0", size=17, weight="bold", color=ink)
    ax.text(0.955, 0.856, "Mean macro-F1 · 3 runs", size=15, ha="right", color=muted)
    ax.hlines([0.834, 0.53], 0.045, 0.955, color="#bfccd2", lw=0.8)
    ax.vlines([0.32, 0.68], 0.55, 0.816, color="#bfccd2", lw=0.9, ls=":")
    for (name, left, right), color, marker, line in zip(
        scores, ["#006399", "#a64309"], ["o", "s"], ["-", "--"], strict=True
    ):
        a, b = float(left), float(right)
        ax.plot([0.32, 0.68], [a, b], color=color, lw=3, ls=line, marker=marker, ms=10)
        for x, y, label, align, column in [
            (0.29, a, left, "right", 1),
            (0.71, b, right, "left", 2),
        ]:
            direction = 1 if y == max(float(row[column]) for row in scores) else -1
            ax.text(
                x,
                y + direction * 0.006,
                label,
                color=color,
                ha=align,
                va="center",
                size=19,
                weight="bold",
            )
            ax.text(x, y + direction * 0.035, name, ha=align, va="center", color=ink, size=16)
    ax.text(0.045, 0.48, "Neutral allowed", size=17, weight="bold", color=ink)
    ax.text(0.955, 0.48, "Forced choice", size=17, ha="right", weight="bold", color=ink)
    output = {}
    for fmt, metadata in (("svg", {"Date": None}), ("png", {}), ("pdf", {"CreationDate": None})):
        buffer = io.BytesIO()
        fig.savefig(buffer, format=fmt, dpi=300, metadata=metadata)
        output[fmt] = buffer.getvalue()
    return output


def page(post, svg, template):
    md = MarkdownIt("commonmark", {"html": False}).enable("table")
    title, article = post.removeprefix("# ").split("\n", 1)
    intro, story = article.split("\n## ", 1)
    story, methods = story.split("\n## How I checked the comparison\n")
    methods, sources = methods.split("\n## Sources and credit\n")
    result = Template(template).substitute(
        title=escape(title),
        intro=md.render(intro),
        figure=svg[svg.index("<svg ") :].replace(" \n", "\n"),
        story=md.render("## " + story),
        methods=md.render(methods),
        sources=md.render(sources),
    )
    links = re.findall(r'<a href="([^"]*)"', result)
    if "<img " in result or any(not url.startswith("https://") for url in links):
        raise ValueError("Keep the chart embedded and use public HTTPS links")
    return result.encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare without writing files")
    args = parser.parse_args()
    post = read_record(ROOT, "research/public_blog.md")
    scores = check_results(
        post,
        read_record(ROOT, "research/track_a_v1_tables.md"),
        read_record(ROOT, "research/track_b_public_v1_tables.md"),
    )
    graphic = chart(scores)
    html = page(post, graphic["svg"].decode(), read_record(ROOT, "scripts/public_blog.html"))
    files = {
        "public_blog.html": html,
        "figures/neutral-choice.png": graphic["png"],
        "figures/neutral-choice.pdf": graphic["pdf"],
    }
    for name, content in files.items():
        path = ROOT / "research" / name
        if path.parent.is_symlink() or path.is_symlink():
            raise ValueError("Unexpected link in blog output")
        if args.check:
            if not path.is_file() or path.read_bytes() != content:
                raise SystemExit(f"Rebuild {name} and review the change")
        else:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(content)
    if args.check:
        print("Verified blog, scores and figures.")
    else:
        print("Built the offline blog and figures.")


if __name__ == "__main__":
    main()
