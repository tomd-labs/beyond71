"""Self-contained, accessible HTML and SVG reporting for paired experiments."""
from __future__ import annotations

from argparse import ArgumentParser
from html import escape
from math import isfinite
from pathlib import Path
from statistics import mean, median

from .core import experiment
from .intuition import run_intuition


def paired_summary(result: dict) -> dict:
    """Statistics of within-seed differences, never differences of unpaired runs."""
    pairs = []
    for episode in result["episodes"]:
        delta = round(episode["adaptive"]["mean_utility"] - episode["fixed"]["mean_utility"], 5)
        pairs.append((episode["seed"], delta))
    if not pairs:
        raise ValueError("a report requires at least one episode")
    deltas = [delta for _, delta in pairs]
    return {
        "pairs": pairs,
        "mean": mean(deltas),
        "median": median(deltas),
        "min": min(deltas),
        "max": max(deltas),
        "wins": sum(d > 0 for d in deltas),
        "ties": sum(d == 0 for d in deltas),
        "losses": sum(d < 0 for d in deltas),
    }


def build_benchmarks(*, seed: int = 71, trials: int = 100, steps: int = 71,
                     long_steps: int = 200, window: int = 24, exploration: float = .25) -> list[dict]:
    if trials < 1 or steps < 2 or long_steps < 2 or window < 1:
        raise ValueError("trials/window must be positive and steps must be at least two")
    if exploration < 0 or not isfinite(exploration):
        raise ValueError("exploration must be finite and nonnegative")
    cases = (
        ("drift", f"{steps}-step drift", steps, True),
        ("stationary", f"{steps}-step stationary control", steps, False),
        ("long", f"{long_steps}-step drift", long_steps, True),
    )
    # Each pair uses matching seeds; the three different scenario families are
    # compared on their own merits, not treated as independent evidence.
    return [
        {"id": ident, "name": label, "result": experiment(range(seed, seed + trials),
             steps=horizon, drift=drift, window=window, exploration=exploration)}
        for ident, label, horizon, drift in cases
    ]


def signed(value: float) -> str:
    return f"{value:+.5f}"


def render_overview_svg(benchmarks: list[dict]) -> str:
    """A compact SVG for README preview; all bars use the same 0–1 utility scale."""
    if not benchmarks:
        raise ValueError("a report requires at least one benchmark")
    height = 100 + 97 * len(benchmarks)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 {height}" '
             'role="img" aria-labelledby="title desc">',
             '<title id="title">Beyond71 — paired benchmark overview</title>',
             '<desc id="desc">Fixed and adaptive mean utilities on the same zero-to-one scale. '
             'Labels give the exact values and paired adaptive wins. Stationary control tests the cost of exploration.</desc>',
             '<rect width="100%" height="100%" rx="12" fill="#0b1220"/>',
             '<g font-family="system-ui,-apple-system,sans-serif">',
             '<text x="24" y="31" fill="#f1f5f9" font-size="21" font-weight="700">Beyond71 | paired benchmark</text>',
             '<text x="24" y="54" fill="#b6c3d5" font-size="13">Synthetic net utility (0–1) • higher is better</text>',
             '<rect x="24" y="66" width="12" height="12" rx="2" fill="#ffad61"/>',
             '<text x="42" y="77" fill="#d7e1ee" font-size="12">Fixed</text>',
             '<rect x="113" y="66" width="12" height="12" rx="2" fill="#72d6cc"/>',
             '<text x="131" y="77" fill="#d7e1ee" font-size="12">Adaptive</text>']
    for i, bench in enumerate(benchmarks):
        y = 100 + 97 * i
        result = bench["result"]
        fixed, adaptive = (result["summary"][name]["mean_utility"] for name in ("fixed", "adaptive"))
        stats = paired_summary(result)
        n = len(stats["pairs"])
        parts.append(f'<text x="24" y="{y + 12}" fill="#f1f5f9" font-size="14" font-weight="600">{escape(bench["name"])}</text>')
        parts.append(f'<text x="776" y="{y + 12}" fill="#b6c3d5" font-size="12" text-anchor="end">Adaptive wins: {stats["wins"]}/{n}</text>')
        for offset, value, color in ((22, fixed, "#ffad61"), (49, adaptive, "#72d6cc")):
            # The unfilled track is exactly one unit wide in all scenarios.
            parts.append(f'<rect x="24" y="{y + offset}" width="660" height="16" rx="4" fill="#263347"/>')
            parts.append(f'<rect x="24" y="{y + offset}" width="{660 * value:.2f}" height="16" rx="4" fill="{color}"/>')
            parts.append(f'<text x="776" y="{y + offset + 13}" fill="#f1f5f9" font-size="13" text-anchor="end">{value:.5f}</text>')
    parts.append("</g></svg>")
    return "".join(parts)


def render_delta_svg(stats: dict) -> str:
    """A signed, sorted strip plot with a common symmetric scale per panel."""
    pairs = sorted(stats["pairs"], key=lambda pair: (pair[1], pair[0]))
    limit = max(.01, max(abs(v) for _, v in pairs))
    # A zero-centered scale displays positive and negative values symmetrically.
    padding, mid = 46, 400
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 126" '
             'role="img" aria-label="Sorted paired deltas. Left: fixed wins. Right: adaptive wins.">'
             '<g font-family="system-ui,-apple-system,sans-serif">',
             '<rect x="28" y="20" width="744" height="70" rx="8" fill="#eef2f7"/>',
             '<line x1="400" y1="14" x2="400" y2="98" stroke="#475569" stroke-dasharray="5 4"/>']
    for i, (seed, delta) in enumerate(pairs):
        x = mid + (delta / limit) * (mid - padding)
        # Stacking across ten rows separates otherwise overlapping points.
        y = 27 + (i % 10) * 6.1
        color = "#087e78" if delta > 0 else ("#b54d1f" if delta < 0 else "#64748b")
        parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3.1" fill="{color}" opacity=".8">'
                     f'<title>Seed {seed}: {signed(delta)}</title></circle>')
    parts.extend((f'<text x="{padding}" y="111" fill="#334155" font-size="13">−{limit:.3f}</text>',
                  '<text x="400" y="111" text-anchor="middle" fill="#334155" font-size="13">0</text>',
                  f'<text x="{800-padding}" y="111" text-anchor="end" fill="#334155" font-size="13">+{limit:.3f}</text>',
                  '</g></svg>'))
    return "".join(parts)


def _detail_table(result: dict) -> str:
    rows = []
    for episode in result["episodes"]:
        fixed = episode["fixed"]["mean_utility"]
        adaptive = episode["adaptive"]["mean_utility"]
        delta = round(adaptive - fixed, 5)
        rows.append(f'<tr><th scope="row">{episode["seed"]}</th><td>{fixed:.5f}</td>'
                    f'<td>{adaptive:.5f}</td><td>{signed(delta)}</td></tr>')
    return ('<details><summary>View all paired trials</summary><div class="table-scroll">'
            '<table><caption>Per-seed mean utilities</caption><thead><tr><th scope="col">Seed</th>'
            '<th scope="col">Fixed</th><th scope="col">Adaptive</th><th scope="col">Adaptive − fixed</th>'
            '</tr></thead><tbody>' + "".join(rows) + '</tbody></table></div></details>')


def _panel(bench: dict) -> str:
    result = bench["result"]
    config = result["configuration"]
    summary, stats = result["summary"], paired_summary(result)
    fixed, adaptive = summary["fixed"], summary["adaptive"]
    n = len(stats["pairs"])
    # This interpretation is computed only from the displayed scenario and
    # results; changing the experiment cannot leave a hard-coded victory claim.
    if stats["mean"] > 0:
        interpretation = "The adaptive policy has higher mean utility on these paired seeds."
    elif stats["mean"] < 0:
        interpretation = "The fixed policy has higher mean utility on these paired seeds."
    else:
        interpretation = "The two policies have the same mean utility on these paired seeds."
    if not config["drift"]:
        interpretation += " This stationary control measures the cost of exploring when the fixed policy is already optimal."
    metrics = []
    for label, key in (("Mean utility (higher is better)", "mean_utility"),
                       ("First-half utility", "first_half_utility"),
                       ("Second-half utility", "second_half_utility"),
                       ("Mean regret (lower is better)", "mean_regret"),
                       ("Mean distinct actions (descriptive)", "distinct_actions")):
        metrics.append(f'<tr><th scope="row">{label}</th><td>{fixed[key]:.5f}</td><td>{adaptive[key]:.5f}</td></tr>')
    return f'''<section class="panel" id="{escape(bench["id"], quote=True)}">
      <h2>{escape(bench["name"])}</h2>
      <p>{escape(interpretation)}</p>
      <div class="stats">
        <div><span>Mean paired delta</span><strong>{signed(stats["mean"])}</strong></div>
        <div><span>Median paired delta</span><strong>{signed(stats["median"])}</strong></div>
        <div><span>Adaptive wins</span><strong>{stats["wins"]}/{n}</strong></div>
        <div><span>Fixed wins · ties</span><strong>{stats["losses"]} · {stats["ties"]}</strong></div>
      </div>
      <div class="chart"><h3>Each point = one matched seed</h3>
        {render_delta_svg(stats)}<p class="chart-caption">Negative differences favor the fixed policy; positive differences favor adaptive. Each panel uses its own symmetric delta scale. Range {signed(stats["min"])} to {signed(stats["max"])}.</p>
      </div>
      <div class="table-scroll"><table><caption>Policy averages</caption><thead><tr>
      <th scope="col">Metric</th><th scope="col">Fixed</th><th scope="col">Adaptive</th>
      </tr></thead><tbody>{"".join(metrics)}</tbody></table></div>
      <p class="small">Configuration: {config["steps"]} steps, {n} matched seeds, drift={str(config["drift"]).lower()}, W={config["window"]}, β={config["exploration"]}.</p>
      {_detail_table(result)}
    </section>'''



def _intuition_panel(seed: int) -> str:
    result = run_intuition(seed=seed, capture_experience=True)
    rows = []
    def metric(value):
        return "unknown" if value is None else f"{value:.5f}"
    for name, probe in result["probes"].items():
        for item in probe["alternatives"]:
            mark = " (selected)" if probe["selected_action"] == item["action"] else ""
            rows.append(f'<tr><th scope="row">{escape(name)}</th><td>{escape(item["action"] + mark)}</td>'
                f'<td>{item["observations"]}</td><td>{metric(item["estimated_benefit"])}</td>'
                f'<td>{metric(item["estimated_hazard"])}</td><td>{metric(item["estimated_utility"])}</td>'
                f'<td>{metric(item["uncertainty"])}</td></tr>')
    replay = result["experience_replay"]
    recorded = sum(row["observations"] for row in replay["evidence"]["simulated"])
    choice = "different" if result["context_dependent_choice"] else "identical"
    return f'''<section class="notes" id="intuition"><h2>Contextual intuition</h2>
<p>Inspired by learning that the same phenomenon can be harmful or useful in different situations.
This is a unitless symbolic experiment, not a physical model or practical instruction.
After {result["configuration"]["steps"]} synthetic interactions, the policy selects {choice}
actions for the two contexts. The table shows actual learned estimates and remaining uncertainty.</p>
<div class="table-scroll"><table><caption>Contextual experience probe (seed {seed})</caption>
<thead><tr><th scope="col">Context</th><th scope="col">Option</th><th scope="col">Evidence</th>
<th scope="col">Benefit</th><th scope="col">Hazard</th><th scope="col">Utility</th>
<th scope="col">Uncertainty</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>
<p><strong>Experience JSON replay:</strong> {recorded} recorded simulation events;
{replay["hypotheses_excluded"]} imagined hypotheses excluded from evidence;
zero external observations. The model's hypothetical alternatives remain proposals, not facts.</p>
<p class="small">This models a context-sensitive decision policy, not biological instincts or consciousness.</p></section>'''


def render_html(benchmarks: list[dict]) -> str:
    if not benchmarks:
        raise ValueError("a report requires at least one benchmark")
    nav = "".join(f'<a href="#{escape(b["id"], quote=True)}">{escape(b["name"])}</a>' for b in benchmarks)
    panels = "".join(_panel(b) for b in benchmarks)
    overview = render_overview_svg(benchmarks)
    intuition = _intuition_panel(benchmarks[0]["result"]["configuration"]["seeds"][0])
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="Beyond71 paired synthetic policy benchmark">
<title>Beyond71 — Benchmark report</title>
<style>
:root{{--ink:#172338;--muted:#425571;--bg:#f1f5f9;--line:#d4dfe9;--white:#fff}}
*{{box-sizing:border-box}} html{{scroll-behavior:smooth}} body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 system-ui,-apple-system,sans-serif}}
main{{max-width:940px;padding:24px;margin:auto}} header{{padding:26px 0 14px}} h1,h2,h3,strong{{line-height:1.2}}
h1{{font-size:clamp(34px,6vw,66px);letter-spacing:-.06em;margin:0}} h2{{font-size:clamp(24px,4vw,32px);letter-spacing:-.035em;margin:0 0 12px}} h3{{font-size:16px}}
.kicker{{color:#087e78;font-weight:700;text-transform:uppercase;letter-spacing:.14em;font-size:12px}} .lead{{font-size:17px;max-width:740px;color:var(--muted)}}
nav{{display:flex;flex-wrap:wrap;gap:9px;margin:16px 0}} nav a{{background:var(--white);border:1px solid var(--line);border-radius:30px;padding:7px 15px;color:var(--ink);text-decoration:none;font-weight:600}}
a:focus-visible,summary:focus-visible{{outline:3px solid #087e78;outline-offset:3px}} .panel,.notes{{border:1px solid var(--line);border-radius:16px;padding:clamp(16px,4vw,30px);margin:20px 0;background:var(--white)}}
svg{{width:100%;height:auto;display:block}} .stats{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:18px 0}} .stats div{{background:#f4f7fa;border-radius:10px;padding:13px;overflow-wrap:anywhere}}
.stats span{{color:var(--muted);font-size:12px;display:block;margin:0 0 8px}} .stats strong{{font-size:clamp(16px,2.8vw,23px);font-variant-numeric:tabular-nums}}
.chart{{border-bottom:1px solid var(--line);padding:0 0 14px;margin-bottom:12px}} .chart-caption,.small{{font-size:12px;color:var(--muted)}}
.table-scroll{{overflow-x:auto}} table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}} caption{{text-align:left;font-weight:700;margin:10px 0}}
th,td{{padding:9px 12px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}} th:first-child,td:first-child{{text-align:left}} thead th{{background:#f4f7fa}}
tbody th{{font-weight:500}} details{{margin-top:16px}} summary{{cursor:pointer;font-weight:700;color:#087e78}} footer{{padding:12px 0 30px;color:var(--muted);font-size:12px}}
@media(max-width:600px){{main{{padding:12px}}.stats{{grid-template-columns:repeat(2,minmax(0,1fr))}}th,td{{padding:7px 9px}}}}
@media print{{body{{background:#fff}}nav{{display:none}}.panel{{break-inside:avoid}}}}
</style></head><body><main>
<header><div class="kicker">Research prototype · v0.2</div><h1>Beyond71</h1><p class="lead"><strong>Intelligence Through Experience.</strong><br>
A paired comparison of static rules and an experience-adaptive policy in a synthetic environment. This report measures a bounded simulation, not human intelligence or real-world performance.</p>
<nav aria-label="Benchmark sections">{nav}<a href="#intuition">Contextual intuition</a><a href="#notes">Methods &amp; limits</a></nav></header>
<section aria-label="Benchmark overview">{overview}</section>
{panels}
{intuition}
<section class="notes" id="notes"><h2>Methods &amp; limits</h2>
<ul><li>Both policies in each pair use the same seed, observable contexts and precomputed action noise. No real or private data is present.</li>
<li>Fixed is optimal under the initial regime. When the hidden mapping changes, it does not adapt. Adaptive estimates utility from recent selected outcomes only.</li>
<li>The stationary control is intentionally retained: learning and exploration are not universally beneficial.</li>
<li>All utility scales are synthetic (0–1). Regret is an evaluator-only oracle metric. Paired deltas, win counts, and medians are descriptive statistics, not generalizable claims or confidence intervals.</li>
<li>Default parameters were selected during a small development sweep using different seeds. This report can be regenerated with different settings; results may change.</li></ul>
<p>Reproduce using <code>python3 -m project71.report --output reports/benchmark.html</code>. All computation and rendering run locally with Python's standard library; no network requests or JavaScript are required.</p></section>
<footer>Beyond71 • one experiment, testable assumptions, transparent limitations.</footer></main></body></html>'''


def main() -> None:
    parser = ArgumentParser(description="Generate a local standalone Beyond71 benchmark report.")
    parser.add_argument("--output", type=Path, default=Path("reports/benchmark.html"))
    parser.add_argument("--svg", type=Path, help="also write a README-ready SVG overview")
    parser.add_argument("--seed", type=int, default=71)
    parser.add_argument("--trials", type=int, default=100)
    parser.add_argument("--steps", type=int, default=71)
    parser.add_argument("--long-steps", type=int, default=200)
    parser.add_argument("--window", type=int, default=24)
    parser.add_argument("--exploration", type=float, default=.25)
    args = parser.parse_args()
    try:
        benchmarks = build_benchmarks(seed=args.seed, trials=args.trials, steps=args.steps,
            long_steps=args.long_steps, window=args.window, exploration=args.exploration)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(render_html(benchmarks), encoding="utf-8")
        if args.svg:
            args.svg.parent.mkdir(parents=True, exist_ok=True)
            args.svg.write_text(render_overview_svg(benchmarks), encoding="utf-8")
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(f"HTML report: {args.output}")
    if args.svg:
        print(f"SVG overview: {args.svg}")


if __name__ == "__main__":
    main()
