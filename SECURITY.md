# Security policy

Beyond71 is a public, MIT-licensed research prototype for reproducible synthetic experiments, not a production security-sensitive decision service. See the [research overview](https://tomdlabs.com/research/beyond71/) and [privacy and research-data boundaries](PRIVACY.md).

## Supported research versions

Security reports are reviewed against the active default branch and relevant current published releases. Pin the exact commit or release tag in a report: the package version declared on the active branch can differ from the latest tagged release.

| Version / snapshot | Security maintenance scope |
| --- | --- |
| Current `main` (active research development) | Primary target for investigation and fixes |
| Latest published release | Relevant supported issues are considered; upgrading to a newer fixed snapshot may be necessary |
| Older releases, historical commits and forks | Reproduction references; no separate maintenance or backport commitment |

Consult [releases](https://github.com/tomd-labs/beyond71/releases) for published snapshots. This is a best-effort research maintenance policy, not a warranty or service-level commitment. No fixed response time, patch schedule, bug bounty or independent security certification is promised.

## Report a security vulnerability privately

Email [info@tomdlabs.com](mailto:info@tomdlabs.com) with the subject **Beyond71 security report**. If GitHub offers a private vulnerability reporting option on the [Security page](https://github.com/tomd-labs/beyond71/security), you may use that instead.

Please provide:

- the affected commit SHA or version, path, environment and operating system;
- a concise description of the unintended behavior and likely impact;
- minimal reproducible steps using local synthetic inputs and sanitized output;
- any suggested mitigation, if known.

Do not publish active vulnerabilities, exploit instructions, private data or credentials in public issues, pull requests, discussions or workflow logs. Do not send actual secrets or third-party personal data by email. If sensitive material is essential to understanding a report, first describe its nature without transmitting it and coordinate an appropriate way to share it.

Maintainers can assess reproducibility, severity and affected versions, then coordinate mitigation and public disclosure where appropriate. Please allow time for that coordination before releasing vulnerability details. The [advisories page](https://github.com/tomd-labs/beyond71/security/advisories) is the public record of published repository advisories; its absence of entries is not proof that the project has no security weaknesses.

Ordinary research questions, benchmark limitations and non-sensitive bugs belong in the [issue tracker](https://github.com/tomd-labs/beyond71/issues), following [contribution guidance](CONTRIBUTING.md).

## Safe testing scope

Use a local checkout, synthetic fixtures, an isolated environment and least privilege. Keep testing limited to systems you own or are explicitly authorized to test. This policy does not authorize testing the live hosting service, GitHub infrastructure, third-party model providers, real accounts, or other contributors' devices or data. Do not perform destructive tests, denial of service, persistence, unauthorized access, or exfiltration.

The core Python research code and browser simulators do not require API tokens, financial accounts or private datasets. Treat imported responses, JSON records, HTML outputs and externally sourced files as untrusted. Keep credentials outside the repository and never put confidential input in public experiments. Read the full [privacy guidance](PRIVACY.md) before sharing any artifact.

## Development checks

The repository's [test workflow](.github/workflows/tests.yml) runs Python unit tests and reproducibility smoke checks across supported Python versions, plus browser-demo JavaScript checks. The [Experiment Studio workflow](.github/workflows/studio.yml) runs its own JavaScript checks. These tests establish limited functional and research reproducibility evidence; they do not constitute a comprehensive security audit.

For local functional regression checks, from the repository root:

```sh
python3 -m unittest discover -s tests -v
node --test docs/demo/engine.test.js
node --test docs/lab/engine.test.js
```

Report reproducible failures and distinguish measured behavior from hypotheses. No result in this project is a guarantee of real-world safety, model reliability or protection from adversarial input.
