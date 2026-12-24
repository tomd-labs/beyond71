"""Command line entry point; run python3 -m project71 --help."""
from argparse import ArgumentParser
import json
from pathlib import Path
from .core import experiment

def main():
    parser = ArgumentParser(description="Compare static and experience-adaptive decision policies in a synthetic environment.")
    parser.add_argument("--steps", type=int, default=71, help="decisions per trial")
    parser.add_argument("--trials", type=int, default=100, help="number of independent trial seeds")
    parser.add_argument("--seed", type=int, default=71, help="first deterministic seed")
    parser.add_argument("--window", type=int, default=24, help="context-specific observation memory length")
    parser.add_argument("--exploration", type=float, default=.25, help="UCB exploration multiplier")
    parser.add_argument("--stationary", action="store_true", help="disable the hidden regime change")
    parser.add_argument("--trace", action="store_true", help="include every alternative and selected outcome in report")
    parser.add_argument("--output", type=Path, help="write full JSON experiment report to this path")
    args = parser.parse_args()
    try:
        result = experiment(range(args.seed, args.seed + args.trials), args.steps, not args.stationary,
                            args.window, args.exploration, args.trace)
    except ValueError as e:
        parser.error(str(e))
    print(json.dumps(result["summary"], indent=2))
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(f"Full report: {args.output}")

if __name__ == "__main__":
    main()
