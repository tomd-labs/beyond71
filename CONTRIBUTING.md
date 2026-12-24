# Contributing to Beyond71

Beyond71 welcomes research ideas, reproducible bug reports, and focused proposals for experiments. Start with [the roadmap](docs/roadmap.md) for concrete starter tasks.

## Local development

- Use Python 3.10+ and synthetic fixtures. No runtime dependencies or credentials are required.
- Run `python3 -m unittest discover -s tests -v`.
- Reproduce the visual report with `python3 -m project71.report --output reports/benchmark.html --svg reports/benchmark.svg`.
- Validate and replay the example with `python3 -m project71.experience examples/experience-v1.json`.

## Scientific integrity

When proposing an algorithm change, describe the hypothesis, matched comparator, held-out seeds and scenarios, cost of exploration, and negative results. Do not tune and evaluate on the same set without labeling it as development evidence. Keep the stationary control visible; don't claim that synthetic improvements imply general intelligence.

An imagined event is not confirmed experience. If testing a hypothesis, record what was actually executed, with context and provenance. Keep simulated and externally observed evidence separate. Avoid personal data and unsafe experiments.

The project code and documentation use the [MIT License](LICENSE). Respect the separate rights and licenses of third-party materials; this license does not authorize any use or disclosure of real personal data.


## Community design references

Beyond71 borrows *design practices*, not code or wording, from prominent GitHub projects:

| Reference | Practice applied here |
|---|---|
| [build-your-own-x](https://github.com/codecrafters-io/build-your-own-x) | Learn by building small, runnable milestones and checking results. |
| [awesome](https://github.com/sindresorhus/awesome) | Curate useful related resources so contributors can orient themselves. |
| REA | State a distinctive problem clearly and provide a demonstrable prototype. This is a design reference only; no claim about its implementation or functionality. |
| [public-apis](https://github.com/public-apis/public-apis) | Create structured, browsable references, such as the versioned experience schema. |
| [freeCodeCamp](https://github.com/freeCodeCamp/freeCodeCamp) | Provide accessible progressive learning and a welcoming path for contributors. |

These references inspire our community-facing organization. Stars and popularity do not establish that any one practice caused a project's success.

Start with the [experiment challenge](docs/experiment-challenge.md) and [research roadmap](docs/roadmap.md). Contributions should be useful even when the results do not support the original hypothesis.
