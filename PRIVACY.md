# Privacy and research-data boundaries

Beyond71 is an open research prototype from [TOMD Labs](https://tomdlabs.com/research/beyond71/). This note describes the repository and its documented experiments, not the privacy terms of GitHub, visiting external websites, or model providers.

## Public synthetic research

- Published simulation fixtures, benchmark traces and CASE 02 scenarios are synthetic or fictional; they are not datasets of customers, financial accounts or private conversations.
- The core Python experiments run locally with Python 3.10+ and no external runtime dependencies, account or API keys. The browser demo and Experiment Studio run deterministic simulations in the browser without a backend or external simulation API. Their JSON exports are designed for local reproducibility; downloading a file does not submit it to the lab.
- A hosted page is still delivered by a hosting service. GitHub may process normal access and account metadata under its own [privacy statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement). Following external links leaves this project's documented experiment boundary.
- The [model-response evaluation protocol](docs/dialogue-model-evaluation.md) is provider-neutral and runs offline for fixtures, preparation, mock responses and scoring. An operator choosing an external model service is responsible for that service's data handling, authorization and terms. Do not submit real customer or personal content to external providers as part of the public benchmark.

## What not to publish

Git commits, issues, discussions, pull requests, workflow logs, artifacts and forks may be public or copied. Before submitting anything, inspect all text, attachments, history, metadata and generated outputs. Do not include:

- passwords, API tokens, session cookies, private keys, configuration secrets or authentication codes;
- personal identities, addresses, payment details, health or customer records, identifiable screenshots or private conversation transcripts;
- confidential proprietary information, datasets without permission, or third-party material without suitable rights.

Use invented cases, minimal synthetic examples, abstract IDs and necessary reproducibility metadata. Keep gold labels and evaluator-only plans separate from model-facing requests. Review generated output before making it public; a file named private-plan.json is not automatically private.

Keep original outputs on your own system unless sharing is intentional. If using a provider, share only the synthetic model input required for the approved experiment. Do not connect real accounts, issue transactions, contact real individuals or run real-world actions merely because a synthetic fixture describes them.

## Reporting a privacy issue

If you suspect unintended disclosure or an unsafe data-handling behavior, contact [info@tomdlabs.com](mailto:info@tomdlabs.com) privately and refer to the [security policy](SECURITY.md). Identify the affected path or commit and describe the issue without reproducing exposed personal information or credentials. Where a credential is involved, its owner should revoke or rotate it promptly through the issuing service; removing it from the latest commit alone does not remove historical copies.

The project does not claim anonymity, a particular retention period, a guarantee of removal from copies controlled by others, legal compliance certification or production-grade confidentiality. Treat the prototype and all public contributions accordingly.

See also [contribution guidance](CONTRIBUTING.md) and the [research overview](https://tomdlabs.com/research/beyond71/).
